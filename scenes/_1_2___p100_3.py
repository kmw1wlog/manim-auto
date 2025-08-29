
import json
from manim import *
import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.manim_presets import render_shot

DATA = json.loads(r'''{"title": "Math Problem", "slug": "중1-2_개념원리_p100_3", "scenes": [{"title": "문제", "shots": [{"manim_preset": "TITLE", "content": "Math Problem"}, {"manim_preset": "TEXT", "content": "하기\n개념원리\n정답과 풀이 p.27\n01\n 한 꼭짓점에서 내각의 크기와 외각\n의 크기를 더하면 평각이 된다.\n \n다음  안에 알맞은 것을 써넣으시오.\n#\n$\n\"\n%\n⇨ ‌\u0007다각형의 한 꼭짓점에서 \n \n(내각의 크기)+(외각의 크기)=\n ù\n02\n \n \n⇨ ‌\u0007다각형의 각 꼭짓점에서 한 변과 \n그 변에 이웃하는 변의 연장선이 \n이루는 각\n \n다음 다각형에서 ∠B의 외각을 그리고, 그 크기를 구하시오.\n⑴ \n \n⑵ \n\u0014\u0016±\n\"\n#\n$\n\"\n\u0012\u0012\u0011±\n#\n$\n%\n03\n n각형의 한 꼭짓점에서 그을 수 있\n는 대각선의 개수\n \n⇨ ( \n )개 (단, n¾4)\n \nn각형의 대각선의 개수\n \n⇨ { \n }개 (단, n¾4)\n \n주어진 도형의 표시한 점에서 대각선을 그리고, 표를 완성하시오.\n다각형\n꼭짓점의 \n개수 (개)\n한 꼭짓점에서 그을 수 \n있는 대각선의 개수 (개)\n대각선의 개수 (개)\n3\n0\n0\n4-3=1\n5_(5-3)\n2\n=5\n⋮\n⋮\n⋮\n⋮\nn각형\n100 II. 평면도형"}]}, {"title": "풀이", "shots": [{"manim_preset": "DERIVATION", "steps": [{"tex": "해설 준비중"}]}]}]}''')


class Storyboard__1_2___p100_3(Scene):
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
