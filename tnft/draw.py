"""Reusable editorial components: kinetic type, highlighter, cards, posts, stamps, arrows, bubbles, tallies, morphs."""
import math, random
from PIL import Image, ImageDraw
from .brand import *

# ---------------- type ----------------
def layout(text, font, x, y, maxw, lh, align="left"):
    """Word layout. Returns list of dict(w,x,y,wl,line). y is the first baseline."""
    words = text.split(); sp = font.getlength(" ")
    lines, cur, cw = [], [], 0
    for w in words:
        if w == "\\n":
            lines.append((cur, cw)); cur, cw = [], 0; continue
        wl = font.getlength(w)
        if cur and cw + sp + wl > maxw:
            lines.append((cur, cw)); cur, cw = [], 0
        cw = cw + (sp if cur else 0) + wl; cur.append((w, wl))
    if cur: lines.append((cur, cw))
    out = []
    for li, (ws, lw) in enumerate(lines):
        xx = x if align == "left" else x - lw / 2 if align == "center" else x - lw
        for w, wl in ws:
            out.append(dict(w=w, x=xx, y=y + li * lh, wl=wl, line=li)); xx += wl + sp
    return out

def nlines(lay): return lay[-1]["line"] + 1 if lay else 0

def rects(lay, i0, i1):
    r = {}
    for k in range(i0, i1 + 1):
        w = lay[k]; x0, x1 = w["x"], w["x"] + w["wl"]; q = r.get(w["line"])
        r[w["line"]] = [x0, w["y"], x1] if q is None else [min(q[0], x0), q[1], max(q[2], x1)]
    return [r[k] for k in sorted(r)]

def highlight(d, rs, p, size, col=YEL, a=1.0, pad=8, bg=PAPER):
    if p <= 0 or a <= 0.01: return
    tot = sum(r[2] - r[0] + 2 * pad for r in rs); rem = tot * p
    for x0, y, x1 in rs:
        if rem <= 0: break
        seg = min(x1 - x0 + 2 * pad, rem); rem -= seg
        top, bot = y - size * 0.80, y + size * 0.20; xa = x0 - pad
        d.polygon([(xa, top + 3), (xa + seg, top), (xa + seg - 2, bot), (xa + 2, bot + 2)], fill=ink(col, 0.82 * a, bg))

def strike(d, rs, p, size, col=RED, a=1.0, width=5, bg=PAPER):
    if p <= 0 or a <= 0.01: return
    tot = sum(r[2] - r[0] + 12 for r in rs); rem = tot * p
    for x0, y, x1 in rs:
        if rem <= 0: break
        seg = min(x1 - x0 + 12, rem); rem -= seg; yy = y - size * 0.3
        d.line([(x0 - 6, yy + 2), (x0 - 6 + seg, yy - 2)], fill=ink(col, a, bg), width=width)

def underline(d, rs, p, col=RED, a=1.0, off=14, dash=True, bg=PAPER):
    for x0, y, x1 in rs:
        if p <= 0 or a <= .01: return
        pts = [(x0, y + off), (x0 + (x1 - x0) * p, y + off)]
        dashed(d, pts, col, a, 3, 9 if dash else 10000, 6, bg=bg)

def words(d, lay, font, t, A, color=INK, wtimes=None, rise=10, bg=PAPER, colors=None):
    """Kinetic words: each fades/rises in at its narration time."""
    for i, w in enumerate(lay):
        if wtimes is None: a, dy = 1.0, 0
        else:
            a = eout(ramp(t, wtimes[i] - 0.06, wtimes[i] + 0.22)); dy = rise * (1 - a)
        if a * A <= 0.01: continue
        c = colors[i] if colors and colors[i] else color
        d.text((w["x"], w["y"] + dy), w["w"], font=font, fill=mix(bg, c, a * A), anchor="ls")

def text(d, xy, s, font, color, a, anchor="ls", bg=PAPER):
    if a > 0.01: d.text(xy, s, font=font, fill=mix(bg, color, a), anchor=anchor)

