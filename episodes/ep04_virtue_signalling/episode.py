"""There's a Name for That — Episode 04: Virtue Signalling (Doing good or looking good?).
Recurring metaphor: the theatrical spotlight = seeking approval. It switches on for the cameras and off when they leave;
the genuine help happens with the lamp off. Every timing is a word in the narration (c.at / c.times)."""
import os, math, random
from tnft.brand import *
from tnft.draw import *
from tnft import props as PR
from tnft.rig import Track, P, cstate, hand_pos
from tnft.engine import Scene, Episode
from tnft.timing import Narration

HERE = os.path.dirname(os.path.abspath(__file__))
CX = 540
Q = "Would you still do a good deed if nobody was watching?"
LITTER = [(160, 1180, "b", .4), (330, 1320, "c", -.3), (470, 1100, "b", 1.2), (700, 1290, "b", -1.1), (880, 1180, "c", .7),
          (240, 1460, "c", .2), (610, 1440, "b", .9), (950, 1400, "b", -.5), (400, 980, "c", -.8), (820, 960, "b", 1.4)]

def shake(t, t0, amp=10, d=.35):
    k = ramp(t, t0, t0 + d)
    if k <= 0 or k >= 1: return 0, 0
    return amp * (1 - k) * math.sin(t * 90), amp * (1 - k) * math.cos(t * 77)

def push_cam(c, amt=.035): return 1.0 + amt * ease(c.p), 0, 0

def caption(d, t, A, s, t0, t1=None, y=380, size=64):
    a = A * E(t, t0 - .1, .35) * (1 - (E(t, t1 - .3, .3) if t1 else 0))
    text(d, (CX, y), s, F("serifi", size), INK, a, "ms")

def lamp(c, x, y, on, s=1.0, ang=0.0):
    PR.patch(c.img, (x - 120 * s, y - 70 * s, x + 120 * s, y + 120 * s), lambda cx: PR.stage_lamp(cx, x, y, on, ang, s), c.A)

def curtains(c, a):
    def f(cx):
        for side in (-1, 1):
            x0 = 0 if side < 0 else 1080
            for k in range(5):
                xx = x0 - side * (30 + k * 34)
                cx.move_to(xx, 540); cx.curve_to(xx - side * 16, 900, xx + side * 10, 1300, xx - side * 6, 1920)
                PR.stroke(cx, mix(OX, (60, 26, 22), .3 if k % 2 else 0), 40)
        cx.rectangle(0, 520, 1080, 70); PR.fill(cx, OX)
        for k in range(12):
            cx.arc(45 + k * 90, 590, 45, 0, math.pi); PR.fill(cx, OX)
    PR.patch(c.img, (0, 520, 1080, 1920), f, a)

# ===================== 0. cold open: applause in the spotlight… then the lamp goes off =====================
def s_open(c):
    t, d, A = c.t, c.d, c.A
    T = c.times("would you still do a good deed if nobody was watching")
    toff = T[8] + .15
    on = 1 - ramp(t, toff, toff + .08)
    curtains(c, A)
    PR.patch(c.img, (0, 1500, 1080, 1920), lambda cx: [cx.rectangle(0, 1560, 1080, 400), PR.fill(cx, (176, 140, 100))], A)
    if on > 0: PR.spotlight(c.img, (CX, 660), (CX, 1420), 230, A * .95 * on)
    lamp(c, CX, 640, on)
    f = F("serif", 68)
    lay = layout(Q, f, CX, 300, 880, 84, "center")
    highlight(d, rects(lay, 8, 10), ease(ramp(t, T[8], T[10] + .4)), 68, a=A)
    words(d, lay, f, t, A, wtimes=T)
    sam = Track(dict(x=CX, y=1960, s=1.3, seed=1, **P("relaxed", ru=1.0, rf=2.6, rhand=0, lu=-.5, lf=-2.0, smile=.6, looky=-.2, gloves=1)), [
        (toff + .1, dict(smile=0, brow=1.1, lookx=-.8, looky=0, turn=-.3), .35),
        (toff + .7, dict(lookx=.8, turn=.3), .5)])
    st = cstate(sam, t)
    hx, hy = hand_pos(st, "r")
    c.chars([("sam", st)])
    lx, ly = hand_pos(st, "l")
    PR.patch(c.img, (lx - 140, ly - 30, lx + 140, ly + 300), lambda cx: PR.bin_bag(cx, lx - 10, ly + 200, 1.3), A)
    PR.patch(c.img, (hx - 80, hy - 200, hx + 80, hy + 20), lambda cx: PR.bottle(cx, hx + 4, hy - 30, 1.5, -.15), A)
    # audience heads applauding in the stalls, gone when the lamp is off
    aa = A * (1 - ease(ramp(t, toff, toff + .3)))
    def aud(cx):
        for i, x in enumerate((70, 200, 880, 1010)):
            bob = 6 * math.sin(t * 14 + i * 1.7)
            PR.pawn(cx, x, 1990 + bob, 1.6, (52, 50, 48))
    PR.patch(c.img, (0, 1650, 1080, 1920), aud, aa)

