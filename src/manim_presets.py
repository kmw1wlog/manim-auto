from __future__ import annotations
from typing import Dict, Any, Optional, List
import re, math
import numpy as np
from manim import *

# 안전 eval 환경
EVAL_ENV = {"np": np, "math": math}

# ===== 공통 스타일 =====
DEFAULT_FONT = "Malgun Gothic"
TEXT_WIDTH = 10.5

# ===== duration 유틸 =====
def _get_duration(shot: Dict[str, Any]) -> float:
    try:
        d = float(shot.get("duration", 0) or 0)
    except Exception:
        d = 0.0
    return max(0.0, d)

def _enforce_duration(scene: Scene, shot: Dict[str, Any], consumed: float):
    """shot.duration 이 있으면, (duration - consumed) 만큼 기다려서 길이 맞추기"""
    dur = _get_duration(shot)
    if dur > 0:
        slack = dur - consumed
        if slack > 0.01:
            scene.wait(slack)

# ===== 안전한 텍스트/수식 =====
def _safe_mathtex(scene: Scene, s: str, **kw):
    """MathTex 실패 시 Tex -> Text 폴백"""
    try:
        m = MathTex(s, **kw)
    except Exception:
        try:
            m = Tex(s, **kw)
        except Exception:
            m = Text(s, font=DEFAULT_FONT, **kw)
    return m

def _text(scene: Scene, s: str, weight: str = "NORMAL", font_size: int = 36, center: bool = True):
    if not (s or "").strip():
        return None
    t = Text(s.strip(), font=DEFAULT_FONT, weight=weight, font_size=font_size)
    if center:
        if t.width > TEXT_WIDTH:
            t.scale_to_fit_width(TEXT_WIDTH)
        t.move_to(ORIGIN)
    scene.play(Write(t))
    scene.wait(0.6)
    return t

def _bulleted_text(scene: Scene, items, font_size: int = 36):
    items = [i for i in items if (i or "").strip()]
    if not items:
        return None
    bl = BulletedList(*items)
    bl.set_font(DEFAULT_FONT).set_font_size(font_size)
    if bl.width > TEXT_WIDTH:
        bl.scale_to_fit_width(TEXT_WIDTH)
    scene.play(FadeIn(bl, shift=UP*0.5))
    scene.wait(0.8)
    return bl

# ===== PLOT 헬퍼 (안전 eval) =====
def _axes_plot(
    scene: Scene,
    expr: str,
    x_range=None,
    y_range=None,
    label: Optional[str] = None,
    runtime: float = 1.0,
):
    # ---- 안전 가드: x_range, y_range 정규화 ----
    def _norm_range(r, default):
        if r is None or r is ...:
            return default
        if not isinstance(r, (list, tuple)) or len(r) < 2:
            return default
        if len(r) == 2:
            return [r[0], r[1], 1]
        return list(r)

    x_range = _norm_range(x_range, [0, 10, 1])
    y_range = _norm_range(y_range, [-1, 1, 0.5])

    ax = Axes(
        x_range=x_range,
        y_range=y_range,
        axis_config={"include_numbers": True},
    )
    scene.play(Create(ax))

    f = eval(f"lambda x: {expr}", EVAL_ENV)
    graph = ax.plot(f)
    scene.play(Create(graph), run_time=max(0.1, float(runtime or 0.1)))

    if label:
        lab = MathTex(label)
        lab.next_to(graph, UR, buff=0.2)
        scene.play(FadeIn(lab, shift=UP * 0.2))
        return ax, VGroup(graph, lab)
    return ax, graph

# ===== DERIVATION 프리셋 =====
def _derivation(scene: Scene, steps: List[Dict[str, Any]], title: Optional[str]=None, align_left: bool=False, shift_vec=ORIGIN):
    if title:
        h = Text(title, font=DEFAULT_FONT, weight="MEDIUM", font_size=44)
        if h.width > 10.5:
            h.scale_to_fit_width(10.5)
        scene.play(FadeIn(h, shift=UP*0.4)); scene.wait(0.4); scene.play(FadeOut(h))

    prev = None
    group = VGroup()
    for i, st in enumerate(steps or []):
        s = ""
        if isinstance(st, dict):
            s = (st.get("tex") or st.get("content") or "").strip()
        elif isinstance(st, str):
            s = st.strip()
        if not s:
            continue

        m = _safe_mathtex(scene, s)
        m.scale(0.9)
        if align_left:
            m.to_edge(UL)
        m.shift(shift_vec)
        if prev is None:
            scene.play(Write(m))
        else:
            scene.play(ReplacementTransform(prev, m))
        if isinstance(st, dict) and st.get("highlight"):
            scene.play(Circumscribe(m, color=YELLOW))
        scene.wait(0.2)
        prev = m
        group.add(m)
    return group