def label(d, xy, s, a, col=GREY, size=22, anchor="ls", bg=PAPER, track=2):
    """Letter-spaced mono caps label."""
    if a <= .01: return
    f = F("monom", size); s = s.upper()
    total = sum(f.getlength(ch) for ch in s) + track * (len(s) - 1)
    x, y = xy
    if anchor[0] == "m": x -= total / 2
    elif anchor[0] == "r": x -= total
    for ch in s:
        d.text((x, y), ch, font=f, fill=mix(bg, col, a), anchor="l" + anchor[1]); x += f.getlength(ch) + track

# ---------------- shapes ----------------
def card(d, box, a, fill=CARD, edge=LINE, shadow=True, r=22):
    if a <= 0.01: return
    x0, y0, x1, y1 = box
    if shadow: d.rounded_rectangle((x0 + 3, y0 + 10, x1 + 3, y1 + 10), r, fill=ink((205, 196, 180), a))
    d.rounded_rectangle(box, r, fill=ink(fill, a), outline=ink(edge, a), width=2)

def line_p(d, p0, p1, p, col, a, width=3, bg=PAPER):
    if p <= 0 or a <= 0.01: return
    d.line([p0, (p0[0] + (p1[0] - p0[0]) * p, p0[1] + (p1[1] - p0[1]) * p)], fill=ink(col, a, bg), width=width)

def arrow(d, p0, p1, p, col, a, width=3, head=16, bg=PAPER):
    if p <= 0 or a <= 0.01: return
    x = p0[0] + (p1[0] - p0[0]) * p; y = p0[1] + (p1[1] - p0[1]) * p
    d.line([p0, (x, y)], fill=ink(col, a, bg), width=width)
    ang = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    for s in (-1, 1):
        aa = ang + math.pi + s * 0.45
        d.line([(x, y), (x + head * math.cos(aa), y + head * math.sin(aa))], fill=ink(col, a, bg), width=width)

def dashed(d, pts, col, a, width=3, dash=12, gap=9, p=1.0, bg=PAPER):
    if a <= 0.01 or p <= 0: return
    total = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)) * p
    pos, on, left = 0, True, dash
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]; L = math.dist(pts[i], pts[i + 1]); s = 0
        if L == 0: continue
        while s < L and pos < total:
            st = min(left, L - s, total - pos)
            if on:
                d.line([(x0 + (x1 - x0) * s / L, y0 + (y1 - y0) * s / L), (x0 + (x1 - x0) * (s + st) / L, y0 + (y1 - y0) * (s + st) / L)],
                       fill=ink(col, a, bg), width=width)
            s += st; pos += st; left -= st
            if left <= 0: on = not on; left = dash if on else gap

def heart(d, cx, cy, r, col, a, bg=PAPER):
    if a <= .01: return
    c = ink(col, a, bg)
    d.ellipse((cx - r, cy - r * .9, cx, cy + r * .1), fill=c); d.ellipse((cx, cy - r * .9, cx + r, cy + r * .1), fill=c)
    d.polygon([(cx - r * .98, cy - r * .25), (cx + r * .98, cy - r * .25), (cx, cy + r)], fill=c)

def bubble(d, x, y, w, a, flip=False, lines=2, h=74):
    """Skeleton speech bubble (content implied). (x, y) = bottom-centre."""
    if a <= .01: return
    card(d, (x - w / 2, y - h, x + w / 2, y), a, shadow=False, r=18)
    tx = x + (-30 if not flip else 30); tip = tx + (8 if not flip else -8)
    d.polygon([(tx - 13, y - 2), (tx + 13, y - 2), (tip, y + 20)], fill=ink(CARD, a))
    d.line([(tx - 13, y), (tip, y + 20), (tx + 13, y)], fill=ink(LINE, a), width=2)
    for i in range(lines):
        ww = (w - 50) * (1 if i == 0 else .55)
        d.rounded_rectangle((x - w / 2 + 22, y - h + 20 + i * 22, x - w / 2 + 22 + ww, y - h + 31 + i * 22), 5, fill=ink(LINE, a, CARD))

