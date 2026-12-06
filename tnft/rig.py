"""Series cast: rigged bust-shot characters drawn with cairo (anti-aliased), composited into PIL frames.
Units: body-local, origin at bottom-centre of the bust, y down positive (so the head is at negative y)."""
import math, cairo, numpy as np
from PIL import Image
from .brand import eback

def rgb(c): return tuple(v / 255 for v in c)
def dk(c, f=0.82): return tuple(int(v * f) for v in c)
def lt(c, f=0.15): return tuple(int(v + (255 - v) * f) for v in c)

CAST = {
    "sam": dict(skin=(214, 168, 138), hair=(58, 42, 34), top=(72, 104, 96), hairstyle="bob", beard=False),
    "dan": dict(skin=(160, 112, 86), hair=(44, 36, 30), top=(122, 60, 50), hairstyle="short", beard=True),
    "c1": dict(skin=(196, 150, 116), hair=(90, 64, 44), top=(96, 108, 124), hairstyle="bun", beard=False),
    "c2": dict(skin=(120, 86, 64), hair=(30, 26, 24), top=(176, 140, 72), hairstyle="short", beard=False),
    "c3": dict(skin=(226, 186, 156), hair=(150, 120, 90), top=(128, 122, 110), hairstyle="bob", beard=False),
    "c4": dict(skin=(176, 128, 96), hair=(40, 34, 30), top=(88, 98, 76), hairstyle="bald", beard=True),
    "pol": dict(skin=(228, 192, 164), hair=(150, 146, 140), top=(70, 72, 78), hairstyle="short", beard=False),
    "c5": dict(skin=(204, 160, 128), hair=(110, 80, 60), top=(150, 98, 88), hairstyle="short", beard=False),
}

DEFAULT = dict(x=0, y=0, s=1.0, a=1.0,
               tilt=0.0, turn=0.0, nod=0.0, lookx=0.0, looky=0.0,
               blink=0.0, brow=0.0, angry=0.0, sad=0.0, smile=0.0, mopen=0.0, talk=0.0,
               # arm angles (radians): upper from straight-down, forearm absolute; L = character's right (screen left)
               lu=0.12, lf=0.05, ru=-0.12, rf=-0.05,
               lhand=0.0, rhand=0.0,   # 0 fist, 1 point, 2 open
               phone=0.0,              # 0 none, 1 in right-screen hand (char's left), 2 in screen-left hand
               phang=0.0, typing=0.0, glow=0.0, lean=0.0, seed=0, shake=0.0, nodding=0.0, gloves=0)

POSES = {
    "phone2": dict(lu=0.18, lf=2.35, ru=-0.18, rf=-2.35, phone=1, looky=1.0, nod=6, lhand=0, rhand=0),
    "phone1": dict(lu=0.10, lf=0.04, ru=-0.20, rf=-2.30, phone=1, looky=1.0, nod=6, lhand=0, rhand=0),
    "relaxed": dict(lu=0.12, lf=0.05, ru=-0.12, rf=-0.05, phone=0, lhand=0, rhand=0, looky=0, nod=0),
    "shrug": dict(lu=-0.45, lf=-2.25, ru=0.45, rf=2.25, lhand=2, rhand=2, phone=0, looky=0, nod=0),
    "point_r": dict(lu=0.12, lf=0.05, ru=1.15, rf=1.55, rhand=1, lhand=0, phone=0, looky=0, nod=0),
    "point_l": dict(lu=-1.15, lf=-1.55, ru=-0.12, rf=-0.05, lhand=1, rhand=0, phone=0, looky=0, nod=0),
    "defend": dict(lu=0.25, lf=2.9, ru=-0.25, rf=-2.9, lhand=2, rhand=2, phone=0, looky=0, nod=0),
    "explain_r": dict(lu=0.12, lf=0.05, ru=0.30, rf=2.2, rhand=2, lhand=0, phone=0, looky=0, nod=0),
    "explain_l": dict(lu=-0.30, lf=-2.2, ru=-0.12, rf=-0.05, lhand=2, rhand=0, phone=0, looky=0, nod=0),
    "cheer": dict(lu=-2.55, lf=-2.95, ru=2.55, rf=2.95, lhand=0, rhand=0, phone=0, looky=-.3, nod=-4),
    "push_r": dict(lu=0.12, lf=0.05, ru=1.25, rf=1.45, rhand=2, lhand=0, phone=0, looky=0, nod=0),
    "offer_r": dict(lu=0.12, lf=0.05, ru=0.20, rf=1.85, rhand=2, lhand=0, phone=0, looky=0, nod=0),
    "offer_l": dict(lu=-0.20, lf=-1.85, ru=-0.12, rf=-0.05, lhand=2, rhand=0, phone=0, looky=0, nod=0),
    "chin": dict(lu=0.12, lf=0.05, ru=-1.13, rf=2.96, rhand=0, lhand=0, phone=0, looky=0, nod=0),
    "scratch": dict(lu=0.12, lf=0.05, ru=2.6, rf=-2.02, rhand=0, lhand=0, phone=0, looky=0, nod=0),
}
def P(name, **kw):
    d = dict(POSES[name]); d.update(kw); return d