# ===================== 1. 2015: the magazine article =====================
def s_origin(c):
    t, d, A = c.t, c.d, c.A
    text(d, (CX, 360), "2015", F("serifb", 150), INK, A * E(t, c.at("2015") - .1), "ms")
    k = EB(t, c.at("british") - .3, .55); oy = 70 * (1 - k)
    PR.patch(c.img, (300, 400, 800, 1100), lambda cx: PR.magazine(cx, 330, 440 + oy, 420, 580), A * min(1, k * 2))
    text(d, (CX, 1130), "James Bartholomew", F("serif", 60), INK, A * E(t, c.at("james") - .1), "ms")
    label(d, (CX, 1180), "british journalist", A * E(t, c.at("journalist") - .2), GREY, 22, "ms")
    tv = c.times("virtue signaling")
    f = F("serifbi", 100)
    lay = layout("virtue signalling", f, CX, 1340, 1000, 100, "center")
    highlight(d, rects(lay, 0, 1), ease(ramp(t, tv[1], tv[1] + .5)), 100, a=A)
    words(d, lay, f, t, A, wtimes=list(tv))
    label(d, (CX, 1250), "popularised the expression", A * E(t, c.at("popularized") - .1), GREY, 22, "ms")
    label(d, (CX, 1420), "in an article for the spectator", A * E(t, c.at("article") - .1), GREY, 22, "ms")

def cam_origin(c): return push_cam(c, .04)

# ===================== 2. as old as humanity: the ancient stage =====================
def s_old(c):
    t, d, A = c.t, c.d, c.A
    S = "Although the expression had appeared before, the behaviour itself is as old as humanity."
    T = c.times("although the expression had appeared before the behavior itself is as old as humanity")
    f = F("serif", 62)
    lay = layout(S, f, CX, 320, 880, 76, "center")
    highlight(d, rects(lay, 10, 13), ease(ramp(t, T[10], T[13] + .4)), 62, a=A)
    words(d, lay, f, t, A, wtimes=T)
    ka = E(t, T[6] - .3, .6)
    PR.patch(c.img, (60, 700, 1020, 1460), lambda cx: PR.amphitheatre(cx, CX, 1360, 440), A * ka)
    son = E(t, T[9], .3)
    if son > 0: PR.spotlight(c.img, (CX, 660), (CX, 1340), 110, A * .9 * son)
    PR.patch(c.img, (CX - 80, 1150, CX + 80, 1380), lambda cx: PR.pawn(cx, CX, 1355, .95, (60, 56, 52)), A * ka)
    label(d, (CX, 1440), "the stage has always had an audience", A * E(t, T[11]), GREY, 22, "ms")

# ===================== 3. the beach clean-up =====================
def litter(c, gone=None, a=1.0, skip=()):
    gone = gone or [0] * len(LITTER)
    def f(cx):
        for i, (x, y, k, r) in enumerate(LITTER):
            if i in skip or gone[i] >= 1: continue
            al = 1 - gone[i]
            cx.push_group()
            (PR.bottle if k == "b" else PR.can)(cx, x, y, .9, r + (1.57 if k == "b" else 0))
            cx.pop_group_to_source(); cx.paint_with_alpha(al)
    PR.patch(c.img, (0, 880, 1080, 1520), f, a)

