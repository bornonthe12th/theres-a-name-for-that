"""The literal straw man: procedurally built from individual straws.
draw_straw(..., build=p) flies straws in and binds them; fall() gives a knock-down angle; placard adds a sign."""
import math, random
from .brand import *
from .draw import text, F

SKEL = dict(spine=((0, -282), (0, -150)), la=((0, -258), (-112, -168)), ra=((0, -258), (112, -168)),
            ll=((0, -150), (-58, 0)), rl=((0, -150), (58, 0)))
THICK = dict(spine=24, la=11, ra=11, ll=14, rl=14)

def _build(seed=11):
    r = random.Random(seed); out = []
    for k, (p0, p1) in SKEL.items():
        L = math.dist(p0, p1); ux, uy = (p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L; nx, ny = -uy, ux
        for _ in range(int(L / 4.2)):
            off = r.uniform(-THICK[k], THICK[k]); s0 = r.uniform(-0.06, 0.45); s1 = s0 + r.uniform(0.45, 0.75); j = r.uniform(-0.05, 0.05)
            a = (p0[0] + ux * L * s0 + nx * off, p0[1] + uy * L * s0 + ny * off)
            b = (p0[0] + ux * L * s1 + (nx + j * ux) * off + nx * j * 30, p0[1] + uy * L * s1 + ny * off + ny * j * 30)
            out.append([a, b, r.choice(STRAW), r.choice((2, 2, 3))])
    cx, cy, R = 0, -330, 44
    for _ in range(110):
        th = r.uniform(0, 2 * math.pi); rr = r.uniform(R * 0.15, R); l = r.uniform(14, 30)
        tx, ty = -math.sin(th), math.cos(th); px, py = cx + rr * math.cos(th), cy + rr * math.sin(th)
        out.append([(px - tx * l / 2, py - ty * l / 2), (px + tx * l / 2, py + ty * l / 2), r.choice(STRAW), 2])
    for (hx, hy), ang in (((-112, -168), 3.8), ((112, -168), -0.6), ((-58, 0), 2.0), ((58, 0), 1.1)):
        for _ in range(9):
            aa = ang + r.uniform(-0.6, 0.6); l = r.uniform(14, 28)
            out.append([(hx, hy), (hx + l * math.cos(aa), hy + l * math.sin(aa) * 0.6 + (8 if hy == 0 else 0)), r.choice(STRAW), 2])
    out.sort(key=lambda s: -(s[0][1] + s[1][1]) / 2 + r.uniform(-25, 25))
    # flight path for assembly: each straw starts scattered, spinning
    for i, s in enumerate(out):
        mx, my = (s[0][0] + s[1][0]) / 2, (s[0][1] + s[1][1]) / 2
        ang = r.uniform(0, 2 * math.pi); dist = r.uniform(260, 700)
        s.append((mx + math.cos(ang) * dist, my + math.sin(ang) * dist * .6 - 120, r.uniform(-3, 3)))
        s.append(i / len(out))  # build order 0..1
    ties = [((-14, -282), (14, -282)), ((-26, -150), (26, -150)), ((-100, -184), (-86, -170)), ((100, -184), (86, -170)),
            ((-60, -26), (-40, -26)), ((40, -26), (60, -26))]
    return out, ties
STRAWS, TIES = _build()

def fall(t, t0, d=0.75, ang=1.42):
    """Knock-down angle: accelerating topple, small settle bounce."""
    x = ramp(t, t0, t0 + d)
    if x <= 0: return 0.0
    y = (x / 0.8) ** 2 if x < 0.8 else 1 - 0.05 * math.sin((x - 0.8) / 0.2 * math.pi)
    return ang * y

def fall_back(t, t0, d=0.6):
    """Topple away from camera: returns vertical squash 1 -> ~0.18 with a small bounce."""
    x = ramp(t, t0, t0 + d)
    if x <= 0: return 1.0
    y = (x / 0.8) ** 2 if x < 0.8 else 1 - 0.06 * math.sin((x - 0.8) / 0.2 * math.pi)
    return 1 - 0.82 * y

def wobble(t, t0, amp=0.12, d=0.9):
    """Hit reaction without falling."""
    x = ramp(t, t0, t0 + d)
    return 0 if x <= 0 or x >= 1 else amp * math.sin(x * math.pi * 4) * (1 - x)

def draw_straw(d, cx, cy, s=1.0, rot=0.0, pivot=(58, 0), build=1.0, a=1.0, shake=0.0, t=0.0, squash=1.0):
    c, sn = math.cos(rot), math.sin(rot)
    def T(pt):
        x, y = pt[0] - pivot[0], pt[1] - pivot[1]
        x, y = x * c - y * sn, x * sn + y * c
        return (cx + (x + pivot[0]) * s, cy + (y + pivot[1]) * s * squash)
    if a <= .01: return
    for (p0, p1, col, w, (fx, fy, fr), order) in STRAWS:
        lp = clamp((build - order * 0.75) / 0.25)
        if lp <= 0: continue
        e = eout(lp)
        if e < 1:
            mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
            hx, hy = (p1[0] - p0[0]) / 2, (p1[1] - p0[1]) / 2
            ang = fr * (1 - e); ca, sa = math.cos(ang), math.sin(ang)
            hx, hy = hx * ca - hy * sa, hx * sa + hy * ca
            cxm, cym = fx + (mx - fx) * e, fy + (my - fy) * e
            q0, q1 = (cxm - hx, cym - hy), (cxm + hx, cym + hy)
            aa = a * min(1, lp * 3)
        else:
            q0, q1, aa = p0, p1, a
        if shake:
            j = math.sin(t * 50 + p0[0]) * shake * 3
            q0 = (q0[0] + j, q0[1]); q1 = (q1[0] + j, q1[1])
        d.line([T(q0), T(q1)], fill=ink(col, aa), width=max(1, round(w * s)))
    if build > 0.97:
        ta = a * ramp(build, 0.97, 1.0)
        for p0, p1 in TIES:
            d.line([T(p0), T(p1)], fill=ink((120, 92, 44), ta), width=max(2, round(4 * s)))

def placard(d, cx, cy, s, txt, a, rot=0.0, pivot=(58, 0)):
    """A sign held at the straw man's raised hand position (drawn upright)."""
    if a <= .01: return
    c, sn = math.cos(rot), math.sin(rot)
    def T(pt):
        x, y = pt[0] - pivot[0], pt[1] - pivot[1]
        x, y = x * c - y * sn, x * sn + y * c
        return (cx + (x + pivot[0]) * s, cy + (y + pivot[1]) * s)
    hx, hy = T((112, -168)); tx, ty = T((126, -330))
    d.line([(hx, hy), (tx, ty)], fill=ink((150, 112, 60), a), width=max(3, int(6 * s)))
    f = F("sansbb", int(34 * s)); w = f.getlength(txt) + 40 * s; h = 74 * s
    d.rounded_rectangle((tx - w / 2, ty - h, tx + w / 2, ty), int(8 * s), fill=ink(CARD, a), outline=ink(INK, a), width=max(2, int(3 * s)))
    d.text((tx, ty - h / 2), txt, font=f, fill=ink(RED, a, CARD), anchor="mm")

def ghost(d, cx, cy, s, a, p=1.0, col=GREY):
    from .draw import dashed
    def T(pt): return (cx + pt[0] * s, cy + pt[1] * s)
    circ = [(0 + 44 * math.cos(2 * math.pi * k / 48), -330 + 44 * math.sin(2 * math.pi * k / 48)) for k in range(49)]
    dashed(d, [T(q) for q in circ], col, a, width=max(2, round(3 * s)), dash=10, gap=8, p=p)
    for k in SKEL:
        dashed(d, [T(SKEL[k][0]), T(SKEL[k][1])], col, a, width=max(2, round(3 * s)), dash=10, gap=8, p=p)
