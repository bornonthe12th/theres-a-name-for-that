"""There's a Name for That — Episode 03: Whataboutism.
Household example (shared flat: dishes vs laundry). Episode metaphor: attention redirected — a spotlight
that swings from one issue to another, and an arrow of criticism deflected away from its target.
Every timing is a word in the narration (c.at / c.times)."""
import os, math, random
from tnft.brand import *
from tnft.draw import *
from tnft import props as PR
from tnft.rig import Track, P, cstate
from tnft.engine import Scene, Episode
from tnft.timing import Narration

HERE = os.path.dirname(os.path.abspath(__file__))
CX = 540
Q = "Have you ever raised a complaint only to find yourself being criticised instead?"
SINK = (240, 1000); WASH = (700, 670, 310, 330)
SAM_LINE = "Could you stop leaving dirty dishes in the sink?"
DAN_LINE = "What about when you left your clothes in the washing machine for two days?"

def shake(t, t0, amp=10, d=.35):
    k = ramp(t, t0, t0 + d)
    if k <= 0 or k >= 1: return 0, 0
    return amp * (1 - k) * math.sin(t * 90), amp * (1 - k) * math.cos(t * 77)

def push_cam(c, amt=.035): return 1.0 + amt * ease(c.p), 0, 0

def kitchen(c, top=560, mess=1.0, laundry=1.0, stink=0.0, dish_a=1.0, shakes=0.0):
    t = c.t
    def k(cx):
        PR.wall_tiles(cx, 0, top, 1080, SINK[1])
        PR.window(cx, 380, top + 50, 300, 230)
        PR.counter(cx, 0, 1080, SINK[1], cab_h=480)
        PR.sink(cx, SINK[0], SINK[1])
        PR.washer(cx, *WASH, laundry=laundry, stink=stink, t=t)
    PR.patch(c.img, (0, top, 1080, 1560), k, c.A)
    if dish_a > .01:
        PR.patch(c.img, (0, top, 700, SINK[1] + 30), lambda cx: PR.dishes(cx, SINK[0], SINK[1] + 2, mess, shake=shakes, t=t), c.A * dish_a)

def wash_centre(): x, y, w, h = WASH; return x + w / 2, y + 54 + (h - 54) / 2

# ===================== 0. cold open: complaint, then counter-complaint =====================
def s_open(c):
    t, d, A = c.t, c.d, c.A
    T = c.times("have you ever raised a complaint only to find yourself being criticized instead")
    kitchen(c, top=640, shakes=1 - ramp(t, 0, .5))
    PR.spotlight(c.img, (SINK[0], 600), (SINK[0], SINK[1] - 40), 150, A * .8 * (1 - ease(ramp(t, T[10] - .3, T[10] + .2))))
    PR.spotlight(c.img, (wash_centre()[0], 600), wash_centre(), 150, A * .8 * ease(ramp(t, T[10] - .3, T[10] + .2)))
    f = F("serif", 68)
    lay = layout(Q, f, CX, 300, 880, 84, "center")
    highlight(d, rects(lay, 10, 12), ease(ramp(t, T[10], T[12] + .4)), 68, a=A)
    words(d, lay, f, t, A, wtimes=T)
    sam = Track(dict(x=250, y=1950, s=1.3, seed=1, **P("relaxed", ru=-2.75, rf=-2.85, rhand=1, turn=.1, lookx=.3, looky=-.5, angry=.5, talk=.8)), [
        (T[6], dict(talk=0), .3),
        (T[10] - .2, P("defend", turn=.45, lookx=1, brow=1.3, sad=.6, mopen=.35), .4)])
    dan = Track(dict(x=840, y=1950, s=1.3, seed=2, **P("relaxed", turn=-.45, lookx=-1, brow=.8, sad=.2)), [
        (T[6], P("point_l", turn=-.45, lookx=-1, angry=.8, talk=.9), .4),
        (T[12], dict(talk=0, smile=.2), .3)])
    c.chars([("sam", cstate(sam, t)), ("dan", cstate(dan, t))])

