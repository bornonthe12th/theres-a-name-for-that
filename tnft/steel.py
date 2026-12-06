"""The steel man: the straw man's counterpart. Same silhouette and skeleton as straw.py, built from riveted
steel plates (anti-aliased with cairo) so the two read as a pair across episodes.
draw_steel(img, ..., build={part: 0..1} or float, shine=0..1)"""
import math, cairo, numpy as np
from PIL import Image
from .brand import *
from .straw import SKEL

STEEL = (150, 158, 166); STEEL_L = (208, 214, 220); STEEL_D = (92, 100, 108); BOLT = (70, 76, 82)
PARTS = ["ll", "rl", "spine", "la", "ra", "head"]          # assembly order
WIDTH = dict(spine=52, la=27, ra=27, ll=33, rl=33)

def _rgb(c): return tuple(v / 255 for v in c)

def _part_p(build, name):
    if isinstance(build, dict): return clamp(build.get(name, 0))
    i = PARTS.index(name); n = len(PARTS)
    return clamp((build * n - i * 0.85) / 1.0)

def draw_steel(img, cx, cy, s=1.0, rot=0.0, pivot=(58, 0), build=1.0, a=1.0, shine=0.0, squash=1.0, drop=260):
    """Draws into a PIL RGB image. Parts drop in from above with a small bounce as their build goes 0→1."""
    if a <= .01: return
    pad = int(560 * s)
    x0, y0 = int(cx - pad), int(cy - pad * 1.25)
    w, h = 2 * pad, int(pad * 1.5)
    x0c, y0c = max(0, x0), max(0, y0); x1c, y1c = min(img.width, x0 + w), min(img.height, y0 + h)
    if x1c <= x0c or y1c <= y0c: return
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, x1c - x0c, y1c - y0c)
    c = cairo.Context(surf); c.translate(-x0c, -y0c)
    c.translate(cx, cy); c.scale(s, s * squash)
    c.translate(pivot[0], pivot[1]); c.rotate(rot); c.translate(-pivot[0], -pivot[1])
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.push_group()
    for name in PARTS:
        p = _part_p(build, name)
        if p <= 0: continue
        e = eback(p, 1.6); dy = -drop * (1 - e); pa = min(1, p * 3)
        c.save(); c.translate(0, dy)
        c.push_group()
        if name == "head":
            hx, hy, R = 0, -332, 43
            c.arc(hx, hy, R + 3, 0, 2 * math.pi); c.set_source_rgb(*_rgb(STEEL_D)); c.fill()
            g = cairo.RadialGradient(hx - 16, hy - 18, 4, hx, hy, R)
            g.add_color_stop_rgb(0, *_rgb(STEEL_L)); g.add_color_stop_rgb(1, *_rgb(STEEL))
            c.arc(hx, hy, R, 0, 2 * math.pi); c.set_source(g); c.fill()
            c.set_source_rgb(*_rgb(STEEL_D)); c.set_line_width(3)
            c.move_to(hx - R + 6, hy + 4); c.line_to(hx + R - 6, hy + 4); c.stroke()   # visor seam
            for bx in (-R + 12, R - 12):
                c.arc(hx + bx, hy + 4, 3.5, 0, 2 * math.pi); c.set_source_rgb(*_rgb(BOLT)); c.fill()
            # neck
            c.set_source_rgb(*_rgb(STEEL_D)); c.rectangle(-10, -290, 20, 14); c.fill()
        else:
            (ax, ay), (bx, by) = SKEL[name]; W = WIDTH[name]
            c.set_line_width(W + 6); c.set_source_rgb(*_rgb(STEEL_D)); c.move_to(ax, ay); c.line_to(bx, by); c.stroke()
            L = math.hypot(bx - ax, by - ay); ux, uy = (bx - ax) / L, (by - ay) / L; nx, ny = -uy, ux
            g = cairo.LinearGradient(ax + nx * W / 2, ay + ny * W / 2, ax - nx * W / 2, ay - ny * W / 2)
            g.add_color_stop_rgb(0, *_rgb(STEEL_L)); g.add_color_stop_rgb(.45, *_rgb(STEEL)); g.add_color_stop_rgb(1, *_rgb(STEEL_D))
            c.set_line_width(W); c.set_source(g); c.move_to(ax, ay); c.line_to(bx, by); c.stroke()
            # plate seam + rivets
            mx, my = (ax + bx) / 2, (ay + by) / 2
            c.set_source_rgba(*_rgb(STEEL_D), .8); c.set_line_width(2.5)
            c.move_to(mx + nx * W * .45, my + ny * W * .45); c.line_to(mx - nx * W * .45, my - ny * W * .45); c.stroke()
            for k in (.18, .82):
                rx, ry = ax + (bx - ax) * k, ay + (by - ay) * k
                for sgn in ((-1, 1) if W > 40 else (0,)):
                    c.arc(rx + nx * W * .28 * sgn, ry + ny * W * .28 * sgn, 3.6, 0, 2 * math.pi)
                    c.set_source_rgb(*_rgb(BOLT)); c.fill()
        c.pop_group_to_source(); c.paint_with_alpha(pa)
        c.restore()
    # joints (bolts) once the body is mostly there
    jp = _part_p(build, "spine")
    if jp > .9:
        for (jx, jy) in ((0, -262), (0, -150)):
            c.arc(jx, jy, 9, 0, 2 * math.pi); c.set_source_rgb(*_rgb(BOLT)); c.fill()
    c.pop_group_to_source(); c.paint_with_alpha(a)
    surf.flush()
    buf = np.ndarray((surf.get_height(), surf.get_stride() // 4, 4), np.uint8, surf.get_data())[:, :surf.get_width()]
    al = buf[..., 3:4].astype(np.float32) / 255
    if al.max() <= 0: return
    src = buf[..., [2, 1, 0]].astype(np.float32)
    reg = np.asarray(img.crop((x0c, y0c, x1c, y1c))).astype(np.float32)
    out = reg * (1 - al) + src
    if 0 < shine < 1:   # glint: brighten opaque pixels in a moving diagonal band
        hh, ww = al.shape[:2]
        yy, xx = np.mgrid[0:hh, 0:ww]
        u = (xx + (yy - hh) * .45) / (ww + hh * .45)
        band = np.exp(-((u - (shine * 1.3 - .15)) / .045) ** 2)[..., None]
        out = out + (255 - out) * band * .7 * (al > .5)
    img.paste(Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)), (x0c, y0c))

def clang_sparks(d, x, y, t, t0, a=1.0, n=10, seed=3):
    """Short radiating spark lines at an impact point."""
    import random
    p = ramp(t, t0, t0 + .35)
    if not 0 < p < 1: return
    r = random.Random(seed)
    for _ in range(n):
        ang = r.uniform(0, 2 * math.pi); l0 = 20 + 90 * eout(p); l1 = l0 + 26 * (1 - p)
        d.line([(x + math.cos(ang) * l0, y + math.sin(ang) * l0), (x + math.cos(ang) * l1, y + math.sin(ang) * l1)],
               fill=ink(YEL, a * (1 - p)), width=4)
