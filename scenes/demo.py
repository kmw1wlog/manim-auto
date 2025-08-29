
import json
from manim import *
import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.manim_presets import render_shot

DATA = json.loads(r'''{"scenes": [{"id": "S1", "goal": "Introduction to Derivatives", "shots": [{"id": "S1-1", "manim_preset": "BULLET_POINTS", "content": "Introduce the concept of derivatives as slopes of tangent lines.", "narration": ""}, {"id": "S1-2", "manim_preset": "BULLET_POINTS", "content": "Show the graph of y = x^2 and highlight points near x=1 and x=3.", "narration": ""}], "title": ""}, {"id": "S2", "goal": "Comparing Slopes", "shots": [{"id": "S2-1", "manim_preset": "BULLET_POINTS", "content": "Draw tangent lines at x=1 and x=3.", "narration": ""}, {"id": "S2-2", "manim_preset": "BULLET_POINTS", "content": "Discuss how the slopes differ and what this means for the function's behavior.", "narration": ""}], "title": ""}, {"id": "S3", "goal": "Fixed Points of 1 + 1/x", "shots": [{"id": "S3-1", "manim_preset": "BULLET_POINTS", "content": "Graph the function y = 1 + 1/x and identify fixed points.", "narration": ""}, {"id": "S3-2", "manim_preset": "BULLET_POINTS", "content": "Explain the stability of fixed points, especially near φ.", "narration": ""}], "title": ""}, {"id": "S4", "goal": "Conclusion", "shots": [{"id": "S4-1", "manim_preset": "BULLET_POINTS", "content": "Summarize the transformational view of derivatives and their implications.", "narration": ""}, {"id": "S4-2", "manim_preset": "BULLET_POINTS", "content": "Encourage viewers to explore more about derivatives and fixed points.", "narration": ""}], "title": ""}], "title": "Auto Storyboard", "language": "en"}''')


class Storyboard_demo(Scene):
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