def s_beach(c):
    t, d, A = c.t, c.d, c.A
    tp, tcam, tgl, tpick = c.at("politician"), c.at("the cameras"), c.at("gloves"), c.at("pick up")
    tsm, tten, tleave, tso, tev = c.at("smile"), c.at("ten minutes"), c.at("leave"), c.at("and so do"), c.at("everyone else")
    PR.patch(c.img, (0, 540, 1080, 1920), lambda cx: PR.beach(cx, 1080, 560, 780, 1920, t), A)
    # sign
    ks = EB(t, c.at("beach") - .2, .5)
    if ks > 0:
        a = A * min(1, ks * 2)
        d.rectangle((815, 860, 829, 1060), fill=ink((150, 118, 80), a))
        card(d, (640, 790, 1000, 880), a, r=8)
        text(d, (820, 850), "BEACH CLEAN-UP", F("sansbb", 36), GREEN, a, "ms", bg=CARD)
    # litter, cleared by the volunteers at the end
    tc0, tc1 = c.at("stays") - .2, c.at("beach", tev) + .6
    gone = [ease(ramp(t, tc0 + i * (tc1 - tc0) / len(LITTER), tc0 + (i + 1) * (tc1 - tc0) / len(LITTER))) for i in range(len(LITTER))]
    litter(c, gone, A, skip=(6,) if t > tpick - .05 else ())
    # the theatrical spotlight follows the cameras
    son = ease(ramp(t, tcam, tcam + .2)) * (1 - ramp(t, tleave, tleave + .08))
    px = 1300 - 700 * eout(ramp(t, tp - .2, c.at("arriving") + .6)) + 900 * ease(ramp(t, tso, tso + .9))
    if son > 0: PR.spotlight(c.img, (600, 600), (min(px, 900), 1400), 220, A * .9 * son)
    lamp(c, 600, 600, son)
    # cameras roll in from the left, flash, then leave
    kin = eout(ramp(t, tcam - .3, tcam + .3)); kout = ease(ramp(t, c.at("cameras", tten) - .1, tleave + .2))
    off = -500 * (1 - kin) - 600 * kout
    for i, (x, y, s_) in enumerate(((150, 1440, 1.0), (330, 1300, .85))):
        PR.patch(c.img, (0, y - 320 * s_, 600, y + 10), lambda cx, x=x, y=y, s_=s_: PR.camera(cx, x + off, y, s_, 1, True, t), A * (kin > 0))
    fl = [tsm + .1, tsm + .45, c.at("photographers") + .2]
    def fls(cx):
        for j, tf in enumerate(fl):
            x, y, s_ = ((150, 1440, 1.0), (330, 1300, .85))[j % 2]
            PR.flash(cx, x + off + 110 * s_, y - 207 * s_, ramp(t, tf, tf + .35), s_)
    PR.patch(c.img, (0, 900, 700, 1500), fls, A)
    # politician
    pol = Track(dict(x=600, y=1960, s=1.3, seed=4, **P("relaxed", turn=-.2, lookx=-.4, smile=.4)), [
        (tgl - .5, P("phone2", phone=0, looky=.4, nod=4, smile=.3), .4),
        (tgl, dict(gloves=1), .1),
        (tpick - .1, P("relaxed", ru=2.3, rf=2.95, rhand=0, gloves=1, turn=-.35, lookx=-1, smile=.6), .45),
        (tsm, dict(smile=1.0, mopen=.25, brow=.6), .3),
        (tleave - .3, dict(smile=0, mopen=0, lookx=-1, brow=.9), .3),
        (tso - .1, P("relaxed", turn=.45, lookx=1, gloves=1, smile=.1), .4)])
    ps = cstate(pol, t); ps["x"] = px + 3 * math.sin(t * 9) * (ramp(t, tp, tp + 1) < 1); ps["y"] += 8 * abs(math.sin(t * 7)) * ((t < c.at("arriving") + .6) or (t > tso))
    if t > tpick - .05 and t < tso + .2:
        hx, hy = hand_pos(ps, "r")
        PR.patch(c.img, (hx - 80, hy - 200, hx + 80, hy + 20), lambda cx: PR.bottle(cx, hx + 4, hy - 30, 1.5, -.2), A)
    items = [("pol", ps)]
    # everyone else stays — no lamp, no cameras
    for i, (w, x0) in enumerate((("sam", 260), ("dan", 820))):
        k = E(t, tev - .2 + i * .2, .6)
        if k <= .01: continue
        pose = dict(lu=-.5, lf=-2.0, ru=.45, rf=.25) if i == 0 else dict(ru=.5, rf=2.0, lu=-.45, lf=-.25)
        vt = Track(dict(x=x0, y=1960, s=1.15, seed=1 + i, gloves=1, **P("relaxed", turn=.2 * (1 if i == 0 else -1), looky=.8, smile=.3, **pose)), [])
        vs = cstate(vt, t); vs["y"] += 360 * (1 - k)
        vs["ru" if i == 0 else "lu"] += .3 * math.sin(t * 3.2 + i) * (1 if i == 0 else -1)   # reaching down to pick things up
        lx, ly = hand_pos(vs, "l" if i == 0 else "r")
        PR.patch(c.img, (lx - 140, ly - 30, lx + 140, ly + 300), lambda cx, lx=lx, ly=ly: PR.bin_bag(cx, lx, ly + 190, 1.15, .4 + .6 * ramp(t, tc0, tc1)), A * k)
        items.append((w, vs))
    c.chars(items)
    # one-line captions for silent viewers
    caption(d, t, A, "A beach clean-up.", c.at("imagine"), tcam)
    caption(d, t, A, "The cameras are rolling.", tcam, tten)
    caption(d, t, A, "Ten minutes later…", tten, tev)
    caption(d, t, A, "Everyone else stays.", tev)
    label(d, (CX, 450), "no cameras · no spotlight", A * E(t, c.at("clear") - .2), GREEN, 22, "ms")

