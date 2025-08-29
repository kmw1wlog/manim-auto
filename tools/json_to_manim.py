import os, json, re, glob
from pathlib import Path

TEMPLATE = r"""
import json
from manim import *
import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.manim_presets import render_shot

DATA = json.loads(r'''{DATA_JSON}''')


class Storyboard_{STEM}(Scene):
    def construct(self):
        title = (DATA.get("title") or "Storyboard")
        lang = DATA.get("language") or "en"

        # 오프닝 타이틀
        t = Text(title, font="Arial", weight="BOLD", font_size=58)
        if t.width > 10.5:
            t.scale_to_fit_width(10.5)
        self.play(Write(t)); self.wait(0.6); self.play(FadeOut(t))

        # 씬/샷 순회
        for s in DATA.get("scenes", []):
            stitle = s.get("title") or s.get("goal") or ""
            if stitle.strip():
                h = Text(stitle, font="Arial", weight="MEDIUM", font_size=44)
                if h.width > 10.5: h.scale_to_fit_width(10.5)
                self.play(FadeIn(h, shift=UP*0.4)); self.wait(0.4); self.play(FadeOut(h))
            for shot in s.get("shots", []):
                render_shot(self, shot)
"""

def load_json(path: str):
    with open(path, encoding="utf-8-sig") as f:  # BOM 안전
        return json.load(f)

def safe_stem(name: str):
    stem = Path(name).stem
    stem = re.sub(r"[^A-Za-z0-9_]+", "_", stem)
    if stem and stem[0].isdigit():
        stem = "_" + stem
    return stem

# ---- 간단한 스키마 검증 & 폴백 ----
def _coerce_schema(data: dict) -> dict:
    data = data or {}
    if "title" not in data:
        data["title"] = "Storyboard"
    if "scenes" not in data or not isinstance(data["scenes"], list):
        data["scenes"] = [{"title": "Scene 1", "shots": [{"manim_preset": "TEXT", "content": "Empty scene"}]}]
        return data

    for s in data["scenes"]:
        if "shots" not in s or not isinstance(s["shots"], list) or not s["shots"]:
            s["shots"] = [{"manim_preset": "TEXT", "content": s.get("goal") or s.get("title") or "Empty shot"}]
            continue
        for sh in s["shots"]:
            mp = (sh.get("manim_preset") or "").upper().strip()
            if mp == "":
                # 기본값
                sh["manim_preset"] = "TEXT"
            if mp == "PLOT":
                plot = sh.get("plot", {})
                if "expr" not in plot:
                    plot["expr"] = "np.sin(x)"
                sh["plot"] = plot
            if mp == "DERIVATION":
                if "steps" not in sh or not isinstance(sh["steps"], list) or not sh["steps"]:
                    sh["steps"] = [{"tex": r"x = x"}]
            if mp in ("LAYOUT_SPLIT", "SPLIT"):
                left  = sh.get("left",  {})
                right = sh.get("right", {})
                if left.get("preset","").upper() != "PLOT":
                    left = {"preset":"PLOT", "expr":"np.cos(x)", "x_range":[-1,10,1], "y_range":[-1,10,1], "label":"y=cos x"}
                if right.get("preset","").upper() != "DERIVATION" or not right.get("steps"):
                    right = {"preset":"DERIVATION", "title":"Derivation", "steps":[{"tex": r"y=\cos x"}]}
                sh["left"], sh["right"] = left, right
    return data

def convert_one(json_path: str, out_dir: str = "scenes"):
    os.makedirs(out_dir, exist_ok=True)
    data = load_json(json_path)
    data = _coerce_schema(data)
    stem = safe_stem(os.path.basename(json_path))
    py_path = os.path.join(out_dir, f"{stem}.py")
    content = TEMPLATE.replace("{STEM}", stem).replace("{DATA_JSON}", json.dumps(data, ensure_ascii=False))
    with open(py_path, "w", encoding="utf-8") as w:
        w.write(content)
    return py_path, f"Storyboard_{stem}"

def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--in", dest="inp", help="Input JSON file or glob (e.g. out\\*.json)", required=True)
    ap.add_argument("--outdir", default="scenes", help="Output .py dir")
    args = ap.parse_args()

    paths = sorted(glob.glob(args.inp))
    if not paths:
        raise SystemExit("No JSON files matched.")
    out = []
    for p in paths:
        py, cls = convert_one(p, args.outdir)
        out.append((py, cls))
        print(f"✅ {os.path.basename(p)} -> {py} (class {cls})")
    print("\nRender hint:")
    last_py, last_cls = out[-1]
    print(f"  manim -pql {last_py} {last_cls}")

if __name__ == "__main__":
    main()
