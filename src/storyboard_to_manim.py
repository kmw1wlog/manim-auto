import re, json, os

HEADER = """from manim import *

class {klass}(Scene):
    def construct(self):
"""

def sanitize_title(t):
    return re.sub(r"[^0-9a-zA-Z]","", (t or "AutoScene").title())[:30] or "AutoScene"

def emit_TITLE_CARD(text):
    return f'''        title = Text("{text}", font_size=60)
        self.play(FadeIn(title, shift=UP))
        self.wait(1)
'''

def emit_BULLET_POINTS(text):
    # 줄바꿈 기준으로 글머리표
    lines = "\\n".join([f"• {{l}}" for l in text.split("\\n") if l.strip()])
    return f'''        bullets = Text("{lines}", font_size=36, line_spacing=0.6)
        bullets.to_edge(UP)
        self.play(Write(bullets))
        self.wait(0.5)
'''

def emit_FORMULA_REVEAL(text):
    # LaTeX 미설치면 아래 한 줄로 대체:
    # return f'        self.play(Write(Text("{text}", font_size=42)))\\n'
    safe = text.replace('"','\\"')
    return f'''        formula = MathTex(r"{safe}")
        self.play(Write(formula))
        self.wait(0.5)
'''

def emit_GEOM_DRAW(text):
    # 원/중심/두 점/현/중심 연결선 간단 드로잉
    return f'''        circle = Circle(radius=2).shift(LEFT*0)
        center = Dot(ORIGIN, color=YELLOW)
        p1 = Dot( circle.point_at_angle(20*DEGREES), color=BLUE )
        p2 = Dot( circle.point_at_angle(140*DEGREES), color=BLUE )
        chord = Line(p1.get_center(), p2.get_center(), color=BLUE)
        r1 = Line(center.get_center(), p1.get_center(), color=GREEN)
        r2 = Line(center.get_center(), p2.get_center(), color=GREEN)
        self.play(Create(circle))
        self.play(FadeIn(center))
        self.play(FadeIn(p1), FadeIn(p2))
        self.play(Create(chord))
        self.play(Create(r1), Create(r2))
        caption = Text("{text}".replace('"','\\"'), font_size=32).to_edge(DOWN)
        self.play(Write(caption))
        self.wait(0.5)
'''

def emit_TRANSFORM(text):
    # 간단 변환: 이전 텍스트에서 새 텍스트로 바꾸는 느낌(완전 상태 추적은 생략)
    return f'''        t = Text("{text}".replace('"','\\"'), font_size=36)
        self.play(FadeIn(t))
        self.wait(0.3)
'''

def emit_GRAPH_PLOT(text):
    return f'''        ax = Axes(x_range=[0, 6, 1], y_range=[0, 4, 1], tips=False)
        graph = ax.plot(lambda x: 0.5*x, x_range=[0,6], color=RED)
        cap = Text("{text}".replace('"','\\"'), font_size=32).to_edge(DOWN)
        self.play(Create(ax))
        self.play(Create(graph))
        self.play(Write(cap))
        self.wait(0.5)
'''

def emit_line(preset, text):
    preset = (preset or "BULLET_POINTS").strip()
    text = (text or "").strip()
    if preset == "TITLE_CARD":      return emit_TITLE_CARD(text)
    if preset == "BULLET_POINTS":   return emit_BULLET_POINTS(text)
    if preset == "FORMULA_REVEAL":  return emit_FORMULA_REVEAL(text)
    if preset == "GEOM_DRAW":       return emit_GEOM_DRAW(text)
    if preset == "TRANSFORM":       return emit_TRANSFORM(text)
    if preset == "GRAPH_PLOT":      return emit_GRAPH_PLOT(text)
    return emit_BULLET_POINTS(text)

def convert(sb, out_py):
    os.makedirs(os.path.dirname(out_py) or ".", exist_ok=True)
    klass = sanitize_title((sb or {}).get("title","AutoScene"))
    buf = HEADER.format(klass=klass)

    scenes = (sb or {}).get("scenes", [])
    for sc in scenes:
        shots = (sc or {}).get("shots", [])
        if not isinstance(shots, list):
            continue
        for sh in shots:
            preset = (sh or {}).get("manim_preset", "BULLET_POINTS")
            narr   = (sh or {}).get("narration", "")
            buf   += emit_line(preset, narr)
            buf   += "        self.wait(0.3)\n"

    with open(out_py,"w",encoding="utf-8") as f:
        f.write(buf)
    print(klass)

if __name__=="__main__":
    sb = json.load(open("out/putnam_storyboard.json",encoding="utf-8"))
    convert(sb, "out/video.py")