def cam_beach(c):
    t = c.t; k = ease(ramp(t, c.at("smile") - .3, c.at("smile") + .5)) * (1 - ease(ramp(t, c.at("ten minutes") - .3, c.at("ten minutes") + .3)))
    return 1.0 + .02 * ease(c.p) + .05 * k, 0, -40 * k

# ===================== 4. looking good vs doing good =====================
def s_scales(c):
    t, d, A = c.t, c.d, c.A
    S = "Being seen to care mattered more than actually helping."
    T = c.times("being seen to care mattered more than actually helping")
    f = F("serif", 62)
    lay = layout(S, f, CX, 320, 840, 76, "center")
    highlight(d, rects(lay, 0, 1), ease(ramp(t, T[1], T[1] + .4)), 62, a=A)
    underline(d, rects(lay, 7, 8), ease(ramp(t, T[7], T[8] + .4)), GREEN, A, 14, dash=False)
    words(d, lay, f, t, A, wtimes=T)
    base = 1360
    hL = 560 * eback(ramp(t, T[1] - .1, T[4] + .3), 1.2); hR = 150 * eback(ramp(t, T[7], T[8] + .5), 1.2)
    for x, h, col, lab, t0 in ((300, hL, YEL, "looking good", T[0]), (780, hR, GREEN, "doing good", T[7])):
        a = A * E(t, t0 - .2)
        if h > 1: d.rounded_rectangle((x - 110, base - h, x + 110, base), 14, fill=ink(col, a * .9))
        d.line([(x - 150, base), (x + 150, base)], fill=ink(INK, a), width=4)
        label(d, (x, base + 50), lab, a, INK, 26, "ms")
    lamp(c, 300, 600, E(t, T[1]), .9)
    if E(t, T[1]) > 0: PR.spotlight(c.img, (300, 620), (300, base - hL - 10), 120, A * .8 * E(t, T[1]))
    PR.patch(c.img, (680, base - hR - 170, 880, base - hR + 10), lambda cx: PR.bin_bag(cx, 780, base - hR - 10, .8), A * E(t, T[7]))

# ===================== 5. definition =====================
def s_def(c):
    t, d, A = c.t, c.d, c.A
    tv = c.times("that's virtue signaling")
    on = E(t, tv[1] - .2, .15)
    lamp(c, CX, 250, on)
    if on > 0: PR.spotlight(c.img, (CX, 270), (CX, 470), 300, A * .9 * on)
    f = F("serifb", 112)
    lay = layout("Virtue signalling", f, CX, 520, 1000, 100, "center")
    words(d, lay, f, t, A, wtimes=list(tv[1:]))
    D = "Expressing moral values primarily to demonstrate your own goodness or gain social approval."
    T = c.times("expressing moral values primarily to demonstrate your own goodness or gain social approval")
    fd = F("serif", 60)
    l2 = layout(D, fd, CX, 690, 880, 74, "center")
    highlight(d, rects(l2, 6, 8), ease(ramp(t, T[6], T[8] + .4)), 60, a=A)
    highlight(d, rects(l2, 11, 12), ease(ramp(t, T[11], T[12] + .4)), 60, a=A)
    words(d, l2, fd, t, A, wtimes=T)
    # approval: hearts and a clap meter rising around a figure on a little stage
    ka = E(t, T[0] - .2, .5)
    PR.patch(c.img, (CX - 90, 1080, CX + 90, 1370), lambda cx: PR.pawn(cx, CX, 1340, 1.2, (60, 56, 52)), A * ka)
    d.rectangle((CX - 220, 1340, CX + 220, 1372), fill=ink((206, 192, 166), A * ka))
    for j in range(10):
        t0 = T[11] - .2 + j * .18; p = ramp(t, t0, t0 + 1.6)
        if 0 < p < 1:
            hx = CX + (-1) ** j * (70 + 30 * (j % 3)) + 20 * math.sin(p * 5 + j); hy = 1240 - 300 * eout(p)
            heart(d, hx, hy, 14, RED, A * (1 - p) * min(1, p * 5))
    label(d, (CX, 1430), "social approval", A * E(t, T[12]), RED, 24, "ms")