# ===================== 1. 1974: a letter to the editor =====================
def s_letter(c):
    t, d, A = c.t, c.d, c.A
    t0 = c.at("1974")
    text(d, (CX, 380), "1974", F("serifb", 150), INK, A * E(t, t0 - .1), "ms")
    k = EB(t, c.at("a reader") - .3, .55); oy = 80 * (1 - k); a = A * min(1, k * 2)
    box = (110, 470 + oy, 970, 1350 + oy)
    PR.newsprint(d, box, a, cols=3, title_h=90)
    if a > .01:
        text(d, (CX, 540 + oy), "LETTERS TO THE EDITOR", F("serifbb", 50), INK, a, "ms", bg=(232, 222, 196))
        d.line([(150, 565 + oy), (930, 565 + oy)], fill=ink(INK, a), width=3)
    tw = c.at("whatabouts")
    kc = EB(t, tw - .25, .45)
    if kc > 0:
        cb = (200, 820 + oy, 880, 1000 + oy)
        card(d, cb, A * min(1, kc * 2), r=6)
        f = F("serifbi", 76)
        s = "“…the Whatabouts.”"
        w = f.getlength(s); x = CX - w / 2
        xw = x + f.getlength("“…the "); ww = f.getlength("Whatabouts")
        highlight(d, [[xw, 940 + oy, xw + ww]], ease(ramp(t, tw, tw + .5)), 76, a=A, bg=CARD)
        text(d, (x, 940 + oy), s, f, INK, A * min(1, kc * 2), bg=CARD)
    label(d, (CX, 1420), "a reader's letter · the irish times", A * E(t, c.at("irish") - .1), GREY, 24, "ms")
    lt = c.at("described")
    label(d, (CX, 1462), "named a group of people", A * E(t, lt + .4), GREY, 20, "ms")

def cam_letter(c): return push_cam(c, .04)

# ===================== 2. the conflict: criticism deflected =====================
def s_conflict(c):
    t, d, A = c.t, c.d, c.A
    tw, tcr, tpt, twr = c.at("whenever"), c.at("criticized"), c.at("pointed"), c.at("wrongdoings")
    label(d, (CX, 300), "northern ireland · the troubles", A * E(t, c.at("northern") - .1), GREY, 24, "ms")
    f = F("serifi", 64)
    l1 = layout("Whenever one side was criticised,", f, CX, 420, 900, 76, "center")
    words(d, l1, f, t, A, wtimes=[tw, c.at("one side"), c.at("side"), c.at("was"), tcr])
    l2 = layout("they pointed to the other.", f, CX, 510, 900, 76, "center")
    highlight(d, rects(l2, 1, 1), ease(ramp(t, tpt, tpt + .4)), 64, a=A)
    words(d, l2, f, t, A, wtimes=[c.at("they"), tpt, c.at("to the"), c.at("the other"), c.at("other")])
    gA, gB = (110, 128, 130), (150, 138, 118)
    ka = E(t, tw - .2, .6)
    def pawns(cx):
        for i, x in enumerate((180, 300, 240)):
            PR.pawn(cx, x, 1320 if i < 2 else 1380, 1.25 if i < 2 else 1.35, gA, ka)
        for i, x in enumerate((780, 900, 840)):
            PR.pawn(cx, x, 1320 if i < 2 else 1380, 1.25 if i < 2 else 1.35, gB, ka)
    PR.patch(c.img, (0, 1000, 1080, 1420), pawns, A)
    label(d, (240, 1440), "one side", A * ka, INK, 24, "ms")
    label(d, (840, 1440), "the other", A * ka, INK, 24, "ms")
    # criticism arrives at side A...
    arrow(d, (240, 640), (240, 1080), ease(ramp(t, tcr - .5, tcr)), RED, A, 6, 22)
    label(d, (268, 700), "criticism", A * E(t, tcr - .5), RED, 22)
    # ...and is redirected at side B
    p = ease(ramp(t, tpt - .1, twr + .4))
    if p > 0:
        pts = [(300 + 480 * u, 1060 - 260 * math.sin(math.pi * u)) for u in [k / 30 * p for k in range(31)]]
        d.line(pts, fill=ink(RED, A), width=6)
        x, y = pts[-1]; x0_, y0_ = pts[-3]
        ang = math.atan2(y - y0_, x - x0_)
        for s_ in (-1, 1):
            aa = ang + math.pi + s_ * .45; d.line([(x, y), (x + 22 * math.cos(aa), y + 22 * math.sin(aa))], fill=ink(RED, A), width=6)
    text(d, (CX, 760), "“what about…?”", F("serifbi", 54), RED, A * E(t, tpt + .2), "ms")

