
import json
from manim import *
import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from src.manim_presets import render_shot

DATA = json.loads(r'''{"title": "Physics Storyboard – Mid Quality Check", "language": "ko", "scenes": [{"title": "오프닝", "shots": [{"manim_preset": "TITLE", "content": "공기저항과 속도 감소", "narration": "이번 영상은 공기저항으로 인한 속도 감소를 직관과 수식으로 함께 살펴봅니다.", "duration": 7.15}]}, {"title": "핵심 포인트", "shots": [{"manim_preset": "BULLET_POINTS", "content": "항력은 속도에 비례;에너지 관점에서도 지수감소;실험 그래프와 해의 일치", "narration": "핵심 포인트는 세 가지입니다. 첫째, 항력은 속도에 비례합니다. 둘째, 에너지 관점에서도 지수 감소가 드러납니다. 셋째, 실험 그래프가 해와 잘 일치합니다.", "duration": 17.57}]}, {"title": "유도", "shots": [{"manim_preset": "DERIVATION", "title": "m dv/dt = - b v", "steps": [{"tex": "m\\frac{dv}{dt} = - b v"}, {"tex": "\\frac{1}{v} dv = -\\frac{b}{m} dt"}, {"tex": "\\int_{v_0}^{v} \\frac{1}{v} \\, dv = -\\int_{0}^{t} \\frac{b}{m} \\, dt"}, {"tex": "\\ln\\frac{v}{v_0} = -\\frac{b}{m} t"}, {"tex": "v(t) = v_0 e^{-\\frac{b}{m} t}", "highlight": true}], "narration": "미분방정식 m 디 브이 디 티는 마이너스 비 브이. 양변을 분리하고 적분하면, 로그 비 오버 비 제로가 마이너스 b 오버 m, 티. 따라서 해는 v0 곱하기 e의 마이너스 b 오버 m 티입니다.", "duration": 15.1}]}, {"title": "그래프", "shots": [{"manim_preset": "PLOT", "plot": {"expr": "10*np.exp(-x)", "x_range": [0, 10, 1], "y_range": [0, 11, 1], "label": "v(t)=10 e^{-x}", "runtime": 1.4}, "narration": "초기 속도 10에서 시작해 지수적으로 감소하는 속도를 그래프로 확인합니다.", "duration": 6.77}]}, {"title": "좌우 분할", "shots": [{"manim_preset": "LAYOUT_SPLIT", "left": {"preset": "PLOT", "expr": "8*np.exp(-0.6*x)", "x_range": [0, 8, 1], "y_range": [0, 9, 1], "label": "실험값 근사"}, "right": {"preset": "DERIVATION", "title": "핵심 단계 요약", "steps": [{"tex": "m\\frac{dv}{dt}=-bv"}, {"tex": "\\frac{1}{v}dv=-\\frac{b}{m}dt"}, {"tex": "v(t)=v_0 e^{-\\frac{b}{m}t}", "highlight": true}]}, "narration": "왼쪽에는 실험 근사 그래프, 오른쪽에는 유도 핵심 단계를 나란히 배치해 직관과 수식을 연결합니다.", "duration": 9.48}]}]}''')


class Storyboard_demo_story(Scene):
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