# ===================== 6. it happens everywhere =====================
def s_where(c):
    t, d, A = c.t, c.d, c.A
    T = c.times("it's not limited to politics or social media")
    f = F("serif", 62)
    lay = layout("It’s not limited to politics or social media.", f, CX, 320, 880, 76, "center")
    words(d, lay, f, t, A, wtimes=T)
    rows = [("podium", "politics", c.at("politics")), ("phone", "social media", c.at("social media")),
            ("desk", "workplaces", c.at("workplaces")), ("friends", "among friends", c.at("among friends")),
            ("talk", "everyday conversations", c.at("everyday"))]
    for i, (ic, lab, t0) in enumerate(rows):
        k = EB(t, t0 - .2, .45); a = A * min(1, k * 2); ox = 80 * (1 - k)
        y0 = 500 + i * 178
        strong = i >= 2
        card(d, (90 + ox, y0, 990 + ox, y0 + 150), a, fill=CARD if strong else (240, 236, 228))
        PR.patch(c.img, (100 + ox, y0 + 5, 290 + ox, y0 + 145), lambda cx, ic=ic, ox=ox, y0=y0: PR.icon(cx, ic, 195 + ox, y0 + 80, .85, INK if strong else GREY), a)
        text(d, (310 + ox, y0 + 95), lab, F("serifb" if strong else "serif", 58), INK if strong else GREY, a, bg=CARD if strong else (240, 236, 228))

def cam_where(c): return push_cam(c, .03)

# ===================== 7. the distinction: public and genuine =====================
def s_distinction(c):
    t, d, A = c.t, c.d, c.A
    ti = c.at("important distinction")
    T = c.times("publicly supporting a good cause doesn't automatically make someone a virtue signaler")
    T2 = c.times("people can genuinely care and encourage others to do the same")
    label(d, (CX, 270), "an important distinction", A * E(t, ti - .1), GREY, 24, "ms")
    f = F("serif", 58)
    S = "Publicly supporting a good cause doesn’t automatically make someone a virtue signaller."
    lay = layout(S, f, CX, 370, 880, 70, "center")
    d1 = 1 - .4 * E(t, T2[0] - .2)
    underline(d, rects(lay, 5, 6), ease(ramp(t, T[5], T[6] + .4)), RED, A * d1, 14)
    words(d, lay, f, t, A * d1, wtimes=T)
    fg = F("serifi", 56)
    l2 = layout("People can genuinely care.", fg, CX, 640, 880, 68, "center")
    highlight(d, rects(l2, 2, 3), ease(ramp(t, T2[2], T2[3] + .4)), 56, col=(186, 214, 190), a=A)
    words(d, l2, fg, t, A, wtimes=T2[:4])
    lamp(c, 420, 760, E(t, T[0] - .3))
    PR.spotlight(c.img, (420, 780), (420, 1420), 240, A * .8 * E(t, T[0] - .3))
    sam = Track(dict(x=420, y=1960, s=1.25, seed=1, gloves=1, **P("relaxed", ru=2.6, rf=3.0, rhand=0, turn=.15, smile=.6, talk=.6)), [
        (T2[5], dict(turn=.4, lookx=1, talk=.8), .4)])
    ss = cstate(sam, t)
    hx, hy = hand_pos(ss, "r")
    ka = E(t, T[0] - .2, .4)
    if ka > .01:
        bx = (hx - 170, hy - 205, hx + 170, hy - 25)
        d.rectangle((hx - 6, hy - 30, hx + 6, hy + 10), fill=ink((150, 118, 80), A * ka))
        card(d, bx, A * ka, r=10)
        text(d, (hx, hy - 140), "BEACH CLEAN-UP", F("sansbb", 34), GREEN, A * ka, "ms", bg=CARD)
        text(d, (hx, hy - 85), "Saturday · all welcome", F("sansm", 28), INK, A * ka, "ms", bg=CARD)
    items = [("sam", ss)]
    for i, (w, x) in enumerate((("c1", 130), ("c3", 950))):
        k = E(t, T2[5] + i * .3, .6)
        if k <= .01: continue
        vs = cstate(Track(dict(x=x, y=1960, s=1.0, seed=3 + i, gloves=1, **P("relaxed", turn=.3 * (1 if i == 0 else -1), smile=.5)), []), t)
        vs["x"] += (-250 if i == 0 else 250) * (1 - k)
        items.append((w, vs))
    c.chars(items)
    label(d, (760, 800), "and encourage others", A * E(t, T2[5]), GREEN, 24, "ms")