# ===================== 3. whataboutism & the Cold War =====================
def s_cold(c):
    t, d, A = c.t, c.d, c.A
    tw, ta, ti = c.times("what about ism")
    f = F("serifb", 120)
    parts = [("What", tw), ("about", ta), ("ism", ti)]
    total = sum(f.getlength(p) for p, _ in parts); x = CX - total / 2
    for i, (p, tp) in enumerate(parts):
        k = EB(t, tp - .05, .35)
        text(d, (x, 420 - 30 * (1 - k)), p, f, RED if p == "about" else INK, A * min(1, k * 2))
        x += f.getlength(p)
    label(d, (CX, 500), "later associated with", A * E(t, c.at("later") - .1), GREY, 24, "ms")
    ts, tc = c.at("soviet"), c.at("cold war")
    text(d, (CX, 600), "Soviet propaganda", F("serif", 70), INK, A * E(t, ts - .1), "ms")
    label(d, (CX, 660), "during the cold war", A * E(t, tc - .1), INK, 26, "ms")
    tk = E(t, ts - .4, .6)
    PR.patch(c.img, (100, 700, 1080, 1460), lambda cx: PR.tower(cx, 300, 1420, 560, t=t, waves=tk), A * tk)
    kb = EB(t, c.at("propaganda") + .2, .5)
    if kb > 0:
        bx = (470, 860, 930, 1080)
        d.rectangle((bx[0] + 8, bx[1] + 10, bx[2] + 8, bx[3] + 10), fill=ink((196, 184, 160), A * min(1, kb * 2)))
        d.rectangle(bx, fill=ink(CARD, A * min(1, kb * 2)), outline=ink(RED, A * min(1, kb * 2)), width=6)
        text(d, (700, 950), "AND WHAT", F("sansbb", 64), RED, A * min(1, kb * 2), "ms", bg=CARD)
        text(d, (700, 1030), "ABOUT YOU?", F("sansbb", 64), RED, A * min(1, kb * 2), "ms", bg=CARD)
    label(d, (700, 1140), "the classic reply to criticism", A * E(t, tc + .3), GREY, 20, "ms")

def cam_cold(c): return push_cam(c, .03)

# ===================== 4. everyday life: into a flat =====================
WIN = (640, 1010, 760, 1130)
def s_everyday(c):
    t, d, A = c.t, c.d, c.A
    T = c.times("but we do it in everyday life too")
    f = F("serifi", 72)
    lay = layout("But we do it in everyday life, too.", f, CX, 380, 860, 86, "center")
    highlight(d, rects(lay, 5, 6), ease(ramp(t, T[5], T[6] + .4)), 72, a=A)
    words(d, lay, f, t, A, wtimes=T)
    ka = E(t, c.s0, .6)
    def bld(cx):
        PR.rr(cx, 200, 640, 880, 1500, 6); PR.fill(cx, (206, 178, 150))
        PR.rr(cx, 180, 610, 900, 650, 4); PR.fill(cx, (170, 140, 112))
        for r_ in range(4):
            for k_ in range(4):
                x0 = 260 + k_ * 160; y0 = 700 + r_ * 200
                col = (250, 224, 150) if (r_ == 1 and k_ == 3) else (120, 132, 140)
                PR.rr(cx, x0, y0, x0 + 120, y0 + 130, 4); PR.fill(cx, col)
                PR.rr(cx, x0, y0, x0 + 120, y0 + 130, 4); PR.stroke(cx, (240, 232, 220), 6)
    PR.patch(c.img, (150, 580, 940, 1520), bld, A * ka)

def cam_everyday(c):
    k = einout(ramp(c.t, c.s1 - .8, c.s1 + .05))
    z = 1 + 3.0 * k
    tx, ty = 740 + 60 - 540, 900 + 65 - 960   # lit window centre (row 1, col 3)
    return z + .02 * ease(c.p), -tx * z * k, -ty * z * k