def say(d, x, y, s, font, a, maxw=760, tail="left", col=INK, accent=None, pad=34, lh=None):
    """Speech bubble with real text. (x, y) = bubble top-left. accent: {word_index: colour}. Returns bottom y."""
    if a <= .01: return y
    lh = lh or int(font.size * 1.25)
    lay = layout(s, font, x + pad, y + pad + font.size * .85, maxw - 2 * pad, lh)
    w = max(l["x"] + l["wl"] for l in lay) - x + pad
    h = nlines(lay) * lh + 2 * pad - (lh - font.size) + 4
    card(d, (x, y, x + w, y + h), a, r=26)
    tx = x + (70 if tail == "left" else w - 70)
    tip = (tx + (-26 if tail == "left" else 26), y + h + 34)
    d.polygon([(tx - 20, y + h - 2), (tx + 20, y + h - 2), tip], fill=ink(CARD, a))
    d.line([(tx - 20, y + h), tip, (tx + 20, y + h)], fill=ink(LINE, a), width=2)
    for i, l in enumerate(lay):
        c = (accent or {}).get(i, col)
        d.text((l["x"], l["y"]), l["w"], font=font, fill=ink(c, a, CARD), anchor="ls")
    return y + h

def tally(d, t, A, rows, x, y, width=600, size=30):
    """Dry scoreboard: rows = [(name, value, t_in, colour)]"""
    f = F("mono", size); fb = F("monom", size)
    for i, (name, val, t0, col) in enumerate(rows):
        a = A * E(t, t0); yy = y + i * int(size * 1.9)
        text(d, (x, yy), name, f, INK, a)
        w = f.getlength(name)
        dashed(d, [(x + w + 16, yy - 9), (x + width - 30, yy - 9)], LINE, a, 2, 4, 6)
        text(d, (x + width, yy), val, fb, col, a, "rs")

def stamp(d, cx, cy, s, t, t0, col=RED, size=120, rot_hint=-6):
    """Rubber-stamp word that slams in at t0 (scale overshoot)."""
    if t < t0: return
    k = ramp(t, t0, t0 + .22); sc = 1.6 - .6 * eout(k)
    a = min(1, k * 3)
    f = F("sansbb", int(size * sc))
    w = f.getlength(s); h = size * sc
    pad = 24 * sc
    box = (cx - w / 2 - pad, cy - h * .62 - pad * .6, cx + w / 2 + pad, cy + h * .30 + pad * .6)
    d.rounded_rectangle(box, int(10 * sc), outline=ink(col, a), width=max(4, int(8 * sc)))
    d.text((cx, cy), s, font=f, fill=ink(col, a), anchor="ms")

def phone_ui(d, box, a, oy=0):
    x0, y0, x1, y1 = box
    d.rounded_rectangle((x0, y0 + oy, x1, y1 + oy), 34, fill=ink(CARD, a), outline=ink(INK, a), width=5)
    mx = (x0 + x1) / 2
    d.rounded_rectangle((mx - 36, y0 + 20 + oy, mx + 36, y0 + 32 + oy), 6, fill=ink(INK, a))
    for i, w in enumerate((.8, .6, .9, .5, .7)):
        yy = y0 + 80 + oy + i * 70
        if yy > y1 - 60: break
        d.ellipse((x0 + 30, yy, x0 + 60, yy + 30), fill=ink(LINE, a, CARD))
        d.rounded_rectangle((x0 + 76, yy + 9, x0 + 76 + (x1 - x0 - 110) * w, yy + 21), 6, fill=ink(LINE, a, CARD))

def post(d, x0, y0, x1, handle, meta, body, f, lh, t, a, wt=None, likes=None, likec=GREY, avatar=(196, 186, 168),
         marks=(), pad=44):
    """Social post card. marks: list of (i0, i1, kind, p) with kind in hl/strike/red."""
    lay = layout(body, f, x0 + pad, y0 + 150, x1 - x0 - 2 * pad, lh)
    y1 = y0 + 150 + (nlines(lay) - 1) * lh + (110 if likes is not None else 60)
    card(d, (x0, y0, x1, y1), a)
    if a <= .01: return y1, lay
    d.ellipse((x0 + 36, y0 + 32, x0 + 100, y0 + 96), fill=ink(avatar, a, CARD))
    fh = F("sansb", 32)
    text(d, (x0 + 120, y0 + 75), handle, fh, INK, a, bg=CARD)
    text(d, (x0 + 132 + fh.getlength(handle), y0 + 75), meta, F("sans", 30), GREY, a, bg=CARD)
    cols = [None] * len(lay)
    for (i0, i1, kind, p) in marks:
        if kind == "hl": highlight(d, rects(lay, i0, i1), p, f.size, a=a, bg=CARD)
        if kind == "redhl": highlight(d, rects(lay, i0, i1), p, f.size, col=(232, 160, 140), a=a, bg=CARD)
    words(d, lay, f, t, a, wtimes=wt, bg=CARD, rise=6)
    for (i0, i1, kind, p) in marks:
        if kind == "strike": strike(d, rects(lay, i0, i1), p, f.size, a=a, bg=CARD)
    if likes is not None:
        heart(d, x0 + 62, y1 - 48, 15, likec, a, CARD)
        text(d, (x0 + 92, y1 - 36), likes, F("sansm", 30), GREY, a, bg=CARD)
    return y1, lay

