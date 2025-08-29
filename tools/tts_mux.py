import os, sys, json, argparse, asyncio, subprocess
from pathlib import Path

# --- Optional deps ---
try:
    import edge_tts
    HAVE_EDGE = True
except Exception:
    HAVE_EDGE = False

try:
    from pydub import AudioSegment
    HAVE_PYDUB = True
except Exception:
    HAVE_PYDUB = False


def load_json(path: str):
    with open(path, "r", encoding="utf-8-sig") as f:
        return json.load(f)

def ensure_dirs(p: Path):
    p.parent.mkdir(parents=True, exist_ok=True)

def fill_narrations_inplace(data: dict):
    """
    shot.narration 이 없으면 content/description/title/steps.tex 순으로 채움
    """
    for sc in data.get("scenes", []):
        for sh in sc.get("shots", []):
            narr = sh.get("narration")
            if narr: 
                continue
            if sh.get("content"): 
                narr = sh["content"]
            elif sh.get("description"): 
                narr = sh["description"]
            elif sh.get("title"): 
                narr = sh["title"]
            elif isinstance(sh.get("steps"), list) and sh["steps"]:
                # steps 안의 tex를 문장으로 연결
                narr = ". ".join([s.get("tex","") for s in sh["steps"] if s.get("tex")])
            else:
                narr = ""
            sh["narration"] = narr
    return data

async def synth_edge(text: str, out_path: Path, voice: str, rate_pct: int):
    # rate: "+0%" / "-20%" 형태여야 함
    rate = f"{rate_pct:+d}%"
    communicate = edge_tts.Communicate(text, voice=voice, rate=rate)
    ensure_dirs(out_path)
    await communicate.save(str(out_path))

def mix_chunks_to_wav(stem: str, chunks_dir: Path, mix_wav: Path, pad_sec: float = 0.15, target_sr=22050):
    assert HAVE_PYDUB, "pydub가 필요합니다. pip install pydub"
    ensure_dirs(mix_wav)
    silence = AudioSegment.silent(duration=int(pad_sec*1000))
    playlist = AudioSegment.silent(duration=0)

    # 파일명 정렬 (sXX_shYY.mp3)
    files = sorted(chunks_dir.glob("*.mp3"))
    for f in files:
        seg = AudioSegment.from_file(f)
        playlist += seg + silence

    # 샘플레이트/채널 변환
    if playlist.frame_rate != target_sr:
        playlist = playlist.set_frame_rate(target_sr)
    playlist = playlist.set_channels(1)
    playlist.export(mix_wav, format="wav")

def find_video(stem: str, quality: str) -> Path:
    # manim 표준 경로 사용
    return Path(f"media/videos/{stem}/{quality}/Storyboard_{stem}.mp4")

def mux(video: Path, audio: Path, out_path: Path):
    ensure_dirs(out_path)
    cmd = [
        "ffmpeg","-y",
        "-i", str(video),
        "-i", str(audio),
        "-c:v", "copy",
        "-map","0:v:0",
        "-map","1:a:0",
        str(out_path)
    ]
    print(">"," ".join(cmd))
    subprocess.run(cmd, check=True)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", required=True, help="input storyboard json")
    ap.add_argument("--quality", default="480p15", help="manim output quality folder (e.g. 480p15, 720p30)")
    ap.add_argument("--tts", choices=["edge","pyttsx3","auto"], default="auto", help="tts backend")
    ap.add_argument("--voice", default="ko-KR-SunHiNeural", help="Edge-TTS voice name")
    ap.add_argument("--rate", type=int, default=-15, help="speech rate: Edge는 퍼센트(예:-15), pyttsx3는 wpm delta")
    ap.add_argument("--pad", type=float, default=0.15, help="shot 사이 무음(초)")
    args = ap.parse_args()

    data = load_json(args.json)
    data = fill_narrations_inplace(data)

    stem = Path(args.json).stem  # demo_derivation
    chunks_dir = Path(f"audio/{stem}/chunks")
    mix_wav = Path(f"audio/{stem}/{stem}_mix.wav")
    final_mp4 = Path(f"media/videos/{stem}/{args.quality}/Storyboard_{stem}_narr.mp4")
    video = find_video(stem, args.quality)

    if not video.exists():
        raise SystemExit(f"영상이 먼저 필요합니다. 렌더링 후 재시도: {video}")

    # TTS backend 결정
    backend = args.tts
    if backend == "auto":
        backend = "edge" if HAVE_EDGE else "pyttsx3"

    # Edge-TTS 경로
    if backend == "edge":
        if not HAVE_EDGE:
            raise SystemExit("edge-tts 미설치. pip install edge-tts")
        if not HAVE_PYDUB:
            raise SystemExit("pydub 미설치. pip install pydub")

        # shot 별 mp3 생성
        idx = 0
        tasks = []
        for si, sc in enumerate(data.get("scenes", [])):
            for ji, sh in enumerate(sc.get("shots", [])):
                text = (sh.get("narration") or "").strip()
                if not text:
                    continue
                out_mp3 = chunks_dir / f"s{si:02d}_sh{ji:02d}.mp3"
                tasks.append(synth_edge(text, out_mp3, args.voice, args.rate))
                idx += 1

        if idx == 0:
            print("No narration text found.")
            return

        # 비동기 합성 실행
        async def _runner():
            await asyncio.gather(*tasks)

        asyncio.run(_runner())


        # mp3 합쳐서 wav
        mix_chunks_to_wav(stem, chunks_dir, mix_wav, pad_sec=args.pad, target_sr=22050)

        # 영상+오디오 합성
        mux(video, mix_wav, final_mp4)
        print("Muxed:", final_mp4)
        return

    # pyttsx3 경로(기존)
    else:
        try:
            import pyttsx3
        except Exception:
            raise SystemExit("pyttsx3 미설치. pip install pyttsx3")

        if not HAVE_PYDUB:
            raise SystemExit("pydub 미설치. pip install pydub")

        engine = pyttsx3.init()
        if args.rate:
            try:
                r = engine.getProperty('rate')
                engine.setProperty('rate', r + args.rate)
            except Exception:
                pass

        idx = 0
        for si, sc in enumerate(data.get("scenes", [])):
            for ji, sh in enumerate(sc.get("shots", [])):
                text = (sh.get("narration") or "").strip()
                if not text:
                    continue
                out_mp3 = chunks_dir / f"s{si:02d}_sh{ji:02d}.mp3"
                ensure_dirs(out_mp3)
                # pyttsx3는 mp3 바로 저장을 지원하지 않음 -> wav 임시저장 후 pydub로 mp3로 변환해도 되지만
                # 여기서는 곧바로 wav로 저장하고 나중에 pydub로 섞기
                tmp_wav = chunks_dir / f"s{si:02d}_sh{ji:02d}.wav"
                engine.save_to_file(text, str(tmp_wav))
                idx += 1
        if idx == 0:
            print("No narration text found.")
            return
        engine.runAndWait()

        # wav -> 하나로 합치기
        from pydub import AudioSegment
        silence = AudioSegment.silent(duration=int(args.pad*1000))
        playlist = AudioSegment.silent(duration=0)
        wavs = sorted(chunks_dir.glob("*.wav"))
        for f in wavs:
            seg = AudioSegment.from_wav(f)
            playlist += seg + silence
        if playlist.frame_rate != 22050:
            playlist = playlist.set_frame_rate(22050)
        playlist = playlist.set_channels(1)
        ensure_dirs(mix_wav)
        playlist.export(mix_wav, format="wav")

        mux(video, mix_wav, final_mp4)
        print("Muxed:", final_mp4)

if __name__ == "__main__":
    main()