# ===================== 5. the flat: dishes vs laundry =====================
def s_flat(c):
    t, d, A = c.t, c.d, c.A
    ts, tq = c.at("says"), c.at("could you")
    tr, twa = c.at("responds"), c.at("what about when")
    td = c.at("two days")
    kitchen(c, top=600, stink=ease(ramp(t, td, td + .6)))
    sw = ease(ramp(t, twa - .1, twa + .45))
    ca, cb = (SINK[0], SINK[1] - 40), wash_centre()
    tgt = (ca[0] + (cb[0] - ca[0]) * sw, ca[1] + (cb[1] - ca[1]) * sw)
    PR.spotlight(c.img, (CX, 580), tgt, 160, A * .85 * E(t, tq - .2, .4))
    label(d, (CX, 290), "a shared flat", A * E(t, c.at("sharing") - .1) * (1 - E(t, tq - .3, .3)), GREY, 26, "ms")
    k1 = EB(t, tq - .2, .4)
    say(d, 80, 240 + 30 * (1 - k1), SAM_LINE, F("sansb", 46), A * min(1, k1 * 2), maxw=720, tail="left", accent={4: RED, 5: RED})
    k2 = EB(t, twa - .25, .4)
    say(d, 250, 470 + 30 * (1 - k2), DAN_LINE, F("sansb", 46), A * min(1, k2 * 2), maxw=760, tail="right", accent={0: RED, 1: RED})
    label(d, (WASH[0] - 24, WASH[1] + 240), "2 days", A * E(t, td + .2), RED, 28, "rs")
    sam = Track(dict(x=230, y=1960, s=1.28, seed=1, **P("relaxed", turn=.4, lookx=1, brow=.4)), [
        (tq - .3, P("relaxed", ru=-2.75, rf=-2.85, rhand=1, turn=.1, lookx=.3, looky=-.5, talk=.8, brow=.6), .45),
        (c.at("sink") + .3, dict(talk=0), .3),
        (twa, P("relaxed", turn=.45, lookx=1, brow=1.2, sad=.5, mopen=.3), .4),
        (c.at("clothes"), dict(sad=.8, mopen=.45, tilt=.06), .3)])
    dan = Track(dict(x=850, y=1960, s=1.28, seed=2, **P("relaxed", turn=-.4, lookx=-1)), [
        (tq + .5, dict(brow=.9, angry=.3), .4),
        (tr, P("relaxed", lu=2.75, lf=2.85, lhand=1, turn=-.1, lookx=-.3, looky=-.5, angry=.7, talk=.9), .45),
        (td + .2, dict(talk=0, smile=.25), .3)])
    c.chars([("sam", cstate(sam, t)), ("dan", cstate(dan, t))])

def cam_flat(c): return push_cam(c, .03)

# ===================== 6. both valid — but the topic has moved =====================
def s_derail(c):
    t, d, A = c.t, c.d, c.A
    tb, tv = c.at("both complaints"), c.at("valid")
    tdi, tl = c.at("dishes"), c.at("laundry")
    f = F("serifb", 70)
    for i, (x0, name) in enumerate(((70, "the dishes"), (555, "the laundry"))):
        k = EB(t, tb - .2 + i * .15, .5); a = A * min(1, k * 2); oy = 40 * (1 - k)
        dim = 1 - .55 * E(t, tl, .4) if i == 0 else 1
        card(d, (x0, 360 + oy, x0 + 445, 740 + oy), a * dim)
        text(d, (x0 + 222, 520 + oy), name, f, INK, a * dim, "ms", bg=CARD)
        vk = E(t, tv - .1 + i * .15, .35)
        label(d, (x0 + 222, 630 + oy), "valid", a * vk * dim, GREEN, 30, "ms", bg=CARD)
    label(d, (292, 810), "unresolved", A * E(t, tl + .2), RED, 28, "ms")
    # the conversation's focus: a pointer that slides from one issue to the other
    sw = einout(ramp(t, c.at("now discussing") - .2, tl + .2))
    px = 292 + 485 * sw
    pa = A * E(t, c.at("instead") - .2)
    if pa > .01:
        d.polygon([(px - 30, 920), (px + 30, 920), (px, 878)], fill=ink(YEL, pa))
        label(d, (px, 965), "the conversation", pa, INK, 24, "ms")
    sam = Track(dict(x=250, y=1960, s=1.25, seed=1, **P("relaxed", ru=-2.75, rf=-2.85, rhand=1, turn=.2, lookx=.5, looky=-.4, talk=.7, angry=.4)), [])
    dan = Track(dict(x=840, y=1960, s=1.25, seed=2, **P("relaxed", lu=2.75, lf=2.85, lhand=1, turn=-.2, lookx=-.5, looky=-.4, talk=.8, angry=.5)), [])
    k = E(t, c.at("but instead") - .3, .5)
    ss, ds = cstate(sam, t), cstate(dan, t)
    ss["y"] += 300 * (1 - k); ds["y"] += 300 * (1 - k)
    ss["talk"] *= (math.sin(t * 2.1) > 0); ds["talk"] *= (math.sin(t * 2.1) <= 0)
    c.chars([("sam", ss), ("dan", ds)])
    for (bx, by, w, t0, fl) in ((420, 1240, 200, tl - .2, False), (660, 1160, 220, tl + .3, True)):
        kk = E(t, t0, .3); bubble(d, bx, by + 10 * (1 - kk), w, A * kk, fl)

