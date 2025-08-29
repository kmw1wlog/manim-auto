
import json
from manim import *
import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.manim_presets import render_shot

DATA = json.loads(r'''{"title": "Physics Demo (Auto)", "language": "en", "scenes": [{"title": "Equation", "shots": [{"id": "S1-1", "manim_preset": "FORMULA", "content": "$m\\frac{dv}{dt} = -bv$"}]}, {"title": "Plot v(t)", "shots": [{"id": "S2-1", "manim_preset": "AXES_PLOT", "content": "v(t) = v0 * e^{-b/m t}", "plot": {"expr": "10*np.exp(-x)", "x_range": [0, 10, 1], "y_range": [0, 11, 1], "label": "v(t)=10e^{-t}", "runtime": 1.0}}]}, {"title": "Takeaways", "shots": [{"id": "S3-1", "manim_preset": "BULLET_POINTS", "content": "Drag decays over time;Terminal velocity with gravity;Separable ODE solution"}]}]}''')


class Storyboard_physics_demo(Scene):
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
