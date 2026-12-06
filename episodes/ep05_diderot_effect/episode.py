"""There's a Name for That — Episode 05: The Diderot Effect.
Metaphor: one scarlet thing makes everything around it look grey and shabby; the replacements topple like dominoes.
Every timing is a word in the narration (c.at / c.times)."""
import os, math, random
from tnft.brand import *
from tnft.draw import *
from tnft import props as PR
from tnft.rig import Track, P, cstate, hand_pos
from tnft.engine import Scene, Episode
from tnft.timing import Narration

HERE = os.path.dirname(os.path.abspath(__file__))
CX = 540
SLATE = (110, 130, 150)

def push_cam(c, amt=.035): return 1.0 + amt * ease(c.p), 0, 0

def caption(d, t, A, s, t0, t1=None, y=360, size=62):
    a = A * E(t, t0 - .1, .3) * (1 - (E(t, t1 - .25, .25) if t1 else 0))
    if a > .01:
        lay = layout(s, F("serifi", size), CX, y, 900, int(size * 1.2), "center")
        words(d, lay, F("serifi", size), t, a)

def poof(d, x, y, t, t0, r=110):
    p = ramp(t, t0, t0 + .35)
    if 0 < p < 1:
        for k in range(10):
            ang = k * math.pi / 5; l0 = r * .4 + r * .6 * eout(p)
            d.line([(x + math.cos(ang) * l0, y + math.sin(ang) * l0), (x + math.cos(ang) * (l0 + 26 * (1 - p)), y + math.sin(ang) * (l0 + 26 * (1 - p)))],
                   fill=ink(YEL, 1 - p), width=5)

def living(img, A, s=None, box=(0, 540, 1080, 1920), scale=1.0, ox=0, oy=0, clip=None):
    """Living room. s: dict of item -> (dull 0..1, replaced 0..1)."""
    s = s or {}
    def g(k): return s.get(k, (0, 0))
    def f(cx):
        if clip: PR.rr(cx, *clip, 8); cx.clip()
        cx.translate(ox, oy); cx.scale(scale, scale)
        PR.room(cx, 1080, 560, 1260, 1920)
        k, r = g("curtains"); PR.curtains_win(cx, 620, 620, 340, 360, mix(SLATE, PR.SCARLET, ease(r)) if r < 1 else (150, 40, 46), k * (1 - r))
        k, r = g("tv"); PR.tv(cx, 90, 860, 300 if r < .5 else 330, k * (1 - r), modern=r >= .5)
        k, r = g("rug"); PR.rug(cx, 560, 1500, 640, 180, (150, 40, 46) if r >= .5 else (140, 150, 120), k * (1 - r))
        k, r = g("sofa"); PR.sofa(cx, 300, 1060, 620, 260, PR.SCARLET if r >= .5 else SLATE, k * (1 - r))
        k, r = g("table"); PR.coffee_table(cx, 380, 1400, 320, (40, 40, 44) if r >= .5 else (150, 116, 84), k * (1 - r), modern=r >= .5)
        PR.floor_lamp(cx, 1010, 1260, PR.dull((230, 200, 140), g("lamp")[0]))
    PR.patch(img, box, f, A)

# ===================== 0. cold open: one new thing, and the room goes grey =====================
def s_open(c):
    t, d, A = c.t, c.d, c.A
    Q = "Have you ever bought something new only to suddenly feel dissatisfied with everything you already own?"
    T = c.times("have you ever bought something new only to suddenly feel dissatisfied with everything you already own")
    k = ease(ramp(t, T[10] - .2, T[12] + .6))
    living(c.img, A, {n: (k, 0) for n in ("curtains", "tv", "rug", "sofa", "table", "lamp")})
    f = F("serif", 62)
    lay = layout(Q, f, CX, 300, 840, 76, "center")
    highlight(d, rects(lay, 12, 15), ease(ramp(t, T[12], T[15] + .4)), 62, a=A)
    words(d, lay, f, t, A, wtimes=T)
    sam = Track(dict(x=460, y=1960, s=1.3, seed=1, **P("relaxed", ru=1.0, rf=2.6, looky=-.2, turn=.2, lookx=.6, smile=.7, brow=.4)), [
        (T[8] - .1, dict(smile=.2, lookx=-.8, turn=-.25), .4),
        (T[10], dict(smile=-.2, sad=.6, brow=1.1, lookx=.8, turn=.25), .5),
        (T[13], dict(lookx=-.5, turn=-.1, sad=.8), .5)])
    st = cstate(sam, t)
    hr = hand_pos(st, "r")
    mx, my = hr[0] - 10, hr[1] - 120
    PR.patch(c.img, (mx - 140, my - 120, mx + 140, my + 120), lambda cx: [PR.rr(cx, mx - 110, my - 90, mx + 110, my + 90, 40), PR.fill(cx, PR.SCARLET),
             PR.rr(cx, mx - 110, my - 90, mx + 110, my + 90, 40), PR.stroke(cx, PR.GOLD, 6)], A)
    c.chars([("sam", st)])