# ===================== 7. definition: criticism redirected =====================
def s_def(c):
    t, d, A = c.t, c.d, c.A
    tw, ta, ti = c.times("what about ism")
    f = F("serifb", 116)
    parts = [("What", tw), ("about", ta), ("ism", ti)]
    total = sum(f.getlength(p) for p, _ in parts); x = CX - total / 2
    for p, tp in parts:
        k = EB(t, tp - .05, .35)
        text(d, (x, 400 - 30 * (1 - k)), p, f, INK, A * min(1, k * 2)); x += f.getlength(p)
    D = "Redirecting criticism rather than addressing it."
    T = c.times("redirecting criticism rather than addressing it")
    fl = F("serifi", 64)
    lay = layout(D, fl, CX, 530, 880, 76, "center")
    highlight(d, rects(lay, 0, 0), ease(ramp(t, T[0], T[0] + .5)), 64, a=A)
    words(d, lay, fl, t, A, wtimes=T)
    # target = the issue; incoming criticism; a deflector sends it elsewhere
    TX, TY = 700, 1120
    ka = A * E(t, c.s0 + .2)
    for r_, col in ((110, RED), (78, CARD), (46, RED), (16, CARD)):
        d.ellipse((TX - r_, TY - r_, TX + r_, TY + r_), fill=ink(col, ka * .9))
    label(d, (TX, TY + 160), "the issue", ka, INK, 24, "ms")
    tdx = T[0] + .2
    p1 = ease(ramp(t, T[0] - .6, tdx))
    hit = (TX - 190, TY)
    line_p(d, (90, TY), hit, p1, INK, A, 7)
    label(d, (110, TY - 30), "criticism", A * E(t, T[0] - .6), INK, 22)
    kd = EB(t, tdx - .15, .3)
    if kd > 0:
        d.rounded_rectangle((hit[0] + 6, TY - 90 * kd, hit[0] + 30, TY + 90 * kd), 10, fill=ink(GREY, A))
    p2 = ease(ramp(t, tdx, T[1] + .5))
    if p2 > 0:
        pts = [(hit[0] - 4 - 120 * math.sin(u * 1.2), TY - 480 * u) for u in [k / 24 * p2 for k in range(25)]]
        d.line(pts, fill=ink(RED, A), width=7)
        x_, y_ = pts[-1]; xp, yp = pts[-2]; ang = math.atan2(y_ - yp, x_ - xp)
        for s_ in (-1, 1):
            aa = ang + math.pi + s_ * .45; d.line([(x_, y_), (x_ + 22 * math.cos(aa), y_ + 22 * math.sin(aa))], fill=ink(RED, A), width=7)
    label(d, (hit[0] - 120, TY - 520), "somewhere else", A * E(t, T[1] + .3), RED, 22, "ms")

def cam_def(c):
    sx, sy = shake(c.t, c.times("redirecting criticism rather than addressing it")[0] + .2, 7, .25)
    return 1.0 + .03 * ease(c.p), sx, sy