class Track:
    """keyframes: list of (time, dict, dur). Each key eases from the previous value to its own over dur."""
    def __init__(self, base, keys):
        self.base = dict(DEFAULT); self.base.update(base); self.keys = sorted(keys, key=lambda k: k[0])
    def at(self, t):
        cur = dict(self.base)
        for kt, kv, kd in self.keys:
            if t <= kt: break
            p0 = min(1.0, (t - kt) / kd) if kd > 0 else 1.0
            p = p0 * p0 * (3 - 2 * p0)
            pb = eback(p0, 1.2)
            for k, v in kv.items():
                if k in ("phone", "lhand", "rhand", "gloves"):
                    cur[k] = v if p > 0.5 else cur[k]
                elif k in ("lu", "lf", "ru", "rf"):
                    dlt = (v - cur[k] + math.pi) % (2 * math.pi) - math.pi
                    cur[k] = cur[k] + dlt * pb
                else:
                    cur[k] = cur[k] + (v - cur[k]) * p
        return cur

def life(st, t):
    """procedural blink, breath, sway, typing"""
    st = dict(st)
    sd = st["seed"] * 1.7
    per = 3.4 + (st["seed"] % 3) * 0.6
    ph = (t + sd) % per
    if ph < 0.16: st["blink"] = max(st["blink"], math.sin(ph / 0.16 * math.pi))
    st["breath"] = math.sin((t + sd) * 1.6) * 0.006
    st["tilt"] += math.sin((t + sd) * 0.7) * 0.012
    # weight shift and small eye saccades
    st["x"] += math.sin((t + sd) * 0.45) * 4 * st["s"]
    st["lean"] += math.sin((t + sd) * 0.45 + 1) * 0.008
    k = int((t + sd) / 1.3)
    st["lookx"] += (((k * 7919) % 11) / 10 - .5) * 0.35
    # arms follow breathing slightly
    st["lu"] += math.sin((t + sd) * 1.6) * 0.015; st["ru"] -= math.sin((t + sd) * 1.6) * 0.015
    st["nod"] += math.sin((t + sd) * 1.1) * 1.2
    if st["typing"] > 0:
        j = st["typing"]
        st["rf"] += math.sin(t * 19 + sd) * 0.05 * j
        st["lf"] += math.sin(t * 23 + sd + 1) * 0.04 * j
    if st.get("shake", 0) > 0:
        st["turn"] += st["shake"] * 0.28 * math.sin(t * 11)
    if st.get("nodding", 0) > 0:
        st["nod"] += st["nodding"] * 7 * math.sin(t * 8 + sd)
    if st["talk"] > 0:
        st["mopen"] = max(st["mopen"], st["talk"] * (0.35 + 0.35 * math.sin(t * 13 + sd) + 0.25 * math.sin(t * 7.3)))
    return st

def _hair_back(c, style):
    if style == "bob":
        c.move_to(-92, 70); c.curve_to(-104, -60, -62, -116, 0, -116); c.curve_to(62, -116, 104, -60, 92, 70)
        c.curve_to(60, 80, -60, 80, -92, 70); c.close_path()
    elif style == "bun":
        c.arc(0, -112, 32, 0, 2 * math.pi)

def _hair_front(c, style):
    if style == "bob":
        c.move_to(-92, 70); c.curve_to(-104, -60, -62, -116, 0, -116); c.curve_to(62, -116, 104, -60, 92, 70)
        c.line_to(70, 70); c.curve_to(76, 10, 74, -36, 44, -58)
        c.curve_to(14, -40, -30, -44, -62, -56); c.curve_to(-76, -28, -74, 20, -70, 70); c.close_path()
    elif style in ("short", "bun"):
        c.move_to(-80, -4); c.curve_to(-88, -82, -50, -110, 0, -110); c.curve_to(50, -110, 88, -82, 80, -4)
        c.curve_to(74, -44, 44, -64, 4, -62); c.curve_to(-40, -66, -72, -46, -80, -4); c.close_path()
    elif style == "bald":
        c.move_to(-80, 0); c.curve_to(-84, -30, -80, -40, -76, -44); c.line_to(-70, 4); c.close_path()
        c.move_to(80, 0); c.curve_to(84, -30, 80, -40, 76, -44); c.line_to(70, 4); c.close_path()