# ===================== 1. Diderot's study: the scarlet gown =====================
def s_study(c):
    t, d, A = c.t, c.d, c.A
    tg, tl = c.at("received"), c.at("loved")
    ts, tc = c.at("suddenly"), c.at("comparison")
    rp = {"chair": c.at("replacing"), "desk": c.at("possessions"), "shelf": c.at("elegant"), "hang": c.at("to match")}
    label(d, (CX, 290), "18th century", A * E(t, c.at("century") - .2), GREY, 24, "ms")
    text(d, (CX, 380), "Denis Diderot", F("serifb", 92), INK, A * E(t, c.at("denis") - .1), "ms")
    label(d, (CX, 440), "french philosopher", A * E(t, c.at("philosopher") - .1), GREY, 22, "ms")
    shab = {k: ease(ramp(t, ts + .2 + i * .25, ts + .9 + i * .25)) for i, k in enumerate(("shelf", "chair", "desk", "hang"))}
    rep = {k: ease(ramp(t, v - .1, v + .25)) for k, v in rp.items()}
    def f(cx):
        PR.room(cx, 1080, 540, 1420, 1920, wall=(214, 198, 172), floor=(150, 116, 84))
        PR.bookshelf(cx, 50, 640, 250, 720, shab["shelf"] * (rep["shelf"] < .5), elegant=rep["shelf"] >= .5)
        PR.hanging(cx, 620, 640, 340, 260, shab["hang"] * (rep["hang"] < .5), elegant=rep["hang"] >= .5)
        PR.desk(cx, 620, 1210, 400, shab["desk"] * (rep["desk"] < .5), elegant=rep["desk"] >= .5)
        PR.armchair(cx, 90, 1250, 330, 270, shab["chair"] * (rep["chair"] < .5), elegant=rep["chair"] >= .5)
    PR.patch(c.img, (0, 500, 1080, 1920), f, A)
    kg = EB(t, tg - .1, .55)
    if kg > 0:
        glow = .5 + .5 * math.sin(max(0, t - tl) * 4) * (1 - ramp(t, tl, tl + 1.4)) if t > tl else .4
        PR.patch(c.img, (200, 560, 880, 1560), lambda cx: PR.gown(cx, 520, 760 - 260 * (1 - kg), 1.05, glow), A * min(1, kg * 2))
    label(d, (CX, 1590), "a luxurious scarlet dressing gown", A * E(t, c.at("scarlet") - .1) * (1 - E(t, ts - .3)), PR.SCARLET, 22, "ms")
    tag = A * E(t, c.at("shabby") - .1) * (1 - E(t, rp["chair"] - .4))
    for (x, y) in ((175, 700), (255, 1240), (820, 1180), (790, 620)):
        if tag > .01:
            card(d, (x - 80, y - 36, x + 80, y + 6), tag, fill=(250, 236, 230), edge=(220, 170, 160), r=8, shadow=False)
            text(d, (x, y - 6), "shabby", F("sansb", 28), RED, tag, "ms", bg=(250, 236, 230))
    for k, v in rp.items():
        pos = {"chair": (255, 1380), "desk": (820, 1300), "shelf": (175, 1000), "hang": (790, 770)}[k]
        poof(d, *pos, t, v - .05)
    lab = A * E(t, rp["chair"] - .2) * (1 - E(t, c.s1 - .4))
    label(d, (CX, 1590), "replacing everything to match", lab, PR.GOLD, 24, "ms")
    if A * E(t, tl - .1) * (1 - E(t, ts - .2)) > .01:
        heart(d, 650, 760, 30, RED, A * E(t, tl - .1) * (1 - E(t, ts - .2)))

