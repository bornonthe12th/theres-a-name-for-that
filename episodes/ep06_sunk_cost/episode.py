"""There's a Name for That — Episode 06: The Sunk Cost Fallacy.
Metaphor: money already spent is coins dropped into a tank of water. They sink to the bottom, out of reach,
whatever you decide next. Every timing is a word in the narration (c.at / c.times)."""
import os, math, random
from tnft.brand import *
from tnft.draw import *
from tnft import props as PR
from tnft.rig import Track, P, cstate, hand_pos
from tnft.engine import Scene, Episode
from tnft.timing import Narration

HERE = os.path.dirname(os.path.abspath(__file__))
CX = 540
TK = (250, 236, 200)          # ticket paper
NIGHT = (44, 52, 74)

def push_cam(c, amt=.035): return 1.0 + amt * ease(c.p), 0, 0

def caption(d, t, A, s, t0, t1=None, y=360, size=62, col=INK):
    a = A * E(t, t0 - .1, .3) * (1 - (E(t, t1 - .25, .25) if t1 else 0))
    if a > .01:
        lay = layout(s, F("serifi", size), CX, y, 900, int(size * 1.2), "center")
        words(d, lay, F("serifi", size), t, a, color=col)

def ticket_card(c, x, y, s, a, price="£45", top="CONCERT", sub="ADMIT ONE", strike_p=0.0, rot=0.0):
    """Ticket centred at (x, y), scale s. strike_p strikes the price through in red."""
    if a <= .01: return
    w, h = 420 * s, 200 * s
    def f(cx):
        cx.save(); cx.translate(x, y); cx.rotate(rot); PR.ticket(cx, -w / 2, -h / 2, w, h, TK); cx.restore()
    PR.patch(c.img, (x - w, y - w, x + w, y + w), f, a)
    d = c.d
    if abs(rot) < .02:
        label(d, (x - w * .5 + 34 * s, y - h * .5 + 52 * s), top, a, GREY, int(22 * s), bg=TK)
        text(d, (x - w * .5 + 30 * s, y + h * .5 - 44 * s), price, F("serifb", int(86 * s)), INK, a, bg=TK)
        if strike_p > 0:
            fw = F("serifb", int(86 * s)).getlength(price)
            strike(d, [[x - w * .5 + 30 * s, y + h * .5 - 44 * s, x - w * .5 + 30 * s + fw]], strike_p, int(86 * s), a=a, width=7, bg=TK)

