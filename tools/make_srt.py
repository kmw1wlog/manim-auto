import sys, json, os, re

def srt_time(t):
    h = int(t//3600); m = int((t%3600)//60); s = int(t%60); ms = int((t-int(t))*1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

def main():
    if len(sys.argv) < 3:
        print("usage: python tools/make_srt.py <json> <quality e.g. 720p30>")
        sys.exit(2)
    jpath, quality = sys.argv[1], sys.argv[2]
    data = json.load(open(jpath, encoding="utf-8-sig"))
    title = (data.get("title") or "Storyboard").strip().replace(" ", "_")
    slug = (data.get("slug") or os.path.splitext(os.path.basename(jpath))[0]).strip()
    # 기본 manim 출력 경로 규칙
    out_dir = os.path.join("media", "videos", slug, quality)
    os.makedirs(out_dir, exist_ok=True)
    srt_path = os.path.join(out_dir, f"{title}.srt")

    # shots 수집
    shots = []
    for scene in data.get("scenes", []):
        for shot in scene.get("shots", []):
            narr = (shot.get("narration") or "").strip()
            dur  = float(shot.get("duration") or 0) or 1.0
            # 너무 짧으면 읽기힘드니 1.0s 보정
            dur = max(dur, 1.0)
            # SRT에서는 빈 줄/태그 위험 제거(아주 간단한 정제)
            narr = re.sub(r"\s+", " ", narr)
            shots.append((narr, dur))

    # 누적으로 타이밍 생성
    t = 0.0
    idx = 1
    lines = []
    for narr, dur in shots:
        start = srt_time(t)
        end   = srt_time(t + dur)
        if not narr:
            narr = " "  # 빈 문자열이면 SRT 파서가 싫어함
        lines.append(str(idx))
        lines.append(f"{start} --> {end}")
        lines.append(narr)
        lines.append("")  # 빈 줄
        t += dur
        idx += 1

    with open(srt_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("[SRT] wrote:", srt_path)

if __name__ == "__main__":
    main()