# ===================== 8. same action, invisible motive =====================
def s_motive(c):
    t, d, A = c.t, c.d, c.A
    T = c.times("the difference lies in the motivation which isn't always visible")
    f = F("serif", 62)
    S = "The difference lies in the motivation, which isn’t always visible."
    lay = layout(S, f, CX, 320, 880, 76, "center")
    highlight(d, rects(lay, 5, 5), ease(ramp(t, T[5], T[5] + .4)), 62, a=A)
    words(d, lay, f, t, A, wtimes=T)
    vis = ease(ramp(t, T[-2], T[-1] + .2))
    for i, (x, w) in enumerate(((290, "c1"), (790, "c3"))):
        lamp(c, x, 560, 1, .8)
        PR.spotlight(c.img, (x, 580), (x, 1420), 170, A * .75)
        ka = EB(t, T[4] - .2 + i * .2, .45)
        if ka > 0:
            bx = (x - 130, 720, x + 130, 930)
            card(d, bx, A * min(1, ka * 2), r=40)
            for j, (ox, oy, r_) in enumerate(((-40, 960, 16), (-60, 1000, 10))):
                d.ellipse((x + ox - r_, oy - r_, x + ox + r_, oy + r_), fill=ink(CARD, A * min(1, ka * 2)), outline=ink(LINE, A), width=2)
            if i == 0: heart(d, x, 830, 46, RED, A * min(1, ka * 2), CARD)
            else: PR.patch(c.img, (x - 110, 740, x + 110, 920), lambda cx, x=x: PR.camera(cx, x - 25, 915, .55, 1, False, t), A * min(1, ka * 2))
            if vis > 0:
                d.rounded_rectangle(bx, 40, fill=mix(CARD, (226, 220, 208), 1) if vis > .99 else ink((226, 220, 208), A * vis, CARD))
                text(d, (x, 865), "?", F("serifb", 120), GREY, A * vis, "ms", bg=(226, 220, 208))
        st = cstate(Track(dict(x=x, y=1960, s=1.05, seed=3 + i, gloves=1, **P("relaxed", ru=1.0, rf=2.6, smile=.5)), []), t)
        hx, hy = hand_pos(st, "r")
        PR.patch(c.img, (hx - 60, hy - 120, hx + 60, hy + 40), lambda cx, hx=hx, hy=hy: PR.bottle(cx, hx, hy + 18, .9, -.2), A)
        c.chars([(w, st)])
    label(d, (CX, 1100), "same action", A * E(t, T[1]), INK, 24, "ms")
    label(d, (CX, 1140), "different reasons?", A * E(t, T[5]), RED, 24, "ms")