# ===================== 8. a defensive reaction; the mirror =====================
def s_defensive(c):
    t, d, A = c.t, c.d, c.A
    T1 = c.times("sometimes it's simply a defensive reaction")
    T2 = c.times("pointing out someone else's mistakes feels easier than acknowledging our own")
    f1 = F("serif", 64)
    l1 = layout("Sometimes it’s simply a defensive reaction.", f1, CX, 300, 880, 76, "center")
    d1 = 1 - .5 * E(t, T2[0] - .2)
    highlight(d, rects(l1, 4, 4), ease(ramp(t, T1[4], T1[4] + .5)), 64, a=A * d1)
    words(d, l1, f1, t, A * d1, wtimes=T1)
    f2 = F("serifi", 56)
    l2 = layout("Pointing out someone else’s mistakes feels easier than acknowledging our own.", f2, CX, 500, 880, 68, "center")
    words(d, l2, f2, t, A, wtimes=T2)
    underline(d, rects(l2, 9, 10), ease(ramp(t, T2[9], T2[10] + .4)), RED, A, 14)
    MX, MY, R = 790, 1000, 150
    ma = A * E(t, T2[0] - .3, .5)
    PR.patch(c.img, (MX - R - 40, MY - R - 40, MX + R + 40, MY + R + 40), lambda cx: PR.mirror(cx, MX, MY, R), ma)
    refl = cstate(Track(dict(x=MX, y=MY + 210, s=.62, seed=2, **P("relaxed", turn=.3, lookx=.6, brow=.9, sad=.3)), [
        (T2[8], dict(sad=.7, looky=.3), .4)]), t)
    c.chars_mid([("dan", refl)], ma / max(A, .01) if A > .01 else 0, clip=(MX, MY, R), box=(MX - R - 4, MY - R - 4, MX + R + 4, MY + R + 4))
    PR.patch(c.img, (MX - R, MY - R, MX + R, MY + R), lambda cx: PR.mirror_glint(cx, MX, MY, R), ma)
    label(d, (MX, MY + R + 64), "our own", A * E(t, T2[8]), RED, 24, "ms")
    label(d, (170, 820), "someone else's", A * E(t, T2[2]), INK, 24, "ms")
    arrow(d, (300, 860), (90, 860), ease(ramp(t, T2[0], T2[1] + .3)), INK, A, 4)
    dan = Track(dict(x=330, y=1950, s=1.3, seed=2, **P("relaxed", turn=.2, lookx=.3, brow=.8, angry=.4)), [
        (T1[4] - .2, P("defend", turn=.1, brow=1.1, angry=.7, mopen=.3), .4),
        (T2[0] - .1, P("point_l", turn=-.45, lookx=-1, angry=.6, talk=.7), .45),
        (T2[8], dict(talk=0, angry=.2, sad=.3, lookx=-1), .3)])
    c.chars([("dan", cstate(dan, t))])

# ===================== 9. double standards vs dodging =====================
def s_nuance(c):
    t, d, A = c.t, c.d, c.A
    T1 = c.times("highlighting genuine double standards can be reasonable")
    T2 = c.times("it becomes whataboutism when it's used to avoid the original issue")
    f = F("serif", 60)
    l1 = layout("Highlighting genuine double standards can be reasonable.", f, CX, 300, 880, 72, "center")
    d1 = 1 - .45 * E(t, T2[0] - .2)
    highlight(d, rects(l1, 6, 6), ease(ramp(t, T1[-1], T1[-1] + .5)), 60, col=(186, 214, 190), a=A * d1)
    words(d, l1, f, t, A * d1, wtimes=[T1[0]] + list(T1[1:]))
    # two unequal yardsticks
    kb = E(t, T1[2] - .2, .5)
    for i, (lab, L) in enumerate((("the rule for them", 680), ("the rule for us", 360))):
        y = 540 + i * 90
        label(d, (110, y - 14), lab, A * kb, GREY, 20)
        d.rounded_rectangle((110, y, 110 + L * eout(kb), y + 26), 8, fill=ink(INK if i == 0 else GREY, A * kb))
    label(d, (940, 620), "fair point", A * E(t, T1[-1]), GREEN, 24, "rs")
    f2 = F("serif", 60)
    l2 = layout("It becomes whataboutism when it’s used to avoid the original issue.", f2, CX, 820, 880, 72, "center")
    underline(d, rects(l2, 7, 7), ease(ramp(t, T2[7], T2[7] + .4)), RED, A, 14)
    words(d, l2, f2, t, A, wtimes=T2)
    # the original issue gets covered up
    k1 = EB(t, T2[0] - .2, .5)
    card(d, (180, 1080 + 30 * (1 - k1), 900, 1300 + 30 * (1 - k1)), A * min(1, k1 * 2))
    label(d, (CX, 1150), "the original issue", A * min(1, k1 * 2), GREY, 22, "ms", bg=CARD)
    text(d, (CX, 1240), "the dishes", F("serifb", 64), INK, A * min(1, k1 * 2), "ms", bg=CARD)
    tav = T2[7]
    kc = eback(ramp(t, tav - .1, tav + .4), 1.2)
    if kc > 0:
        yy = 1500 - 390 * kc
        card(d, (150, yy, 930, yy + 220), A, fill=(250, 236, 230), edge=(220, 170, 160))
        text(d, (CX, yy + 135), "“What about…?”", F("sansbb", 64), RED, A, "ms", bg=(250, 236, 230))

