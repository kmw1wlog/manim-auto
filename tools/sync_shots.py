import sys, os, json, asyncio, tempfile, subprocess, re
import edge_tts

def normalize_rate(rate: str) -> str:
    """
    edge-tts rate 규격은 +NN% / -NN% 만 허용.
    사용자가 -15 처럼 % 없이 넣어도 자동 보정.
    """
    if not rate:
        return "-10%"
    r = str(rate).strip()
    # 이미 %가 있으면 그대로
    if r.endswith("%"):
        return r
    # 정수만 있으면 % 붙이기
    if re.fullmatch(r"[+-]?\d+", r):
        return r + "%"
    # 형식 이상하면 안전한 기본값
    return "-10%"

async def synth_and_measure(text, voice="ko-KR-SunHiNeural", rate="-15%"):
    """나레이션 텍스트를 임시 wav로 합성 후 길이(초) 반환"""
    if not (text or "").strip():
        return 1.5  # 최소 길이

    rate = normalize_rate(rate)

    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as f:
        tmpfile = f.name

    # edge-tts 호출
    communicate = edge_tts.Communicate(text, voice=voice, rate=rate)
    await communicate.save(tmpfile)

    # ffprobe로 길이 측정
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        tmpfile
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    try:
        dur = float((result.stdout or "0").strip())
    except:
        dur = 1.5
    finally:
        try:
            os.unlink(tmpfile)
        except:
            pass
    # 너무 짧게 잡히면 최소치 보장
    return max(dur, 1.0)

def pick_narration(shot: dict) -> str:
    """narration 없을 때 폴백 규칙"""
    if "narration" in shot and shot["narration"]:
        return shot["narration"]
    if shot.get("content"):
        return shot["content"]
    if shot.get("description"):
        return shot["description"]
    if shot.get("title"):
        return shot["title"]
    # DERIVATION steps -> tex 합치기
    if isinstance(shot.get("steps"), list) and shot["steps"]:
        parts = []
        for st in shot["steps"]:
            if isinstance(st, dict) and st.get("tex"):
                parts.append(st["tex"])
            elif isinstance(st, str):
                parts.append(st)
        if parts:
            return ". ".join(parts)
    return ""

async def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("json", help="Input storyboard JSON")
    ap.add_argument("--voice", default="ko-KR-SunHiNeural")
    ap.add_argument("--rate", default="-15%", help="e.g., -15, -15%, +10%")
    args = ap.parse_args()

    path = args.json
    with open(path, encoding="utf-8-sig") as f:
        data = json.load(f)

    shots_all = []
    for scene in data.get("scenes", []):
        for shot in scene.get("shots", []):
            shots_all.append(shot)

    tasks = []
    narr_texts = []
    for shot in shots_all:
        narr = pick_narration(shot)
        narr_texts.append(narr)
        tasks.append(synth_and_measure(narr, voice=args.voice, rate=args.rate))

    durations = await asyncio.gather(*tasks)

    for shot, dur in zip(shots_all, durations):
        shot["duration"] = round(float(dur), 2)

    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    total = round(sum(durations), 2)
    print(f"[SYNC] durations updated in {path} | shots={len(shots_all)} | total≈{total}s")

if __name__ == "__main__":
    asyncio.run(main())