def _arm(c, sh, up, fo, col, skin, hand, L1=150, L2=138, w1=58, w2=50, st=None, side=1):
    ex, ey = sh[0] + L1 * math.sin(up), sh[1] + L1 * math.cos(up)
    hx, hy = ex + L2 * math.sin(fo), ey + L2 * math.cos(fo)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_rgba(*rgb(dk(col, 0.66)), 0.9); c.set_line_width(w1 + 5)
    c.move_to(*sh); c.line_to(ex, ey); c.line_to(hx, hy); c.stroke()
    c.set_source_rgb(*rgb(dk(col, 0.94))); c.set_line_width(w1)
    c.move_to(*sh); c.line_to(ex, ey); c.stroke()
    c.set_line_width(w2); c.move_to(ex, ey); c.line_to(hx, hy); c.stroke()
    # cuff
    cx, cy = ex + (L2 - 22) * math.sin(fo), ey + (L2 - 22) * math.cos(fo)
    c.set_source_rgb(*rgb(dk(col, 0.86))); c.set_line_width(w2 + 2)
    c.move_to(cx, cy); c.line_to(cx + 6 * math.sin(fo), cy + 6 * math.cos(fo)); c.stroke()
    return (hx, hy), fo

def _hand(c, pos, fo, skin, shape):
    hx, hy = pos
    c.set_source_rgb(*rgb(skin))
    if shape >= 1.5:   # open palm
        c.save(); c.translate(hx, hy); c.rotate(-fo)
        c.scale(1, 1.25); c.arc(0, 14, 25, 0, 2 * math.pi); c.restore(); c.fill()
        c.save(); c.translate(hx, hy); c.rotate(-fo)
        c.set_line_width(13); c.set_line_cap(cairo.LINE_CAP_ROUND)
        for dx in (-13, -4, 5, 14):
            c.move_to(dx, 28); c.line_to(dx * 1.15, 48)
        c.move_to(-22, 8); c.line_to(-32, 22)
        c.stroke(); c.restore()
    else:
        c.arc(hx, hy, 25, 0, 2 * math.pi); c.fill()
        if shape >= 0.5:
            c.set_line_width(13); c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.move_to(hx, hy); c.line_to(hx + 52 * math.sin(fo), hy + 52 * math.cos(fo)); c.stroke()

def _phone(c, pos, ang, glow):
    c.save(); c.translate(pos[0], pos[1] - 40); c.rotate(ang)
    w, h, r = 74, 134, 13
    def rr(x0, y0, x1, y1, r):
        c.new_sub_path(); c.arc(x1 - r, y0 + r, r, -math.pi / 2, 0); c.arc(x1 - r, y1 - r, r, 0, math.pi / 2)
        c.arc(x0 + r, y1 - r, r, math.pi / 2, math.pi); c.arc(x0 + r, y0 + r, r, math.pi, 1.5 * math.pi); c.close_path()
    c.set_source_rgb(*rgb((44, 42, 40))); rr(-w / 2, -h / 2, w / 2, h / 2, r); c.fill()
    c.set_source_rgb(*rgb((64, 62, 58))); rr(-w / 2 + 4, -h / 2 + 4, w / 2 - 4, h / 2 - 4, r - 3); c.fill()
    c.set_source_rgb(*rgb((30, 30, 30))); c.arc(-w / 2 + 16, -h / 2 + 16, 7, 0, 2 * math.pi); c.fill()
    c.restore()