def coins_in_tank(c, t, box, drops, a=1.0, water_frac=.32, clear=0.0):
    """box = tank (x0, y0, x1, y1); drops = [(t0, x, seed)]. clear fades the coins out (fresh start)."""
    x0, y0, x1, y1 = box
    wt = y0 + (y1 - y0) * water_frac
    def f(cx):
        PR.tank(cx, x0, y0, x1, y1, wt, t)
        cx.push_group()
        for i, (t0, x, sd) in enumerate(drops):
            floor = y1 - 4 - (i // 7) * 26
            PR.sinking_coin(cx, x, t, t0, wt, floor, 30, sd)
        cx.pop_group_to_source(); cx.paint_with_alpha(1 - clear)
    PR.patch(c.img, (x0 - 20, y0 - 300, x1 + 20, y1 + 20), f, a)

def settled(n, x0, x1, seed=3):
    r = random.Random(seed)
    return [(-50.0, x0 + 40 + ((i * 53) % 7) * (x1 - x0 - 80) / 6 + r.uniform(-10, 10), i) for i in range(n)]

# ===================== 0. cold open: soaked, clutching a ticket =====================
def s_open(c):
    t, d, A = c.t, c.d, c.A
    Q = "Have you ever kept going just because you'd already paid?"
    T = c.times("have you ever kept going just because you'd already paid")
    PR.patch(c.img, (0, 0, 1080, 1920), lambda cx: PR.rain(cx, 0, 560, 1080, 1920, t, 90, 1.0), A)
    f = F("serif", 70)
    lay = layout(Q, f, CX, 300, 860, 84, "center")
    highlight(d, rects(lay, 8, 9), ease(ramp(t, T[8], T[9] + .4)), 70, a=A)
    words(d, lay, f, t, A, wtimes=T)
    sam = Track(dict(x=520, y=1960, s=1.25, seed=1, **P("offer_r", sad=.6, brow=1.0, looky=.3, lookx=.6, turn=.2)), [
        (T[3], dict(sad=.8, lookx=-.4, turn=-.15), .5), (T[9], dict(looky=.7, lookx=.8, turn=.25, sad=.9), .5)])
    st = cstate(sam, t)
    hx, hy = hand_pos(st, "r")
    # umbrella over Sam's head (left hand), ticket held out in the right hand
    PR.patch(c.img, (0, 600, 1080, 1960), lambda cx: PR.umbrella(cx, st["x"] - 110, 1760, 1.3, (70, 78, 92), .85), A)
    ticket_card(c, hx + 60, hy - 140, .78, A)
    c.chars([("sam", st)])

# ===================== 1. Concorde: costs climbing, coins sinking =====================
TANK1 = (230, 1080, 850, 1460)
def drops_concorde(c):
    tc, te = c.at("costs"), c.at("spent") + .2
    r = random.Random(7); out = []
    n = 16
    for i in range(n):
        ti = tc + (te - tc) * (i / (n - 1)) ** .75
        out.append((ti, TANK1[0] + 60 + r.uniform(0, TANK1[2] - TANK1[0] - 120), i))
    return out

def s_concorde(c):
    t, d, A = c.t, c.d, c.A
    t60 = c.at("1960s")
    text(d, (CX, 380), "1960s", F("serifb", 150), INK, A * E(t, t60 - .1), "ms")
    label(d, (CX, 450), "britain  +  france", A * E(t, c.at("britain") - .1), GREY, 26, "ms")
    tcon = c.at("concorde")
    k = eout(ramp(t, tcon - .6, tcon + 1.2))
    x = -400 + 900 * k + 6 * (t - tcon) * (k >= 1)
    PR.patch(c.img, (0, 480, 1080, 760), lambda cx: PR.concorde(cx, x, 640, 1.2), A * E(t, tcon - .6, .3))
    label(d, (CX, 760), "a supersonic airliner", A * E(t, c.at("supersonic") - .1) * (1 - E(t, c.at("costs") - .3)), GREY, 24, "ms")
    tc = c.at("costs")
    a2 = A * E(t, tc - .1)
    if a2 > .01:
        label(d, (CX, 780), "costs kept climbing", a2 * (1 - E(t, c.at("critics") - .3)), RED, 26, "ms")
        arrow(d, (870, 980), (870, 820), ease(ramp(t, tc, c.at("climbing") + .4)), RED, a2 * (1 - E(t, c.at("critics") - .3)), 6, 22)
    coins_in_tank(c, t, TANK1, drops_concorde(c), A * E(t, tc - .4))
    ka = A * E(t, c.at("critics") - .1)
    caption(d, t, A, "“…so much was already spent.”", c.at("critics"), None, 820, 52)
    if ka > .01:
        lab = "already spent"
        w = F("monom", 26).getlength(lab.upper()) + 2 * len(lab)
        hl = ease(ramp(t, c.at("already", c.at("critics")), c.at("spent") + .4))
        highlight(d, [[CX - w / 2, 990, CX + w / 2]], hl, 30, a=ka)
        label(d, (CX, 990), lab, ka, INK, 26, "ms")

def cam_concorde(c): return push_cam(c, .03)

# ===================== 2. nickname card =====================
def s_nick(c):
    t, d, A = c.t, c.d, c.A
    t0 = c.at("1976")
    text(d, (CX, 380), "1976", F("serifb", 150), INK, A * E(t, t0 - .1), "ms")
    k = EB(t, c.at("biologists") - .3, .55); oy = 60 * (1 - k); a = A * min(1, k * 2)
    card(d, (70, 470 + oy, 1010, 1010 + oy), a)
    label(d, (130, 560 + oy), "nicknamed by two biologists", a, GREY, 22, bg=CARD)
    line_p(d, (130, 600 + oy), (950, 600 + oy), ease(ramp(t, c.at("nicknamed") - .1, c.at("nicknamed") + .5)), LINE, A, 2, bg=CARD)
    fh = F("serifb", 112)
    lay = layout("the Concorde fallacy", fh, 126, 740 + oy, 880, 118)
    T = c.times("the concorde fallacy")
    highlight(d, rects(lay, 1, 1), ease(ramp(t, T[1], T[1] + .5)), 112, a=A, bg=CARD)
    words(d, lay, fh, t, A, wtimes=T, bg=CARD, rise=14)
    label(d, (130, 950 + oy), "noun · nature, 1976", A * E(t, T[-1] + .1), GREY, 20, bg=CARD)
    # the jet sinks into the tank under the card
    kk = ramp(t, T[-1], c.s1)
    def f(cx):
        cx.save(); cx.rectangle(300, 1080, 480, 380); cx.clip()
        PR.concorde(cx, 540, 1200 + 180 * ease(kk), .55, edge=(60, 58, 56)); cx.restore()
        PR.tank(cx, 300, 1160, 780, 1460, 1250, t)
    PR.patch(c.img, (280, 1080, 800, 1480), f, A * E(t, c.at("biologists"), .4))

# ===================== 3. the 1985 experiment =====================
def s_study(c):
    t, d, A = c.t, c.d, c.A
    text(d, (CX, 380), "1985", F("serifb", 150), INK, A * E(t, c.at("1985") - .1), "ms")
    label(d, (CX, 450), "psychologists", A * E(t, c.at("psychologists") - .1), GREY, 22, "ms")
    text(d, (CX, 520), "Hal Arkes & Catherine Blumer", F("serif", 52), INK, A * E(t, c.at("hal") - .1), "ms")
    tg = c.at("given")
    ka = A * E(t, tg - .1); kb = A * E(t, c.at("trips") - .1)
    ticket_card(c, 300, 820, .85, ka, "$100", "trip a")
    ticket_card(c, 745, 820, .85, kb, "$50", "trip b")
    label(d, (CX, 1000), "same weekend · no refunds", A * E(t, c.at("same weekend") - .1), GREY, 22, "ms")
    tp = c.at("pricier")
    # result bar
    kr = ease(ramp(t, c.at("more than") - .1, tp + .5))
    if A * E(t, c.at("more than") - .2) > .01:
        a = A * E(t, c.at("more than") - .2)
        d.rectangle((140, 1090, 940, 1150), outline=ink(LINE, a), width=2)
        d.rectangle((140, 1090, 140 + 800 * .54 * kr, 1150), fill=ink(RED, a * .85))
        text(d, (150 + 800 * .54 * kr, 1135), f"{int(54 * kr)}%", F("monom", 34), INK, a, "ls")
        label(d, (140, 1200), "picked the pricier trip", a, RED, 24)
    ring = E(t, tp - .1, .3) * A
    if ring > .01:
        d.rounded_rectangle((105, 715, 495, 925), 30, outline=ink(RED, ring), width=6)
    tj = c.at("enjoy")
    ke = A * E(t, tj - .1)
    if ke > .01:
        d.rounded_rectangle((550, 715, 940, 925), 30, outline=ink(GREEN, ke), width=6)
        heart(d, 900, 715, 28, GREEN, ke)
        label(d, (720, 1300), "the one they’d enjoy more", ke, GREEN, 22, "ms")
        text(d, (720, 1370), "→ $50 trip", F("serifi", 48), GREEN, ke, "ms")

# ===================== 4. Sam's rainy night =====================
def s_sam(c):
    t, d, A = c.t, c.d, c.A
    tn = c.at("night"); tpour = c.at("pouring"); tex = c.at("exhausted"); tso = c.at("sofa")
    tgo = c.at("goes"); tpaid = c.at("paid for")
    kn = ease(ramp(t, tn - .2, tn + .8))
    kr = ease(ramp(t, tpour - .3, tpour + .4))
    ks = E(t, tso - .2, .4)
    def room(cx):
        PR.room(cx, 1080, 560, 1500, 1920, wall=mix((226, 214, 196), (150, 146, 150), kn * .5))
        PR.rr(cx, 600, 640, 960, 1000, 8); PR.fill(cx, mix((200, 220, 226), NIGHT, kn))
        cx.save(); PR.rr(cx, 600, 640, 960, 1000, 8); cx.clip(); PR.rain(cx, 600, 640, 960, 1000, t, 40, kr, col=(170, 190, 210)); cx.restore()
        PR.rr(cx, 600, 640, 960, 1000, 8); PR.stroke(cx, PR.WHITE, 14)
        cx.move_to(780, 640); cx.line_to(780, 1000); cx.move_to(600, 820); cx.line_to(960, 820); PR.stroke(cx, PR.WHITE, 10)
        if kn > .3:
            cx.arc(880, 700, 26, 0, 2 * math.pi); PR.fill(cx, (236, 232, 214), kn * (1 - kr))
        if ks > 0:
            g = PR.cairo.RadialGradient(780, 1300, 40, 780, 1300, 360)
            g.add_color_stop_rgba(0, 1, .92, .6, .5 * ks); g.add_color_stop_rgba(1, 1, .92, .6, 0)
            cx.set_source(g); cx.arc(780, 1300, 360, 0, 2 * math.pi); cx.fill()
        PR.sofa(cx, 560, 1180, 440, 240, (150, 120, 96))
        PR.floor_lamp(cx, 1040, 1500, (240, 210, 150))
    PR.patch(c.img, (0, 540, 1080, 1920), room, A)
    # ticket floats top-left
    tt = c.at("concert ticket")
    ticket_card(c, 300, 760, .9, A * E(t, tt - .15), "£45" if t > c.at("fortyfive") - .1 else "", "concert", "ADMIT ONE")
    if t > c.at("refunds") - .05:
        stamp(d, 300, 905, "NO REFUNDS", t, c.at("refunds") - .05, RED, 36)
    # beat captions
    caption(d, t, A, "A concert ticket.", tt, c.at("fortyfive"), 340)
    caption(d, t, A, "£45. No refunds.", c.at("fortyfive"), tn - .1, 340)
    caption(d, t, A, "The night arrives.", tn - .1, tpour - .1, 340)
    caption(d, t, A, "It’s pouring.", tpour - .1, tex - .1, 340)
    caption(d, t, A, "Sam is exhausted.", tex - .1, tso - .2, 340)
    caption(d, t, A, "The sofa looks perfect.", tso - .2, c.at("but sam") - .1, 340)
    caption(d, t, A, "But Sam goes anyway.", c.at("but sam") - .1, tpaid - .3, 340)
    if A * E(t, tso) > .01:
        a = A * E(t, tso) * (1 - E(t, tgo - .3))
        label(d, (780, 1140), "perfect", a, GREY, 24, "ms")
    # Sam
    out = ease(ramp(t, tgo - .1, tgo + 1.0))
    sam = Track(dict(x=330, y=1960, s=1.1, seed=1, **P("relaxed", smile=.3, lookx=-.5, turn=-.15)), [
        (tt, dict(lookx=-.8, looky=-.6, smile=.6), .4),
        (tn, dict(lookx=1, looky=-.4, turn=.3, smile=.1), .4),
        (tpour, dict(sad=.6, brow=1.0, smile=0), .4),
        (tex, dict(sad=.9, mopen=.6, blink=.6, nod=10, looky=.6), .5),
        (tex + .9, dict(mopen=0, blink=0), .3),
        (tso, dict(lookx=1, looky=.3, turn=.35, smile=.4, sad=.3), .4),
        (c.at("but sam") , P("defend", sad=.4, brow=1.2, smile=0, lookx=-.4, turn=-.2), .4),
        (tgo, dict(x=520, turn=.5, lookx=1), .9),
        (tpaid - .2, P("explain_r", talk=.9, x=520, sad=.5, brow=1.3, turn=.2, lookx=-.5), .3),
        (c.end_of("for it") + .1, dict(talk=0), .2)])
    st = cstate(sam, t)
    if out > 0:
        PR.patch(c.img, (0, 600, 1080, 1960), lambda cx: PR.umbrella(cx, st["x"] - 100, 1740, 1.15, (70, 78, 92), out), A * min(1, out * 3))
    if t > tpaid - .3:
        say(d, 500, 1040, "“I paid for it.”", F("serifi", 54), A * E(t, tpaid - .3, .3), 480, "left")
    c.chars([("sam", st)])

def cam_sam(c):
    k = ease(ramp(c.t, c.at("goes") - .2, c.at("goes") + 1.2))
    return 1.0 + .03 * ease(c.p) + .02 * k, 0, 0

# ===================== 5. gone either way =====================
TANK5 = (300, 1080, 780, 1450)
def s_gone(c):
    t, d, A = c.t, c.d, c.A
    S = "That money is gone either way."
    T = c.times("that money is gone either way")
    f = F("serif", 62)
    lay = layout(S, f, CX, 340, 880, 76, "center")
    highlight(d, rects(lay, 4, 5), ease(ramp(t, T[4], T[5] + .4)), 62, a=A)
    words(d, lay, f, t, A, wtimes=T)
    coins_in_tank(c, t, TANK5, settled(9, TANK5[0], TANK5[2]), A * E(t, c.s0, .35))
    label(d, (CX, 1060), "£45 · already spent", A * E(t, T[1]), INK, 24, "ms")
    ts, tg = c.at("staying"), c.at("going")
    # fork
    fa = A * E(t, ts - .3)
    if fa > .01:
        line_p(d, (CX, 960), (CX, 860), 1, GREY, fa, 4)
        arrow(d, (CX, 860), (270, 640), ease(ramp(t, ts - .2, ts + .4)), INK, fa, 5, 20)
        arrow(d, (CX, 860), (810, 640), ease(ramp(t, tg - .2, tg + .4)), INK, A * E(t, tg - .3), 5, 20)
        label(d, (270, 600), "stay home", A * E(t, ts), INK, 26, "ms")
        label(d, (810, 600), "go", A * E(t, tg), INK, 26, "ms")
    tl = c.at("lose"); tb = c.at("bring")
    label(d, (270, 940), "still gone", A * E(t, tl), RED, 22, "ms")
    label(d, (810, 940), "still gone", A * E(t, tb), RED, 22, "ms")

# ===================== 6. definition =====================
def s_def(c):
    t, d, A = c.t, c.d, c.A
    tt = c.times("that's the sunk cost fallacy")
    f = F("serifb", 84)
    lay = layout("The sunk cost fallacy", f, CX, 400, 860, 110, "center")
    highlight(d, rects(lay, 1, 2), ease(ramp(t, tt[2], tt[3] + .4)), 84, a=A)
    words(d, lay, f, t, A, wtimes=list(tt[1:]))
    D = "Letting what you can’t get back decide what you do next."
    T = c.times("letting what you can't get back decide what you do next")
    fd = F("serif", 60)
    top = 400 + 110 * (nlines(lay) - 1) + 150
    l2 = layout(D, fd, CX, top, 860, 74, "center")
    underline(d, rects(l2, 3, 5), ease(ramp(t, T[3], T[5] + .4)), RED, A, 14)
    highlight(d, rects(l2, 7, 10), ease(ramp(t, T[7], T[10] + .4)), 60, a=A)
    words(d, l2, fd, t, A, wtimes=T)
    coins_in_tank(c, t, (130, 1120, 470, 1420), settled(6, 130, 470, 5), A * E(t, T[0] - .2))
    label(d, (300, 1470), "can’t get back", A * E(t, T[3]), RED, 22, "ms")
    k = ease(ramp(t, T[6] - .1, T[6] + .5))
    arrow(d, (500, 1260), (900, 1260), k, RED, A, 6, 24)
    label(d, (720, 1230), "decides", A * E(t, T[6]), RED, 22, "ms")
    label(d, (900, 1320), "next", A * E(t, T[10] - .1), INK, 26, "ms")

# ===================== 7. why, and the caveat =====================
def s_why(c):
    t, d, A = c.t, c.d, c.A
    text(d, (CX, 330), "Why?", F("serifb", 110), INK, A * E(t, c.at("why") - .1), "ms")
    T1 = c.times("quitting feels like admitting a loss")
    f = F("serif", 58)
    l1 = layout("Quitting feels like admitting a loss.", f, CX, 470, 900, 70, "center")
    underline(d, rects(l1, 3, 5), ease(ramp(t, T1[3], T1[5] + .5)), RED, A, 14)
    words(d, l1, f, t, A, wtimes=T1)
    T2 = c.times("to be fair commitment is often wise")
    l2 = layout("To be fair, commitment is often wise.", f, CX, 640, 900, 70, "center")
    underline(d, rects(l2, 5, 6), ease(ramp(t, T2[5], T2[6] + .5)), GREEN, A, 14, dash=False)
    words(d, l2, f, t, A, wtimes=T2)
    T3 = c.times("the mistake is ignoring the future")
    l3 = layout("The mistake is ignoring the future.", F("serifb", 56), CX, 810, 900, 70, "center")
    highlight(d, rects(l3, 5, 5), ease(ramp(t, T3[5], T3[5] + .45)), 56, a=A)
    words(d, l3, F("serifb", 56), t, A, wtimes=T3)
    # the road ahead
    kf = ease(ramp(t, T3[2], T3[5] + .2))
    arrow(d, (480, 1080), (480 + 440 * kf, 1080), 1 if kf > 0 else 0, INK, A * (kf > 0), 7, 28)
    label(d, (700, 1040), "the future", A * E(t, T3[5] - .2), INK, 30, "ms")
    stamp(d, 700, 1100, "LOSS", t, T1[5], RED, 90) if t < T2[0] - .2 else None
    sam = Track(dict(x=280, y=1960, s=1.1, seed=1, **P("relaxed", sad=.7, brow=1.1, looky=.4)), [
        (T2[0], P("shrug", sad=0, smile=.4, brow=.6, looky=-.3), .4),
        (T3[0], P("point_r", smile=.3, lookx=1, turn=.35, brow=.4), .4)])
    c.chars([("sam", cstate(sam, t))])

# ===================== 8. ask yourself =====================
def s_ask(c):
    t, d, A = c.t, c.d, c.A
    label(d, (CX, 280), "ask yourself", A * E(t, c.at("ask") - .1), GREY, 24, "ms")
    T = c.times("if i hadn't spent anything yet would i still choose this")
    f = F("serif", 66)
    lay = layout("If I hadn’t spent anything yet, would I still choose this?", f, CX, 390, 860, 80, "center")
    highlight(d, rects(lay, 6, 10), ease(ramp(t, T[6], T[10] + .4)), 66, a=A)
    words(d, lay, f, t, A, wtimes=T)
    ks = ease(ramp(t, T[2], T[4] + .3))
    coins_in_tank(c, t, (540, 1040, 900, 1380), settled(7, 540, 900, 8), A * E(t, c.s0 + .2), clear=ks)
    ticket_card(c, 300, 820, .9, A * E(t, c.s0 + .1), "£45", "concert", "ADMIT ONE", strike_p=ks)
    label(d, (300, 980), "start from zero", A * E(t, T[4]), GREEN, 22, "ms")
    sam = Track(dict(x=300, y=1980, s=1.05, seed=1, **P("chin", lookx=.6, turn=.2, brow=.8)), [
        (T[-1] + .2, dict(smile=.5, brow=.4, nodding=.4), .4)])
    c.chars([("sam", cstate(sam, t))])

# ===================== 9. end card =====================
def s_card(c):
    t, d, A = c.t, c.d, c.A
    T = c.times("there's a name for that")
    f = F("serifb", 120)
    lay = layout("There’s a Name \\n for That", f, CX, 900, 1000, 130, "center")
    highlight(d, rects(lay, 2, 2), ease(ramp(t, T[2], T[2] + .35)), 120, a=A, pad=10)
    words(d, lay, f, t, A, wtimes=T)
    label(d, (CX, 1150), "06 · the sunk cost fallacy", A * E(t, T[-1] + .2), GREY, 24, "ms")
    coins_in_tank(c, t, (420, 1240, 660, 1440), [(T[-1] + .3, 540, 1)], A * E(t, T[-1] + .2))

# ===================== sound =====================
def cues(ep):
    n = ep.narr; at = n.at
    from tnft import audio as au
    c = [(0.0, "pop", 0), (0.03, au.rustle(3.4, 40), -16)]
    c += [(at("in the 1960s") - .2, "paper"), (at("concorde") - .6, au.whoosh(1.2), -4)]
    for i, (t0, x, sd) in enumerate(drops_like(ep)):
        c.append((t0 + .33, "pop", -10 - (i % 3)))
    c += [(at("critics") - .1, "tick", -6)]
    c += [(at("in 1976") - .2, "paper"), (at("biologists") - .2, "whoosh", -10), (at("fallacy", 18) + .1, "chime", -10)]
    c += [(at("then in") - .2, "paper"), (at("given") - .1, "pop", -10), (at("trips") - .1, "pop", -10),
          (at("more than") , au.whoosh(.6), -10), (at("pricier") , "tick", -4), (at("enjoy"), "chime", -12)]
    c += [(at("now picture") - .2, "whoosh", -10), (at("concert ticket") - .1, "pop", -8), (at("refunds") - .05, "stamp", -6),
          (at("night") - .1, au.whoosh(.8, False), -12), (at("pouring") - .3, au.rustle(4.0, 90), -12), (at("sofa", 40) - .2, "chime", -16),
          (at("goes", 44) - .1, "whoosh", -8)]
    c += [(at("that money") - .2, "whoosh", -10), (at("staying") - .1, "tick", -6), (at("going", 50) - .1, "tick", -6), (at("bring"), "bend", -12)]
    c += [(at("that's the sunk") - .2, "whoosh", -10), (at("decide") , "pop", -10)]
    c += [(at("why") - .2, "whoosh", -10), (at("loss") , "stamp", -8), (at("wise"), "chime", -14), (at("future") , au.whoosh(.5), -10)]
    c += [(at("so ask") - .2, "whoosh", -10), (at("anything", 70), "bend", -14), (at("choose") + .3, "tick", -8)]
    c += [(at("name", 74) + .05, "chime", -4), (at("that", 75) + .6, "pop", -12)]
    return c

class _C:
    def __init__(self, narr, s0): self.narr, self.s0 = narr, s0
    def at(self, p, after=None): return self.narr.at(p, self.s0 - .6 if after is None else after)
def drops_like(ep): return drops_concorde(_C(ep.narr, ep.bounds[1][0]))

def build(fmt="vertical"):
    narr = Narration(os.path.join(HERE, "words.json"), os.path.join(HERE, "narration.mp3"))
    sc = [
        Scene("cold open", 0, s_open, push_cam, tin="cut", tout="lift"),
        Scene("concorde", "in the 1960s", s_concorde, cam_concorde, tin="rise", tout="fade", lead=.3),
        Scene("nickname", "in 1976", s_nick, push_cam, tin="fade", tout="lift", lead=.3),
        Scene("1985 study", "then in 1985", s_study, push_cam, tin="rise", tout="fade", lead=.3),
        Scene("sam's night", "now picture sam", s_sam, cam_sam, tin="zoom", tout="fade", lead=.3),
        Scene("gone either way", "that money is gone", s_gone, push_cam, tin="rise", tout="lift", lead=.3),
        Scene("definition", "that's the sunk cost", s_def, push_cam, tin="fade", tout="fade", lead=.3),
        Scene("why", "why quitting", s_why, push_cam, tin="rise", tout="fade", lead=.3),
        Scene("ask yourself", "so ask yourself", s_ask, push_cam, tin="fade", tout="lift", lead=.3),
        Scene("end card", "and there's a name", s_card, tin="rise", tout="fade", lead=.2),
    ]
    return Episode("The Sunk Cost Fallacy", 6, narr, sc, fmt=fmt, tail=2.8, cues=cues, music=dict(music_db=-25, duck_db=-8, sfx_db=-13))
