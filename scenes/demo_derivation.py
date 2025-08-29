
import json
from manim import *
import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.manim_presets import render_shot

DATA = json.loads(r'''{"title": "Physics Derivation Demo", "language": "en", "scenes": [{"title": "Drag without gravity", "shots": [{"manim_preset": "DERIVATION", "title": "Solve  m dv/dt = -b v", "steps": ["@{tex=F = m \\frac{dv}{dt}; highlight=True}", "@{tex=m \\frac{dv}{dt} = - b v}", "@{tex=\\frac{1}{v} dv = -\\frac{b}{m} dt}", "@{tex=\\int_{v_0}^{v} \\frac{1}{v} dv = - \\int_{0}^{t} \\frac{b}{m} dt}", "@{tex=\\ln\\frac{v}{v_0} = -\\frac{b}{m} t}", "@{tex=v(t) = v_0 e^{-\\frac{b}{m} t}; highlight=True}"], "narration": "Solve  m dv/dt = -b v", "duration": 3.36}]}, {"title": "Plot + Derivation side by side", "shots": [{"manim_preset": "LAYOUT_SPLIT", "left": {"preset": "PLOT", "expr": "10*np.exp(-x)", "x_range": "0 10 1", "y_range": "0 11 1", "label": "v(t)=10e^{-x}"}, "right": {"preset": "DERIVATION", "title": "Key steps", "steps": "  "}, "narration": "", "duration": 1.5}]}]}''')


class Storyboard_demo_derivation(Scene):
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
