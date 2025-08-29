
# === Auto added helpers for layout ===
from manim import *

def safe_arrange(vgroup: VGroup, direction=DOWN, buff=0.4, aligned_edge=LEFT):
    vgroup.arrange(direction, buff=buff, aligned_edge=aligned_edge)
    for m in vgroup:
        m.set_z_index(1)
    return vgroup

def label_with_bg(mobj, pad=0.12, opacity=0.85):
    bg = SurroundingRectangle(mobj, buff=pad, color=BLACK, fill_color=BLACK, fill_opacity=opacity)
    bg.set_z_index(0)
    return VGroup(bg, mobj)