# ===== LAYOUT_SPLIT (왼쪽: 그래프, 오른쪽: 유도) =====
def _layout_split(scene: Scene, left: Dict[str, Any], right: Dict[str, Any], plot_runtime: float = 1.5):
    # 왼쪽 - 그래프
    expr = left.get("expr", "np.sin(x)")
    x_range = left.get("x_range", [-1, 10, 1])
    y_range = left.get("y_range", [-1, 10, 1])
    label   = left.get("label", None)
    ax, g = _axes_plot(scene, expr, x_range, y_range, label, runtime=plot_runtime)
    if g:
        g.shift(LEFT*3)

    # 오른쪽 - 유도
    steps = right.get("steps", [])
    title = right.get("title", None)
    rg = _derivation(scene, steps, title=title, align_left=True, shift_vec=RIGHT*3)
    return (g, rg)

# ===== 공개 엔트리: render_shot =====
def render_shot(scene: Scene, shot: Dict[str, Any]):
    preset = (shot.get("manim_preset") or "").upper().strip()
    # 텍스트 후보 우선순위
    s = shot.get("content") or shot.get("description") or shot.get("narration") or shot.get("notes") or ""

    # ===== TITLE =====
    if preset in ("TITLE", "TITLE_CARD"):
        t = _text(scene, s or "Title", weight="BOLD", font_size=60)
        consumed = 1.2 if t else 0.6
        if t: scene.play(FadeOut(t))
        _enforce_duration(scene, shot, consumed)
        return

    # ===== BULLET =====
    elif preset in ("BULLET", "BULLET_POINTS"):
        raw = s.replace("•", "\n").replace("·", "\n")
        parts = []
        for chunk in re.split(r"[;\n]|(?<=\.)\s+", raw):
            c = chunk.strip()
            if c:
                parts.append(c)
        m = _bulleted_text(scene, parts or [s])
        consumed = 1.2
        if m: scene.play(FadeOut(m))
        _enforce_duration(scene, shot, consumed)
        return

    # ===== TEXT =====
    elif preset in ("TEXT", ""):
        t = _text(scene, s or "")
        consumed = 1.2
        if t: scene.play(FadeOut(t))
        _enforce_duration(scene, shot, consumed)
        return

    # ===== PLOT =====
    elif preset == "PLOT":
        plot = shot.get("plot", {}) or {}
        expr    = plot.get("expr", "np.sin(x)")
        x_range = plot.get("x_range", [-1, 10, 1])
        y_range = plot.get("y_range", [-1, 10, 1])
        label   = plot.get("label", None)

        # duration 기반 러ntime 추정: 전체의 60%를 그래프 그리기에
        dur = _get_duration(shot)
        rt = plot.get("runtime", None)
        if rt is None and dur > 0:
            rt = max(0.2, dur * 0.6)
        if rt is None:
            rt = 1.5

        _axes_plot(scene, expr, x_range, y_range, label, runtime=float(rt))
        base_tail = 0.3
        consumed = float(rt) + base_tail
        scene.wait(base_tail)
        _enforce_duration(scene, shot, consumed)
        return

    # ===== DERIVATION =====
    elif preset == "DERIVATION":
        steps = shot.get("steps", []) or []
        title = shot.get("title") or shot.get("goal")
        # 소비시간 근사: 제목 0.8 + 스텝당 0.4
        consumed = 0.8 + 0.4 * len(steps)
        _derivation(scene, steps, title=title, align_left=False)
        scene.wait(0.3)
        consumed += 0.3
        _enforce_duration(scene, shot, consumed)
        return

    # ===== SPLIT =====
    elif preset in ("LAYOUT_SPLIT", "SPLIT"):
        left  = shot.get("left",  {}) or {}
        right = shot.get("right", {}) or {}
        dur = _get_duration(shot)
        # 그래프 그리기에 40% 배분
        plot_runtime = max(0.2, dur * 0.4) if dur > 0 else 1.5
        _layout_split(scene, left, right, plot_runtime=plot_runtime)
        # 근사 소비시간: plot_runtime + (steps * 0.3) + 0.5
        steps = right.get("steps", []) or []
        consumed = float(plot_runtime) + 0.3 * len(steps) + 0.5
        _enforce_duration(scene, shot, consumed)
        return

    # ===== 폴백 =====
    t = _text(scene, s or f"[{preset}]")
    consumed = 1.0
    if t: scene.play(FadeOut(t))
    _enforce_duration(scene, shot, consumed)
    return

def _bulleted_text(scene: Scene, items, font_size: int = 36):
    """
    LaTeX을 전혀 사용하지 않는 Text 기반 글머리표.
    BulletedList(Tex 기반) 사용 대신 유니코드 안전하게 렌더링.
    """
    clean = [ (i or "").strip() for i in items if (i or "").strip() ]
    if not clean:
        return None

    lines = []
    for s in clean:
        # 원하는 폰트가 있으면 font= 에 지정 (예: "Arial" 또는 한글이면 "Noto Sans CJK KR")
        t = Text(f"• {s}", font=DEFAULT_FONT, font_size=font_size)
        lines.append(t)

    group = VGroup(*lines).arrange(DOWN, aligned_edge=LEFT)
    # 폭 제한
    if group.width > TEXT_WIDTH:
        group.scale_to_fit_width(TEXT_WIDTH)
    scene.play(FadeIn(group, shift=UP*0.5))
    scene.wait(0.8)
    return group

