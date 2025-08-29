
import json
from manim import *
import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.manim_presets import render_shot

DATA = json.loads(r'''{"title": "Math Problem", "slug": "중1-2_개념원리_p101_1", "scenes": [{"title": "문제", "shots": [{"manim_preset": "TITLE", "content": "Math Problem"}, {"manim_preset": "TEXT", "content": "이므로 개념원리의 적용 및 응용을 충분히 익히도록 하자.\n핵심"}]}, {"title": "풀이", "shots": [{"manim_preset": "DERIVATION", "steps": [{"tex": "해설 준비중"}]}]}]}''')


class Storyboard__1_2___p101_1(Scene):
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