# ===================== 10. both deserve a conversation =====================
def s_both(c):
    t, d, A = c.t, c.d, c.A
    T1 = c.times("both complaints deserve a conversation")
    T2 = c.times("but pointing out somebody else's mistake doesn't make yours disappear")
    tdis = T2[-1]
    flick = 1 - .7 * math.sin(math.pi * ramp(t, T2[-2], tdis + .15))
    kitchen(c, top=640, dish_a=flick)
    PR.spotlight(c.img, (SINK[0], 600), (SINK[0], SINK[1] - 40), 140, A * .7 * E(t, T1[0]))
    PR.spotlight(c.img, (wash_centre()[0], 600), wash_centre(), 140, A * .7 * E(t, T1[1]))
    f = F("serif", 62)
    l1 = layout("Both complaints deserve a conversation.", f, CX, 290, 880, 74, "center")
    d1 = 1 - .45 * E(t, T2[0])
    highlight(d, rects(l1, 0, 0), ease(ramp(t, T1[0], T1[0] + .4)), 62, a=A * d1)
    words(d, l1, f, t, A * d1, wtimes=T1)
    f2 = F("serifi", 58)
    l2 = layout("Pointing out somebody else’s mistake doesn’t make yours disappear.", f2, CX, 470, 880, 70, "center")
    highlight(d, rects(l2, 8, 8), ease(ramp(t, tdis, tdis + .4)), 58, a=A)
    words(d, l2, f2, t, A, wtimes=T2[1:])
    sam = Track(dict(x=230, y=1960, s=1.25, seed=1, **P("relaxed", turn=.4, lookx=1, smile=.2, brow=.5)), [
        (T1[3], P("offer_r", turn=.4, lookx=1, smile=.4), .5)])
    dan = Track(dict(x=850, y=1960, s=1.25, seed=2, **P("relaxed", turn=-.4, lookx=-1, brow=.6)), [
        (T2[1], P("relaxed", lu=2.75, lf=2.85, lhand=1, turn=-.1, lookx=-.3, looky=-.5, angry=.3), .45),
        (T2[-3], P("scratch", turn=-.4, lookx=-1, brow=1.0, sad=.4, smile=.1), .5),
        (tdis + .4, dict(smile=.45, sad=0, nodding=.6), .4)])
    c.chars([("sam", cstate(sam, t)), ("dan", cstate(dan, t))])

def cam_both(c): return push_cam(c, .03)

# ===================== 11. end card =====================
def s_card(c):
    t, d, A = c.t, c.d, c.A
    T = c.times("there's a name for that")
    f = F("serifb", 120)
    lay = layout("There’s a Name \\n for That", f, CX, 900, 1000, 130, "center")
    highlight(d, rects(lay, 2, 2), ease(ramp(t, T[2], T[2] + .35)), 120, a=A, pad=10)
    words(d, lay, f, t, A, wtimes=T)
    label(d, (CX, 1150), "03 · whataboutism", A * E(t, T[-1] + .2), GREY, 24, "ms")
    p = ease(ramp(t, T[-1] + .3, T[-1] + 1.1))
    if p > 0:
        pts = [(440 + 200 * u, 1330 - 110 * math.sin(math.pi * u * .9)) for u in [k / 20 * p for k in range(21)]]
        d.line(pts, fill=ink(RED, A), width=6)
        x_, y_ = pts[-1]; xp, yp = pts[-2]; ang = math.atan2(y_ - yp, x_ - xp)
        for s_ in (-1, 1):
            aa = ang + math.pi + s_ * .45; d.line([(x_, y_), (x_ + 18 * math.cos(aa), y_ + 18 * math.sin(aa))], fill=ink(RED, A), width=6)