def draw_char(c, who, st):
    P = CAST[who]; skin, hair, top = P["skin"], P["hair"], P["top"]
    c.save()
    c.translate(st["x"], st["y"]); c.scale(st["s"], st["s"])
    c.rotate(st["lean"])
    br = 1 + st.get("breath", 0)
    c.scale(1, br)
    # back hair (bob / bun) behind everything at head position
    def head_xf():
        c.translate(0, -330 + st["nod"]); c.rotate(st["tilt"]); c.translate(0, -90)
    # neck
    c.set_source_rgb(*rgb(dk(skin, 0.86)))
    c.rectangle(-30, -350, 60, 80); c.fill()
    # back hair
    c.save(); head_xf(); c.set_source_rgb(*rgb(dk(hair, 0.85))); _hair_back(c, P["hairstyle"]); c.fill(); c.restore()
    c.set_source_rgb(*rgb(dk(skin, 0.86))); c.rectangle(-30, -350, 60, 80); c.fill()
    # torso
    c.set_source_rgb(*rgb(top))
    c.move_to(-176, 160); c.line_to(-166, -200)
    c.curve_to(-164, -268, -140, -300, -86, -304); c.line_to(86, -304)
    c.curve_to(140, -300, 164, -268, 166, -200); c.line_to(176, 160); c.close_path(); c.fill()
    # collar
    c.set_source_rgb(*rgb(dk(top, 0.8)))
    c.move_to(-48, -304); c.curve_to(-40, -262, 40, -262, 48, -304); c.close_path(); c.fill()
    c.set_source_rgb(*rgb(dk(skin, 0.9)))
    c.move_to(-36, -304); c.curve_to(-30, -272, 30, -272, 36, -304); c.close_path(); c.fill()
    # shoulder shading line
    c.set_source_rgba(*rgb(dk(top, 0.7)), 0.35); c.set_line_width(3)
    c.move_to(0, -255); c.line_to(0, -120); c.stroke()
    # ---- head
    c.save(); head_xf()
    turn = st["turn"]
    c.set_source_rgb(*rgb(skin))
    for ex in (-78, 78):
        c.save(); c.translate(ex + turn * -10, 6); c.scale(1, 1.4); c.arc(0, 0, 13, 0, 2 * math.pi); c.restore(); c.fill()
    c.save(); c.scale(1, 95 / 78); c.arc(0, 0, 78, 0, 2 * math.pi); c.restore(); c.fill()
    # jaw shadow
    c.set_source_rgba(*rgb(dk(skin, 0.8)), 0.25)
    c.save(); c.translate(turn * -18, 0); c.scale(1, 95 / 78); c.arc(0, 0, 78, 0.25 * math.pi, 0.75 * math.pi); c.restore()
    c.close_path(); c.fill()
    fx = turn * 16
    # beard
    if P["beard"]:
        c.set_source_rgb(*rgb(dk(hair, 1.05)))
        c.move_to(-74, 6); c.curve_to(-72, 74, -36, 100, fx, 102); c.curve_to(36, 100, 72, 74, 74, 6)
        c.curve_to(66, 40, 40, 60, fx + 22, 62); c.curve_to(fx + 8, 70, fx - 8, 70, fx - 22, 62)
        c.curve_to(-40, 60, -66, 40, -74, 6); c.close_path(); c.fill()
        c.move_to(fx - 26, 40); c.curve_to(fx - 10, 32, fx + 10, 32, fx + 26, 40); c.curve_to(fx + 10, 44, fx - 10, 44, fx - 26, 40); c.fill()
    # cheeks
    c.set_source_rgba(*rgb((214, 110, 90)), 0.13)
    for sx in (-44, 44):
        c.arc(sx + fx, 26, 15, 0, 2 * math.pi); c.fill()
    # eyes
    bl = min(1, max(0, st["blink"]))
    for sx in (-30, 30):
        ex, ey = sx + fx + st["lookx"] * 4, -4 + st["looky"] * 5
        c.set_source_rgb(*rgb((34, 30, 28)))
        c.save(); c.translate(ex, ey); c.scale(1, max(0.08, 1 - bl)); c.arc(0, 0, 7, 0, 2 * math.pi); c.restore(); c.fill()
        if st["looky"] > 0.5 and bl < 0.5:   # lids lowered when looking down
            c.set_source_rgb(*rgb(skin)); c.rectangle(ex - 9, ey - 11, 18, 6 + 3 * st["looky"]); c.fill()
    # brows
    c.set_source_rgb(*rgb(dk(hair, 0.9))); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND)
    for sgn in (-1, 1):
        by = -30 - st["brow"] * 8 + st["looky"] * 3
        inner = by + st["angry"] * 7 - st["sad"] * 7
        outer = by - st["angry"] * 4 + st["sad"] * 3
        c.move_to(fx + sgn * 16, inner); c.curve_to(fx + sgn * 28, inner - 4, fx + sgn * 38, outer - 4, fx + sgn * 47, outer); c.stroke()
    # nose
    c.set_source_rgba(*rgb(dk(skin, 0.72)), 0.9); c.set_line_width(4)
    nx = turn * 24
    c.move_to(nx + 3, 6); c.curve_to(nx - 5, 20, nx - 6, 26, nx + 4, 28); c.stroke()
    # mouth
    mx, my = turn * 14, 48
    sm, op = st["smile"], max(0, st["mopen"])
    if op > 0.06:
        c.set_source_rgb(*rgb((92, 42, 38)))
        c.save(); c.translate(mx, my + 2); c.scale(1, max(0.2, op)); c.arc(0, 0, 15, 0, 2 * math.pi); c.restore(); c.fill()
    c.set_source_rgb(*rgb((110, 56, 48))); c.set_line_width(4.5)
    c.move_to(mx - 17, my - sm * 3); c.curve_to(mx - 6, my + sm * 9, mx + 6, my + sm * 9, mx + 17, my - sm * 3); c.stroke()
    # front hair
    c.set_source_rgb(*rgb(hair)); _hair_front(c, P["hairstyle"]); c.fill()
    c.restore()
    # ---- arms (in front)
    sl, sr = (-140, -270), (140, -270)
    hl, fl = _arm(c, sl, st["lu"], st["lf"], top, skin, st["lhand"])
    hr, fr = _arm(c, sr, st["ru"], st["rf"], top, skin, st["rhand"])
    ph = st["phone"]
    if ph >= 0.5:
        pos = ((hl[0] + hr[0]) / 2, (hl[1] + hr[1]) / 2) if abs(hl[0] - hr[0]) < 70 and abs(hl[1] - hr[1]) < 70 else hr
        _phone(c, pos, st["phang"], st["glow"])
    hcol = (86, 140, 196) if st.get("gloves", 0) > .5 else skin
    _hand(c, hl, fl, hcol, st["lhand"])
    _hand(c, hr, fr, hcol, st["rhand"])
    c.restore()