# ===================== 9. the mirror =====================
def s_mirror(c):
    t, d, A = c.t, c.d, c.A
    T1 = c.times("perhaps the more interesting question isn't whether other people are virtue signaling")
    T2 = c.times("but whether we sometimes do it ourselves")
    f = F("serif", 58)
    S1 = "Perhaps the more interesting question isn’t whether other people are virtue signalling…"
    l1 = layout(S1, f, CX, 290, 880, 70, "center")
    d1 = 1 - .45 * E(t, T2[0] - .2)
    words(d, l1, f, t, A * d1, wtimes=T1)
    fi = F("serifi", 64)
    l2 = layout("…but whether we sometimes do it ourselves.", fi, CX, 570, 880, 76, "center")
    highlight(d, rects(l2, 6, 6), ease(ramp(t, T2[6], T2[6] + .45)), 64, a=A)
    words(d, l2, fi, t, A, wtimes=T2)
    ko = E(t, T1[8] - .2, .4) * (1 - E(t, T2[1], .4))
    PR.patch(c.img, (60, 1030, 380, 1320), lambda cx: [PR.pawn(cx, x, 1300, .95, (110, 104, 96)) for x in (140, 300)], A * ko)
    label(d, (220, 1350), "other people", A * ko, GREY, 22, "ms")
    MX, MY, R = 800, 1010, 140
    ma = A * E(t, T2[0] - .2, .5)
    PR.patch(c.img, (MX - R - 40, MY - R - 40, MX + R + 40, MY + R + 40), lambda cx: PR.mirror(cx, MX, MY, R), ma)
    refl = cstate(Track(dict(x=MX, y=MY + 200, s=.6, seed=1, **P("chin", turn=-.3, lookx=-.6, brow=.8)), []), t)
    c.chars_mid([("sam", refl)], ma / A if A > .01 else 0, clip=(MX, MY, R), box=(MX - R - 4, MY - R - 4, MX + R + 4, MY + R + 4))
    PR.patch(c.img, (MX - R, MY - R, MX + R, MY + R), lambda cx: PR.mirror_glint(cx, MX, MY, R), ma)
    label(d, (MX, MY + R + 64), "ourselves", A * E(t, T2[6]), INK, 24, "ms")
    sam = Track(dict(x=470, y=1960, s=1.25, seed=1, **P("relaxed", turn=-.2, lookx=-.4)), [
        (T1[8] - .2, P("point_l", turn=-.45, lookx=-1, brow=.6, talk=.4), .45),
        (T2[0], P("relaxed", turn=.45, lookx=1, brow=.9, talk=0), .5),
        (T2[5], P("chin", turn=.45, lookx=1, brow=1.0, sad=.2), .5)])
    c.chars([("sam", cstate(sam, t))])

# ===================== 10. nobody knew =====================
def s_quiet(c):
    t, d, A = c.t, c.d, c.A
    T = c.times("would we still do the right thing if nobody knew we'd done it")
    PR.patch(c.img, (0, 540, 1080, 1920), lambda cx: PR.beach(cx, 1080, 560, 780, 1920, t), A)
    lamp(c, 600, 600, 0)
    f = F("serif", 70)
    lay = layout("Would we still do the right thing if nobody knew we’d done it?", f, CX, 300, 880, 84, "center")
    highlight(d, rects(lay, 8, 9), ease(ramp(t, T[8], T[9] + .4)), 70, a=A)
    words(d, lay, f, t, A, wtimes=T)
    tpk = T[-3]
    side = dict(lu=-.5, lf=-2.0)
    sam = Track(dict(x=600, y=1960, s=1.3, seed=1, gloves=1, **P("relaxed", ru=1.0, rf=2.6, looky=.2, turn=.1, smile=.25, **side)), [
        (tpk, dict(looky=.6, turn=-.15, lookx=-.6, smile=.45), .5)])
    st = cstate(sam, t)
    lx, ly = hand_pos(st, "l"); hx, hy = hand_pos(st, "r")
    pk = ease(ramp(t, tpk, T[-1] + .35))
    PR.patch(c.img, (lx - 140, ly - 30, lx + 140, ly + 300), lambda cx: PR.bin_bag(cx, lx - 10, ly + 200, 1.3, .6 + .4 * pk), A)
    if pk < 1:
        bx_ = hx + 4 + (lx - 10 - hx - 4) * pk; by_ = hy - 30 + (ly + 40 - hy + 30) * pk - 160 * math.sin(math.pi * pk)
        PR.patch(c.img, (bx_ - 80, by_ - 140, bx_ + 80, by_ + 60), lambda cx: PR.bottle(cx, bx_, by_, 1.3, -.2 + 2.6 * pk), A * (1 - ramp(pk, .85, 1)))
    c.chars([("sam", st)])
    label(d, (CX, 560 - 40), "no lamp · no audience", A * E(t, T[0] + .3), GREEN, 22, "ms")

# ===================== 11. end card =====================
def s_card(c):
    t, d, A = c.t, c.d, c.A
    T = c.times("there's a name for that")
    f = F("serifb", 120)
    lay = layout("There’s a Name \\n for That", f, CX, 900, 1000, 130, "center")
    highlight(d, rects(lay, 2, 2), ease(ramp(t, T[2], T[2] + .35)), 120, a=A, pad=10)
    words(d, lay, f, t, A, wtimes=T)
    label(d, (CX, 1150), "04 · virtue signalling", A * E(t, T[-1] + .2), GREY, 24, "ms")
    k = E(t, T[-1] + .4)
    lamp(c, CX, 1330, 1 - ramp(t, T[-1] + 1.2, T[-1] + 1.3), .9)