# ===================== sound =====================
def cues(ep):
    n = ep.narr; at = n.at
    from tnft import audio as au
    T = n.times("have you ever raised a complaint only to find yourself being criticized instead")
    c = [(0.0, "whoosh", -6), (0.05, "bolt", -8), (0.25, "bolt", -10), (T[10] - .3, au.whoosh(.35), -8), (T[10], "tick", -4)]
    c += [(at("in 1974") - .2, "paper"), (at("whatabouts") - .2, "pop", -6)]
    c += [(at("criticized", 14) - .4, "whoosh", -8), (at("criticized", 14), "thud", -8), (at("pointed") - .1, au.whoosh(.7), -6)]
    tw, ta, ti = n.times("what about ism", 18)
    c += [(tw, "tick", -4), (ta, "tick", -4), (ti, "tick", -4), (at("soviet") - .2, "glitch", -6), (at("propaganda") + .2, "stamp", -4)]
    c += [(at("but we do it") - .2, "whoosh", -8), (n.at("imagine two") - .6, au.whoosh(.6), -6)]
    c += [(at("could you") - .2, "pop", -4), (at("dishes", 30) + .1, "bolt", -10), (at("dishes", 30) + .25, "bolt", -12),
          (at("what about when") - .25, "pop", -4), (at("what about when") - .05, au.whoosh(.4), -8), (at("two days") + .2, "bend", -6)]
    c += [(at("both complaints") - .1, "paper", -4), (at("valid") - .1, "pop", -8), (at("valid") + .05, "pop", -8),
          (at("now discussing") - .1, au.whoosh(.5), -8), (at("laundry") + .2, "tick", -4)]
    T7 = n.times("redirecting criticism rather than addressing it", 44)
    c += [(at("that's what about") - .2, "whoosh", -8), (T7[0] + .2, "clang", -10)]
    T8 = n.times("pointing out someone else's mistakes feels easier than acknowledging our own", 50)
    c += [(at("sometimes it's simply") - .2, "whoosh", -10), (T8[0] - .3, "paper", -6), (T8[8], "chime", -14)]
    T9 = n.times("it becomes whataboutism when it's used to avoid the original issue", 56)
    c += [(at("and whilst") - .2, "whoosh", -10), (T9[0] - .2, "paper", -6), (T9[7] - .05, au.whoosh(.35), -6), (T9[7] + .2, "thud", -8)]
    T10 = n.times("but pointing out somebody else's mistake doesn't make yours disappear", 64)
    c += [(at("both complaints deserve") - .2, "whoosh", -10), (T10[-2], au.whoosh(.4, False), -10), (T10[-1] + .15, "pop", -6)]
    c += [(at("name", 71) + .05, "chime", -4)]
    return c

def build(fmt="vertical"):
    narr = Narration(os.path.join(HERE, "words.json"), os.path.join(HERE, "narration.mp3"))
    sc = [
        Scene("cold open", 0, s_open, push_cam, tin="cut", tout="lift"),
        Scene("1974 letter", "in 1974", s_letter, cam_letter, tin="rise", tout="fade", lead=.3),
        Scene("the conflict", "whenever one side", s_conflict, push_cam, tin="fade", tout="lift", lead=.3),
        Scene("cold war", "the term what", s_cold, cam_cold, tin="rise", tout="fade", lead=.3),
        Scene("everyday", "but we do it", s_everyday, cam_everyday, tin="fade", tout="cut", lead=.3),
        Scene("the flat", "imagine two people", s_flat, cam_flat, tin="zoom", tout="fade", lead=.3),
        Scene("derailed", "both complaints might", s_derail, push_cam, tin="rise", tout="lift", lead=.3),
        Scene("definition", "that's what about", s_def, cam_def, tin="fade", tout="fade", lead=.3),
        Scene("defensive", "sometimes it's simply", s_defensive, push_cam, tin="rise", tout="fade", lead=.3),
        Scene("double standards", "and whilst", s_nuance, push_cam, tin="fade", tout="lift", lead=.3),
        Scene("both deserve", "both complaints deserve", s_both, cam_both, tin="rise", tout="fade", lead=.3),
        Scene("end card", "and there's a name", s_card, tin="fade", tout="fade", lead=.2),
    ]
    return Episode("Whataboutism", 3, narr, sc, fmt=fmt, tail=2.8, cues=cues, music=dict(music_db=-25, duck_db=-8, sfx_db=-13))