def composite(img, drawers, box, a=1.0, clip=None, clipbg=(248, 245, 238), ring=(205, 196, 180)):
    """drawers: list of (who, state) in screen px space. box: region (x0,y0,x1,y1) to render."""
    x0, y0, x1, y1 = [int(v) for v in box]
    x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(img.width, x1), min(img.height, y1)
    w, h = x1 - x0, y1 - y0
    if w <= 0 or h <= 0 or a <= 0.01: return
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    c = cairo.Context(surf); c.translate(-x0, -y0)
    c.push_group()
    if clip:
        cx, cy, r = clip
        c.arc(cx, cy, r, 0, 2 * math.pi); c.set_source_rgb(*rgb(clipbg)); c.fill_preserve(); c.save(); c.clip()
    for who, st in drawers: draw_char(c, who, st)
    if clip:
        c.restore(); c.arc(cx, cy, r, 0, 2 * math.pi); c.set_source_rgb(*rgb(ring)); c.set_line_width(3); c.stroke()
    c.pop_group_to_source(); c.paint_with_alpha(a)
    surf.flush()
    buf = np.ndarray((h, surf.get_stride() // 4, 4), np.uint8, surf.get_data())[:, :w]
    al = buf[..., 3:4].astype(np.float32) / 255.0
    if al.max() <= 0: return
    src = buf[..., [2, 1, 0]].astype(np.float32)
    reg = np.asarray(img.crop((x0, y0, x1, y1))).astype(np.float32)
    out = reg * (1 - al) + src
    img.paste(Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)), (x0, y0))

def cstate(track, t, **over):
    st = life(track.at(t), t); st.update(over); return st


def render_layer(W, H, items):
    """items: list of (who, state, alpha). Returns premultiplied BGRA uint8 array (H, W, 4) or None."""
    items = [i for i in items if i[2] > .01 and i[1].get("a", 1) > .01]
    if not items: return None
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(surf)
    for who, st, a in items:
        c.push_group(); draw_char(c, who, st); c.pop_group_to_source(); c.paint_with_alpha(a * st.get("a", 1))
    surf.flush()
    return np.ndarray((H, surf.get_stride() // 4, 4), np.uint8, surf.get_data())[:, :W].copy()


def hand_pos(st, side="r"):
    """Screen position of a character's hand (ignores breathing/lean) — for attaching props."""
    sh = (140, -270) if side == "r" else (-140, -270)
    u, f = (st["ru"], st["rf"]) if side == "r" else (st["lu"], st["lf"])
    ex, ey = sh[0] + 150 * math.sin(u), sh[1] + 150 * math.cos(u)
    hx, hy = ex + 138 * math.sin(f), ey + 138 * math.cos(f)
    return st["x"] + hx * st["s"], st["y"] + hy * st["s"]