def cam_study(c): return push_cam(c, .03)

# ===================== 2. the chain reaction =====================
def s_chain(c):
    t, d, A = c.t, c.d, c.A
    S = "What started with a single gift became a chain of unnecessary acquisitions."
    T = c.times("what started with a single gift became a chain of unnecessary acquisitions")
    f = F("serif", 64)
    lay = layout(S, f, CX, 340, 880, 78, "center")
    highlight(d, rects(lay, 4, 5), ease(ramp(t, T[4], T[5] + .4)), 64, a=A)
    underline(d, rects(lay, 8, 11), ease(ramp(t, T[11], T[11] + .6)), RED, A, 14)
    words(d, lay, f, t, A, wtimes=T)
    names = ["gown", "chair", "desk", "shelves", "walls", "…"]
    n = len(names); t0, t1 = T[5] - .05, T[11] + .2
    X0, gap, Y, H = 60, 115, 1300, 270
    def fl(cx):
        for i in range(n):
            ti = t0 + (t1 - t0) * i / n
            rot = 1.0 * eout(ramp(t, ti, ti + .28)) if i < n - 1 else 1.25 * eout(ramp(t, ti, ti + .4))
            PR.domino(cx, X0 + i * gap, Y, H, rot, PR.SCARLET if i == 0 else (244, 240, 232), 1 + i % 3)
    PR.patch(c.img, (0, 900, 1080, 1350), fl, A * E(t, c.s0, .4))
    for i, nm in enumerate(names):
        label(d, (X0 + i * gap + H * .21, Y + 50), nm, A * E(t, c.s0 + .1 * i), PR.SCARLET if i == 0 else GREY, 20, "ms")
    # parcels pile up as the chain runs
    m = int(clamp((t - t0) / (t1 - t0)) * 6 + .001) if t > t0 else 0
    def pc(cx):
        for j in range(m):
            PR.parcel(cx, 640 + (j % 3) * 120 - (j // 3) * 60, 1700 - (j // 3) * 100, 110, 96)
    PR.patch(c.img, (500, 1300, 1080, 1720), pc, A)

def cam_chain(c): return push_cam(c, .04)

# ===================== 3. the name: McCracken, 1980s =====================
def s_name(c):
    t, d, A = c.t, c.d, c.A
    t0 = c.at("in the nineteen")
    text(d, (CX, 380), "1980s", F("serifb", 150), INK, A * E(t, t0 - .1), "ms")
    k = EB(t, c.at("anthropologist") - .3, .55); oy = 60 * (1 - k); a = A * min(1, k * 2)
    card(d, (70, 470 + oy, 1010, 1080 + oy), a)
    label(d, (130, 560 + oy), "named by anthropologist", a, GREY, 22, bg=CARD)
    text(d, (130, 640 + oy), "Grant McCracken", F("serif", 62), INK, A * E(t, c.at("grant") - .1), bg=CARD)
    line_p(d, (130, 690 + oy), (950, 690 + oy), ease(ramp(t, c.at("named") - .1, c.at("named") + .5)), LINE, A, 2, bg=CARD)
    fh = F("serifb", 120)
    lay = layout("the Diderot effect", fh, 126, 860 + oy, 880, 120)
    T = c.times("the diderot effect")
    highlight(d, rects(lay, 1, 1), ease(ramp(t, T[1], T[1] + .5)), 120, a=A, bg=CARD)
    words(d, lay, fh, t, A, wtimes=T, bg=CARD, rise=14)
    label(d, (130, 1010 + oy), "phenomenon, noun", A * E(t, T[-1] + .1), GREY, 20, bg=CARD)
    ts = c.at("still")
    kk = E(t, ts - .2, .5)
    PR.patch(c.img, (300, 1150, 780, 1420), lambda cx: [PR.icon(cx, "phone", 420, 1290, 1.1, INK), PR.parcel(cx, 560, 1370, 150, 120)], A * kk)
    label(d, (CX, 1460), "and we still do it today", A * E(t, c.at("it to day") - .1), INK, 24, "ms")

# ===================== 4. the living room chain =====================
def s_room(c):
    t, d, A = c.t, c.d, c.A
    tS = c.at("sofa")
    seq = [("table", c.at("coffee table"), c.at("outdated"), c.at("replace") + .2, "outdated", (540, 1420)),
           ("curtains", c.at("curtains"), c.at("match"), c.at("match") + .55, "don't match", (800, 760)),
           ("rug", c.at("rug"), c.at("worn"), c.at("worn") + .45, "worn", (560, 1530)),
           ("tv", c.at("television"), c.at("upgrading"), c.at("upgrading") + .65, "upgrade?", (240, 960))]
    st = {"sofa": (0, ease(ramp(t, tS - .5, tS + .1)))}
    for nm, td, ttag, trep, _, _ in seq:
        st[nm] = (ease(ramp(t, td - .3, ttag)), ease(ramp(t, trep - .1, trep + .15)))
    ks = EB(t, tS - .5, .5)
    living(c.img, A, st)
    for nm, td, ttag, trep, tg, (x, y) in seq:
        a = A * E(t, ttag - .1, .25) * (1 - E(t, trep - .15, .2))
        if a > .01:
            w = F("sansb", 30).getlength(tg) + 40
            card(d, (x - w / 2, y - 44, x + w / 2, y + 4), a, fill=(250, 236, 230), edge=(220, 170, 160), r=10, shadow=False)
            text(d, (x, y - 10), tg, F("sansb", 30), RED, a, "ms", bg=(250, 236, 230))
        poof(d, x, y + 20, t, trep - .05, 140)
    poof(d, 610, 1200, t, tS - .1, 220)
    # orders pile up by the door
    n = 1 + sum(1 for s_ in seq if t > s_[3]) if t > tS - .2 else 0
    def pc(cx):
        for j in range(n): PR.parcel(cx, 830 + (j % 2) * 110 - (j // 2) * 40, 1900 - (j // 2) * 96, 120, 96)
    PR.patch(c.img, (700, 1450, 1080, 1920), pc, A)
    # the receipt unrolls at the end
    tb, te = c.at("before long"), c.at("entire")
    kr = ease(ramp(t, tb - .1, te + .3))
    if kr > 0:
        items = [("Sofa", "£899"), ("Coffee table", "£249"), ("Curtains", "£120"), ("Rug", "£180"), ("Television", "£649")]
        H = 120 + 60 * len(items) + 90
        y0 = 250; y1 = y0 + H * kr
        d.rectangle((300, y0 + 8, 790, y1 + 8), fill=ink((200, 190, 172), A))
        d.rectangle((290, y0, 780, y1), fill=ink((252, 250, 244), A))
        text(d, (535, y0 + 60), "RECEIPT", F("monom", 32), INK, A * (y1 > y0 + 70), "ms", bg=(252, 250, 244))
        for i, (a_, b_) in enumerate(items):
            yy = y0 + 130 + i * 60
            if y1 > yy + 10:
                text(d, (320, yy), a_, F("mono", 30), INK, A, bg=(252, 250, 244)); text(d, (750, yy), b_, F("mono", 30), INK, A, "rs", bg=(252, 250, 244))
        yt = y0 + 130 + len(items) * 60 + 30
        if y1 > yt + 10:
            d.line([(320, yt - 34), (750, yt - 34)], fill=ink(INK, A), width=2)
            text(d, (320, yt + 10), "TOTAL", F("monom", 32), INK, A, bg=(252, 250, 244))
            text(d, (750, yt + 10), "£2,097", F("monom", 32), RED, A, "rs", bg=(252, 250, 244))
    # beat captions
    caption(d, t, A * (1 - kr), "A beautiful new sofa.", c.at("imagine buying"), seq[0][1] - .2)
    caption(d, t, A * (1 - kr), "The coffee table looks outdated.", seq[0][1] - .2, seq[1][1] - .3)
    caption(d, t, A * (1 - kr), "Now the curtains don’t match.", seq[1][1] - .3, seq[2][1] - .2)
    caption(d, t, A * (1 - kr), "The rug looks worn.", seq[2][1] - .2, seq[3][1] - .4)
    caption(d, t, A * (1 - kr), "The TV needs upgrading too.", seq[3][1] - .4, tb)
    label(d, (535, 800), "one sofa → an entire living room", A * E(t, c.at("living room") - .2), RED, 24, "ms")
    sam = Track(dict(x=170, y=1970, s=1.05, seed=1, **P("phone1", smile=.6)), [
        (seq[0][2], dict(smile=0, brow=.9, looky=-.3), .3), (seq[0][3] - .3, dict(typing=1, looky=1, smile=.3), .3),
        (seq[1][2], dict(typing=0, looky=-.3, brow=1.0, smile=0), .3), (seq[1][3] - .3, dict(typing=1, looky=1), .3),
        (seq[2][2], dict(typing=0, looky=-.3, sad=.3), .3), (seq[2][3] - .3, dict(typing=1, looky=1), .3),
        (seq[3][2], dict(typing=0, looky=-.3, sad=.4), .3), (seq[3][3] - .3, dict(typing=1.3, looky=1), .3),
        (tb + .4, dict(typing=0, looky=-.2, brow=1.3, mopen=.35, sad=.5), .4)])
    c.chars([("sam", cstate(sam, t))])

def cam_room(c):
    k = ease(ramp(c.t, c.at("before long") - .3, c.at("entire") + .3))
    return 1.03 - .03 * k + .0 * c.p, 0, 0

# ===================== 5. you were happy before =====================
def s_before(c):
    t, d, A = c.t, c.d, c.A
    T = c.times("the interesting thing you were perfectly happy with everything before")
    label(d, (CX, 280), "the interesting thing?", A * E(t, T[0] - .1), GREY, 26, "ms")
    f = F("serif", 66)
    lay = layout("You were perfectly happy with everything before.", f, CX, 380, 880, 80, "center")
    highlight(d, rects(lay, 2, 3), ease(ramp(t, T[5], T[6] + .4)), 66, a=A)
    words(d, lay, f, t, A, wtimes=T[3:])
    k = EB(t, c.s0 + .1, .55); a = A * min(1, k * 2)
    x0, y0 = 220, 600 + 40 * (1 - k)
    d.rectangle((x0 + 10, y0 + 14, x0 + 650, y0 + 800), fill=ink((196, 186, 168), a))
    d.rectangle((x0, y0, x0 + 640, y0 + 786), fill=ink((252, 250, 244), a))
    sc = .52
    living(c.img, a, {}, box=(x0 + 30, y0 + 30, x0 + 610, y0 + 660), scale=sc, ox=x0 + 30, oy=y0 + 30 - 540 * sc, clip=(x0 + 30, y0 + 30, x0 + 610, y0 + 660))
    text(d, (x0 + 320, y0 + 740), "before", F("serifi", 60), INK, a, "ms", bg=(252, 250, 244))
    sam = Track(dict(x=860, y=1970, s=1.15, seed=1, **P("relaxed", turn=-.4, lookx=-1, looky=-.3, sad=.3, smile=.2)), [
        (T[6], dict(smile=.45, sad=.1, nodding=.4), .5)])
    c.chars([("sam", cstate(sam, t))])

# ===================== 6. definition =====================
def s_def(c):
    t, d, A = c.t, c.d, c.A
    tt = c.times("that's the diderot effect")
    f = F("serifb", 104)
    lay = layout("The Diderot effect", f, CX, 380, 1000, 100, "center")
    highlight(d, rects(lay, 1, 1), ease(ramp(t, tt[2] + .1, tt[2] + .6)), 104, a=A)
    words(d, lay, f, t, A, wtimes=list(tt[1:]))
    D = "A new possession can change our perception of what we already own, creating a desire for things we never previously needed."
    T = c.times("a new possession can change our perception of what we already own creating a desire for things we never previously needed")
    fd = F("serif", 56)
    l2 = layout(D, fd, CX, 540, 840, 68, "center")
    highlight(d, rects(l2, 4, 6), ease(ramp(t, T[4], T[6] + .4)), 56, a=A)
    underline(d, rects(l2, 18, 20), ease(ramp(t, T[18], T[20] + .4)), RED, A, 14)
    words(d, l2, fd, t, A, wtimes=T)
    kd = ease(ramp(t, T[4], T[6] + .5)); kw = T[14]
    def row(cx):
        cx.save(); cx.translate(80, 1010); cx.scale(.36, .36)
        PR.rr(cx, 0, 300, 260, 560, 60); PR.fill(cx, PR.SCARLET); PR.rr(cx, 0, 300, 260, 560, 60); PR.stroke(cx, PR.GOLD, 12)
        PR.armchair(cx, 420, 260, 300, 300, kd)
        PR.coffee_table(cx, 860, 420, 300, (150, 116, 84), kd)
        PR.tv(cx, 1300, 220, 300, kd)
        PR.floor_lamp(cx, 1880, 600, PR.dull((230, 200, 140), kd))
        PR.rug(cx, 2250, 520, 360, 120, (140, 150, 120), kd)
        cx.restore()
    PR.patch(c.img, (60, 1000, 1080, 1260), row, A * E(t, T[0] - .2))
    label(d, (130, 1300), "new", A * E(t, T[0]), PR.SCARLET, 22, "ms")
    for j, x in enumerate((265, 445, 610, 760, 900)):
        kk = E(t, kw + j * .12, .3)
        if kk > .01:
            card(d, (x - 50, 1340, x + 50, 1384), A * kk, fill=(250, 236, 230), edge=(220, 170, 160), r=8, shadow=False)
            text(d, (x, 1372), "want", F("sansb", 26), RED, A * kk, "ms", bg=(250, 236, 230))

# ===================== 7. ask yourself =====================
def s_ask(c):
    t, d, A = c.t, c.d, c.A
    label(d, (CX, 270), "before your next purchase", A * E(t, c.at("before your") - .1), GREY, 24, "ms")
    QQ = "Am I buying one thing, or am I buying the beginning of a chain reaction?"
    T = c.times("am i buying one thing or am i buying the beginning of a chain reaction")
    f = F("serif", 64)
    lay = layout(QQ, f, CX, 380, 840, 78, "center")
    highlight(d, rects(lay, 3, 4), ease(ramp(t, T[3], T[4] + .4)), 64, a=A)
    underline(d, rects(lay, 12, 14), ease(ramp(t, T[13], T[14] + .4)), RED, A, 14)
    words(d, lay, f, t, A, wtimes=T)
    k = EB(t, c.at("ask") - .4, .5); a = A * min(1, k * 2)
    card(d, (90, 700, 560, 960), a)
    text(d, (130, 770), "Basket · 1 item", F("sansb", 36), INK, a, bg=CARD)
    text(d, (130, 820), "New sofa", F("sans", 32), GREY, a, bg=CARD)
    d.rounded_rectangle((130, 860, 520, 930), 35, fill=ink(PR.SCARLET, a, CARD))
    text(d, (325, 907), "Buy now", F("sansbb", 34), (255, 255, 255), a, "ms", bg=PR.SCARLET)
    tc = T[13]
    def dm(cx):
        PR.domino(cx, 380, 1360, 300, 0, PR.SCARLET, 2)
    PR.patch(c.img, (300, 1000, 600, 1380), dm, A * E(t, c.s0 + .3))
    for j in range(4):
        gk = E(t, tc - .2 + j * .15, .35)
        x = 540 + j * 105
        if gk > .01:
            dashed(d, [(x, 1360), (x, 1360 - 300 + j * 10), (x + 126, 1360 - 300 + j * 10), (x + 126, 1360), (x, 1360)], GREY, A * gk, 3, 10, 8)
    label(d, (720, 1020), "what comes next?", A * E(t, tc + .2), RED, 22, "ms")
    sam = Track(dict(x=880, y=1980, s=1.1, seed=1, **P("phone1", looky=.8, smile=.3)), [
        (c.at("ask") - .2, P("chin", turn=-.3, lookx=-.6, brow=.9), .5),
        (T[-1] + .2, dict(smile=.5, brow=.5, nodding=.5), .4)])
    c.chars([("sam", cstate(sam, t))])

# ===================== 8. end card =====================
def s_card(c):
    t, d, A = c.t, c.d, c.A
    T = c.times("there's a name for that")
    f = F("serifb", 120)
    lay = layout("There’s a Name \\n for That", f, CX, 900, 1000, 130, "center")
    highlight(d, rects(lay, 2, 2), ease(ramp(t, T[2], T[2] + .35)), 120, a=A, pad=10)
    words(d, lay, f, t, A, wtimes=T)
    label(d, (CX, 1150), "05 · the diderot effect", A * E(t, T[-1] + .2), GREY, 24, "ms")
    PR.patch(c.img, (440, 1200, 640, 1460), lambda cx: PR.domino(cx, 500, 1440, 220, 0, PR.SCARLET, 2), A * E(t, T[-1] + .4))

# ===================== sound =====================
def cues(ep):
    n = ep.narr; at = n.at
    from tnft import audio as au
    T = n.times("have you ever bought something new only to suddenly feel dissatisfied with everything you already own")
    c = [(0.0, "pop", 0), (0.03, "whoosh", -10), (T[10] - .1, au.whoosh(.9, False), -8)]
    c += [(at("in the 18th") - .2, "paper"), (at("received") - .1, "whoosh", -6), (at("received") + .35, "chime", -10), (at("loved"), "pop", -10)]
    c += [(at("shabby") - .3, "bend", -6)]
    for w in ("replacing", "possessions", "elegant", "to match"): c.append((at(w, 18) - .05, "pop", -8))
    T2 = n.times("what started with a single gift became a chain of unnecessary acquisitions", 23)
    for i in range(7): c.append((T2[5] - .05 + (T2[11] + .2 - T2[5] + .05) * i / 7 + .2, "tick", -2 - i * .3))
    c += [(T2[11] + .5, "thud", -8)]
    c += [(at("in the nineteen") - .2, "paper"), (at("diderot", 30) + .1, "tick", -6), (at("still") - .1, "pop", -10)]
    c += [(at("imagine buying") - .2, au.whoosh(.6), -8), (at("sofa", 37) - .2, "thud", -8), (at("sofa", 37) - .1, "pop", -6)]
    for w, a_ in (("outdated", 0), ("match", 0), ("worn", 0), ("upgrading", 0)): c.append((at(w, 39) - .1, "bend", -12))
    for tt in (at("replace", 40) + .2, at("match", 40) + .55, at("worn", 40) + .45, at("upgrading", 40) + .65):
        c += [(tt - .05, "pop", -6), (tt + .1, "thud", -14)]
    tb, te = at("before long"), at("entire")
    c += [(tb, au.typing(te - tb + .3, 16), -8), (te + .35, "chime", -6)]
    c += [(at("the interesting") - .2, "whoosh", -10), (at("happy") , "chime", -14)]
    c += [(at("that's the") - .2, "whoosh", -10), (at("desire") , "pop", -10)]
    c += [(at("so before") - .2, "whoosh", -10), (at("chain reaction", 74) - .1, au.whoosh(.5), -10)]
    c += [(at("name", 77) + .05, "chime", -4)]
    return c

def build(fmt="vertical"):
    narr = Narration(os.path.join(HERE, "words.json"), os.path.join(HERE, "narration.mp3"))
    sc = [
        Scene("cold open", 0, s_open, push_cam, tin="cut", tout="lift"),
        Scene("diderot's study", "in the 18th", s_study, cam_study, tin="rise", tout="fade", lead=.3),
        Scene("chain reaction", "what started", s_chain, cam_chain, tin="fade", tout="lift", lead=.3),
        Scene("the name", "in the nineteen", s_name, push_cam, tin="rise", tout="fade", lead=.3),
        Scene("living room", "imagine buying", s_room, cam_room, tin="zoom", tout="fade", lead=.3),
        Scene("before", "the interesting", s_before, push_cam, tin="rise", tout="fade", lead=.3),
        Scene("definition", "that's the diderot", s_def, push_cam, tin="fade", tout="lift", lead=.3),
        Scene("ask yourself", "so before your", s_ask, push_cam, tin="rise", tout="fade", lead=.3),
        Scene("end card", "and there's a name", s_card, tin="fade", tout="fade", lead=.2),
    ]
    return Episode("The Diderot Effect", 5, narr, sc, fmt=fmt, tail=2.8, cues=cues, music=dict(music_db=-25, duck_db=-8, sfx_db=-13))
