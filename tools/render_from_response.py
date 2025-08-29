import json, subprocess, sys, os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCENES = ROOT / "scenes"

def write_scene_py(filename: str, code: str):
    SCENES.mkdir(parents=True, exist_ok=True)
    path = SCENES / filename
    path.write_text(code, encoding="utf-8")
    return path

def run_manim(py_path: Path, scene_class: str, res="1920,1080", fps=30):
    cmd = [
        "manim",
        str(py_path),
        scene_class,
        "-qk",
        "-r", res
    ]
    env = dict(**os.environ, MANIM_FRAME_RATE=str(fps))
    proc = subprocess.run(cmd, capture_output=True, text=True, env=env)
    return proc.returncode, proc.stdout, proc.stderr

def main():
    resp = json.load(sys.stdin)
    assert resp.get("ok") is True, "Webhook response ok=false"
    m = resp["manim"]
    py = write_scene_py(m.get("filename", "auto_scene.py"), m["code"])
    exit_code, out, err = run_manim(py, m.get("scene_class", "AutoScene"))
    result = {
        "exit_code": exit_code,
        "stdout_tail": out[-2000:],
        "stderr_tail": err[-2000:],
        "scene_file": str(py),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
