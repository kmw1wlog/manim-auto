import os, sys, glob, subprocess, argparse
from pathlib import Path

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from tools.json_to_manim import convert_one

QMAP = {"l": "-pql", "m": "-pqm", "h": "-pqh"}

def run(cmd:list, env=None):
    print(">", " ".join(cmd))
    return subprocess.run(cmd, env=env)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pattern", required=True)
    ap.add_argument("--quality", default="l", choices=["l","m","h"])
    ap.add_argument("--tts", action="store_true")
    ap.add_argument("--rate", type=int, default=0)
    args = ap.parse_args()

    paths = sorted(glob.glob(args.pattern))
    if not paths:
        print("No JSON matched:", args.pattern); sys.exit(1)

    manim_flag = QMAP[args.quality]
    qdir = {"l":"480p15","m":"720p30","h":"1080p60"}[args.quality]

    env = os.environ.copy()
    env["PYTHONPATH"] = ROOT + (os.pathsep + env.get("PYTHONPATH",""))

    ok, fail = 0, 0
    for jpath in paths:
        try:
            pyfile, classname = convert_one(jpath, out_dir="scenes")
            print(f"[BUILD] {os.path.basename(jpath)} -> {pyfile} ({classname})")
        except Exception as e:
            print(f"[ERROR] convert_one 실패: {jpath} :: {e}")
            fail += 1
            continue

        r = run(["manim", manim_flag, pyfile, classname], env=env)
        if r.returncode != 0:
            fail += 1
            continue

        if args.tts:
            r2 = run(["python", "tools/tts_mux.py", "--json", jpath, "--quality", qdir, "--rate", str(args.rate)], env=env)
            if r2.returncode != 0:
                print("[WARN] TTS mux 실패:", jpath)

        ok += 1

    print(f"\nDone. OK={ok}, FAIL={fail}, total={ok+fail}")
    if fail: sys.exit(2)

if __name__ == "__main__":
    main()