# ---------------- morphs ----------------
_GLYPHS = {}
def glyph(ch, font, col):
    k = (ch, font.path, font.size, col)
    if k not in _GLYPHS:
        bb = font.getbbox(ch); w, h = max(2, bb[2] - bb[0] + 12), font.size * 2
        im = Image.new("RGBA", (int(w), int(h)), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((6 - bb[0], font.size * 1.2), ch, font=font, fill=col + (255,), anchor="ls")
        _GLYPHS[k] = im
    return _GLYPHS[k]

def scramble(img, x, y, s1, s2, font, p, col1=INK, col2=RED, seed=1, chaos=1.0, align="center", a=1.0):
    """Text distortion morph: s1's letters wobble, tumble and resolve into s2 (p 0..1)."""
    if a <= .01: return
    r = random.Random(seed)
    n = max(len(s1), len(s2))
    w1 = font.getlength(s1); w2 = font.getlength(s2)
    x1s = x - (w1 / 2 if align == "center" else 0); x2s = x - (w2 / 2 if align == "center" else 0)
    def xs(s, x0):
        out, xx = [], x0
        for ch in s: out.append(xx); xx += font.getlength(ch)
        return out
    p1, p2 = xs(s1, x1s), xs(s2, x2s)
    for i in range(n):
        # each glyph flips from source to target at its own moment
        ti = .25 + .5 * (i / max(1, n - 1)) * .6 + r.uniform(-.08, .08)
        chaos_k = math.sin(math.pi * clamp(p)) * chaos
        src = i < len(s1); dst = i < len(s2)
        use2 = p > ti
        if use2 and not dst: continue
        if not use2 and not src: continue
        ch = s2[i] if use2 else s1[i]
        if ch == " ": continue
        bx = (p2[i] if use2 else p1[i])
        if src and dst: bx = p1[i] + (p2[i] - p1[i]) * ease(p)
        jitx = r.uniform(-1, 1) * 26 * chaos_k; jity = r.uniform(-1, 1) * 40 * chaos_k
        rot = r.uniform(-1, 1) * 38 * chaos_k
        c = mix(col1, col2, ease(ramp(p, .3, .8)))
        c = mix(PAPER, c, a)
        g = glyph(ch, font, c)
        if abs(rot) > .5: g = g.rotate(rot, resample=Image.BICUBIC, expand=True)
        g0 = glyph(ch, font, c)
        img.paste(g, (int(bx - 6 + jitx - (g.width - g0.width) / 2), int(y - font.size * 1.2 + jity - (g.height - g0.height) / 2)), g)

def wordmark(d, cx, y, size, a, sub=None, t=0, t0=0):
    """Series wordmark: serif title + highlighter swipe under 'Name'."""
    f = F("serifb", size)
    s1, s2, s3 = "There's a ", "Name", " for That"
    w = f.getlength(s1 + s2 + s3); x = cx - w / 2
    xn = x + f.getlength(s1); wn = f.getlength(s2)
    p = ease(ramp(t, t0 + .15, t0 + .6))
    if p > 0 and a > .01:
        highlight(d, [[xn, y, xn + wn]], p, size, a=a, pad=10)
    text(d, (x, y), s1 + s2 + s3, f, INK, a)
    if sub: label(d, (cx, y + size * .75), sub, a, GREY, max(18, size // 4), "ms")