# ===================== sound =====================
def cues(ep):
    n = ep.narr; at = n.at
    from tnft import audio as au
    T = n.times("would you still do a good deed if nobody was watching")
    c = [(0.0, "applause", -4), (0.05, "whoosh", -10), (T[8] + .15, "switch", 2)]
    c += [(at("in 2015") - .2, "paper"), (at("virtue") - .1, "pop", -8)]
    c += [(at("although") - .2, "whoosh", -10), (n.times("although the expression had appeared before the behavior itself is as old as humanity")[9], "switch", -4)]
    c += [(at("imagine a") - .2, au.whoosh(.6), -8), (at("beach") - .1, "paper", -6), (at("the cameras") , "switch", -2)]
    tsm = at("smile")
    c += [(tsm + .1, "shutter", -2), (tsm + .45, "shutter", -4), (at("photographers") + .2, "shutter", -2), (at("pick up"), "rustle", -10)]
    c += [(at("ten minutes") - .1, "tick", -6), (at("leave") + .05, "switch", 0), (at("and so do"), au.whoosh(.5, False), -10)]
    tc0, tc1 = at("stays") - .2, at("beach", 32) + .6
    for i in range(10): c.append((tc0 + i * (tc1 - tc0) / 10 + .1, "rustle" if i % 2 else "tick", -10))
    c += [(at("in this example") - .2, "whoosh", -10), (at("helping") + .1, "pop", -8)]
    c += [(at("signaling", 38) - .2, "switch", -2), (at("social approval"), "applause", -12)]
    for w in ("politics", "social media", "workplaces", "among friends", "everyday"): c.append((at(w, 46) - .15, "pop", -8))
    c += [(at("important distinction") - .2, "whoosh", -10), (at("publicly") - .3, "switch", -6), (at("encourage") + .2, "paper", -8)]
    c += [(at("the difference") - .2, "whoosh", -10), (at("visible") - .2, au.whoosh(.4, False), -10)]
    c += [(at("perhaps") - .2, "whoosh", -10), (at("but whether") - .1, "chime", -14)]
    T10 = n.times("would we still do the right thing if nobody knew we'd done it", 76)
    c += [(at("would we still") - .2, au.whoosh(.6, False), -10), (T10[-2] + .1, "rustle", -8)]
    c += [(at("name", 80) + .05, "chime", -4), (at("name", 80) + 1.2, "switch", -6)]
    return c

def build(fmt="vertical"):
    narr = Narration(os.path.join(HERE, "words.json"), os.path.join(HERE, "narration.mp3"))
    sc = [
        Scene("cold open", 0, s_open, push_cam, tin="cut", tout="lift"),
        Scene("2015", "in 2015", s_origin, cam_origin, tin="rise", tout="fade", lead=.3),
        Scene("as old as humanity", "although the", s_old, push_cam, tin="fade", tout="fade", lead=.3),
        Scene("beach clean-up", "imagine a politician", s_beach, cam_beach, tin="zoom", tout="lift", lead=.3),
        Scene("looking vs doing", "in this example", s_scales, push_cam, tin="rise", tout="fade", lead=.3),
        Scene("definition", "that's virtue", s_def, push_cam, tin="fade", tout="lift", lead=.3),
        Scene("everywhere", "and it's not", s_where, cam_where, tin="rise", tout="fade", lead=.3),
        Scene("distinction", "but there's an", s_distinction, push_cam, tin="fade", tout="fade", lead=.3),
        Scene("motive", "the difference", s_motive, push_cam, tin="rise", tout="fade", lead=.3),
        Scene("mirror", "perhaps the more", s_mirror, push_cam, tin="fade", tout="fade", lead=.3),
        Scene("nobody knew", "would we still", s_quiet, push_cam, tin="fade", tout="fade", lead=.3),
        Scene("end card", "and there's a name", s_card, tin="fade", tout="fade", lead=.2),
    ]
    return Episode("Virtue Signalling", 4, narr, sc, fmt=fmt, tail=2.8, cues=cues, music=dict(music_db=-25, duck_db=-8, sfx_db=-13))
