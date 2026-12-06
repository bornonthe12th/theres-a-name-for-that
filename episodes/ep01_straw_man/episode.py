"""There's a Name for That — Episode 01: The Straw Man.
Every timing below is a word in the narration (ctx.at / ctx.times), never a hard-coded second."""
import os, math, random
from tnft.brand import *
from tnft.draw import *
from tnft import straw as SW
from tnft.rig import Track, P, cstate
from tnft.engine import Scene, Episode
from tnft.timing import Narration

HERE = os.path.dirname(os.path.abspath(__file__))
CX = 540
POST = "I think parents should limit how much time their children spend on social media."
REPLY = "Keeping children away from technology is ridiculous. How will they survive in a digital world?"
Q = "Have you ever found yourself defending something you never actually said?"
QQ = "Am I challenging what this person actually said, or what I’ve imagined they meant?"

def shake(t, t0, amp=10, d=.35):
    k = ramp(t, t0, t0 + d)
    if k <= 0 or k >= 1: return 0, 0
    return amp * (1 - k) * math.sin(t * 90), amp * (1 - k) * math.cos(t * 77)

# ===================== 0. cold open: the accusation =====================
def s_open(c):
    t, d, A = c.t, c.d, c.A
    T = c.times(Q)
    f = F("serif", 68)
    lay = layout(Q, f, CX, 300, 880, 84, "center")
    highlight(d, rects(lay, 6, 10), ease(ramp(t, T[6], T[10] + .45)), 68, a=A)
    words(d, lay, f, t, A, wtimes=T)
    # Dan's line lands in the first frames: the hook
    k = EB(t, 0.0, .35)
    say(d, 330, 600 + 40 * (1 - k), "So you want to BAN technology?!", F("sansb", 58), A * min(1, t / .12 + .3),
        maxw=650, tail="right", accent={4: RED})
    sam = Track(dict(x=260, y=1950, s=1.32, turn=.45, lookx=1, seed=1, brow=1.2, mopen=.3, sad=.3), [
        (T[5] - .25, P("defend", talk=.7, brow=1, sad=.5, turn=.45, lookx=1), .4),
        (T[6], dict(shake=1, talk=0, mopen=.2), .3),
        (T[9], dict(shake=0), .3),
        (T[10] - .2, P("shrug", brow=1.3, sad=.8, mopen=.15, turn=.45, lookx=1, tilt=.08), .45)])
    dan = Track(dict(x=850, y=1950, s=1.32, seed=2, **P("point_l", angry=.9, talk=1, turn=-.45, lookx=-1)), [
        (T[3], dict(lf=-1.35), .18), (T[4], dict(lf=-1.6), .2),
        (T[6], dict(talk=0, angry=.4, smile=.15), .4),
        (T[8], P("explain_l", angry=.3, smile=.25, turn=-.45, lookx=-1), .45)])
    c.chars([("sam", cstate(sam, t)), ("dan", cstate(dan, t))])

def cam_open(c):
    k = ease(c.p)
    return 1.0 + .035 * k, 0, 0

# ===================== 1. series bumper =====================
def s_title(c):
    t, d, A = c.t, c.d, c.A
    T = c.times("there's a name for that")
    f = F("serifb", 98)
    lay = layout("There’s a Name \\n for That", F("serifb", 120), CX, 900, 1000, 130, "center"); f = F("serifb", 120)
    highlight(d, rects(lay, 2, 2), ease(ramp(t, T[2], T[2] + .35)), 120, a=A, pad=10)
    words(d, lay, f, t, A, wtimes=T[:2] + (T[2],) + T[3:])
    line_p(d, (CX - 60, 1090), (CX + 60, 1090), ease(ramp(t, T[-1], T[-1] + .3)), INK, A, 3)
    label(d, (CX, 1150), "episode 01 · the straw man", A * E(t, T[-1]), GREY, 24, "ms")

# ===================== 2. the expression =====================
def s_expr(c):
    t, d, A = c.t, c.d, c.A
    t0 = c.at("the expression")
    k = EB(t, t0 - .15, .55); oy = 70 * (1 - k)
    card(d, (70, 560 + oy, 1010, 1150 + oy), A * min(1, k * 2))
    x0 = 130
    label(d, (x0, 660 + oy), "English expression", A * E(t, t0 + .2), GREY, 24, bg=CARD)
    fh = F("serifb", 150)
    lay = layout("man of straw", fh, x0 - 4, 840 + oy, 900, 100)
    words(d, lay, fh, t, A, wtimes=c.times("man of straw"), bg=CARD, rise=16)
    line_p(d, (x0, 900 + oy), (950, 900 + oy), ease(ramp(t, c.at("dates"), c.at("dates") + .6)), LINE, A, 2, bg=CARD)
    fd_, fs = F("serifi", 60), F("serifb", 60)
    text(d, (x0, 1010 + oy), "first recorded", fd_, GREY, A * E(t, c.at("back")), bg=CARD)
    x2 = x0 + fd_.getlength("first recorded "); w2 = fs.getlength("early 1600s"); td = c.at("1600s") - .15
    highlight(d, [[x2, 1010 + oy, x2 + w2]], ease(ramp(t, td, td + .5)), 60, a=A * E(t, td), bg=CARD)
    text(d, (x2, 1010 + oy), "early 1600s", fs, INK, A * E(t, td), bg=CARD)

# ===================== 3. build it, knock it down =====================
def s_straw(c):
    t, d, A = c.t, c.d, c.A
    tb0, tb1 = c.at("imagine"), c.end_of("entirely of straw")
    tk, tv, tr = c.at("knock"), c.at("victorious"), c.at("real")
    sx, sy, sc = 720, 1400, 1.35
    SW.draw_straw(d, sx, sy, sc, -.12 * ease(ramp(t, tk + .08, tk + .5)), build=ease(ramp(t, tb0, tb1)), a=A,
                  squash=SW.fall_back(t, tk + .08, .55))
    label(d, (CX, 800), "an opponent made of straw", A * E(t, c.at("entirely") - .2) * (1 - E(t, tk, .3)), GREY, 24, "ms")
    # loose straws knocked off on impact
    r = random.Random(4)
    for j in range(16):
        p = ramp(t, tk + .1, tk + 1.0)
        if 0 < p < 1:
            ang = r.uniform(-2.6, -.4); v = r.uniform(250, 620)
            x = sx + math.cos(ang) * v * p; y = sy - 260 + math.sin(ang) * v * p + 900 * p * p
            l = r.uniform(18, 34); aa = ang * 3 + p * 8
            d.line([(x, y), (x + l * math.cos(aa), y + l * math.sin(aa))], fill=ink(r.choice(STRAW), A * (1 - p)), width=3)
    tally(d, t, A, [("Wins", "1", tv, INK), ("Real adversaries faced", "0", tr - .1, RED)], 110, 340, 820, 36)
    # the "victor"
    ke = E(t, c.at("you can") - .3, .5)
    dan = Track(dict(x=-300 + 500 * ke, y=1850, s=1.3, seed=2, turn=.35, lookx=1, smile=.2, angry=.3, **P("relaxed")), [
        (tk - .35, P("push_r", ru=1.9, rf=2.4, turn=.35, lookx=1, looky=-.3, angry=.6, mopen=.3), .3),
        (tv - .5, P("cheer", smile=.8, mopen=.5, turn=.2, lookx=.3), .45),
        (tr - .2, dict(smile=.4, mopen=0, lookx=1, turn=.35), .4)])
    st = cstate(dan, t); st["x"] = -300 + 500 * ke + math.sin(t) * 3
    c.chars([("dan", st)], a=ke)

def cam_straw(c):
    sx, sy = shake(c.t, c.at("knock") + .5, 12)
    return 1.0 + .05 * ease(c.p), sx, sy

# ===================== 4. Isaac Watts =====================
def s_watts(c):
    t, d, A = c.t, c.d, c.A
    k = EB(t, c.at("in seventeen") - .1, .6); oy = 80 * (1 - k); ba = A * min(1, k * 2)
    if ba > 0.01:
        bx0, by0, bx1, by1 = 300, 250 + oy, 780, 900 + oy
        d.rectangle((bx0 + 8, by0 + 12, bx1 + 8, by1 + 12), fill=ink((200, 190, 172), ba))
        d.rectangle((bx0, by0, bx1, by1), fill=ink(OX, ba))
        cream = (226, 214, 190)
        def cc(a): return mix(PAPER, mix(OX, cream, a), ba)
        d.rectangle((bx0 + 26, by0 + 26, bx1 - 26, by1 - 26), outline=cc(.55), width=2)
        d.rectangle((bx0 + 34, by0 + 34, bx1 - 34, by1 - 34), outline=cc(.3), width=1)
        mx = (bx0 + bx1) / 2
        d.text((mx, by0 + 260), "LOGICK", font=F("serifb", 96), fill=cc(1), anchor="ms")
        d.text((mx, by0 + 315), "or, the Right Use of Reason", font=F("serifi", 34), fill=cc(.9), anchor="ms")
        d.line([(mx - 60, by0 + 355), (mx + 60, by0 + 355)], fill=cc(.6), width=2)
        d.text((mx, by1 - 120), "ISAAC WATTS", font=F("monom", 26), fill=cc(.85), anchor="ms")
        d.text((mx, by1 - 76), "1724", font=F("serif", 36), fill=cc(.85), anchor="ms")
    tdist = c.at("distorting")
    a1 = A * (1 - E(t, tdist - .5, .35))
    text(d, (CX, 1130), "1724", F("serifb", 160), INK, a1 * E(t, c.at("seventeen") - .1), "ms")
    text(d, (CX, 1200), "Isaac Watts", F("serif", 72), INK, a1 * E(t, c.at("isaac") - .1), "ms")
    label(d, (CX, 1262), "philosopher · a book on logic", a1 * E(t, c.at("philosopher")), GREY, 24, "ms")
    a2 = A * E(t, tdist - .2, .35)
    if a2 > .01:
        f = F("serif", 64)
        ta = c.at("argument")
        text(d, (CX, 1040), "an opponent’s argument", f, INK, a2 * E(t, c.at("opponent's") - .25), "ms")
        # the argument is pulled apart and re-made as something flimsier
        p = ease(ramp(t, ta, c.at("defeat") + .1))
        if t > ta - .05:
            scramble(c.img, CX, 1160 + 60 * ease(p), "an opponent’s argument", "easier to defeat", F("serif", 64), p,
                     col1=INK, col2=RED, chaos=1.0, a=a2)
        td = c.at("defeat")
        sb = ease(ramp(t, c.at("easier") - .3, td + .2))
        SW.draw_straw(d, CX - 20, 1470, .5, SW.fall(t, td + .25, .6), build=sb, a=a2)
        label(d, (CX, 1060 + 25), "distorted", a2 * E(t, tdist) * (1 - E(t, ta, .3)), GREY, 20, "ms")

def cam_watts(c):
    k = ease(ramp(c.t, c.at("distorting") - .3, c.at("distorting") + .8))
    return 1.0 + .03 * ease(c.p) + .03 * k, 0, -90 * k

# ===================== 5. 400 years: a vertical timeline =====================
PH = (590, 1000, 890, 1460)
def s_years(c):
    t, d, A = c.t, c.d, c.A
    t0, tl = c.at("four hundred"), c.at("later")
    n = int(round(400 * eout(ramp(t, t0, tl + .3))))
    ca = A * E(t, t0 - .15)
    text(d, (CX, 420), f"{n}", F("serifb", 190), INK, ca, "ms")
    text(d, (CX, 500), "years later", F("serifi", 70), INK, ca, "ms")
    X, Y0, Y1 = 230, 620, 1420
    p = einout(ramp(t, t0, tl + .25))
    line_p(d, (X, Y0), (X, Y1), p, INK, A, 4)
    for yr, lab, sub in ((1600, "early 1600s", "man of straw"), (1724, "1724", "Isaac Watts"), (2026, "today", "")):
        y = Y0 + (yr - 1600) / 426 * (Y1 - Y0)
        a = A * E(t, t0 + (y - Y0) / (Y1 - Y0) * (tl + .25 - t0) - .1)
        line_p(d, (X - 20, y), (X + 20, y), a > .01, INK, a, 4)
        label(d, (X + 44, y + 9), lab, a, INK, 26)
        if sub: text(d, (X + 44, y + 52), sub, F("serifi", 40), GREY, a)
    ts = c.at("social") - .35
    pa = A * E(t, ts, .45); oy = 50 * (1 - EB(t, ts, .5))
    if pa > .01:
        phone_ui(d, PH, pa, oy)
        dashed(d, [(X + 30, Y1), (PH[0] - 12, Y1 - 40 + oy)], GREY, pa, 3, 6, 6)

def cam_years(c):
    k = einout(ramp(c.t, c.s1 - .75, c.s1 + .05))
    z = 1 + 2.0 * k
    pc = ((PH[0] + PH[2]) / 2 - 540, (PH[1] + PH[3]) / 2 - 960)
    return z + .02 * ease(c.p), -pc[0] * z * k, -pc[1] * z * k

# ===================== 6. the post and the reply =====================
def s_feed(c):
    t, d, A = c.t, c.d, c.A
    tI = c.at("imagine someone"); tP = c.times(POST); tB = c.at("someone replies")
    tR = c.times("keeping children away from technology is ridiculous how will they survive in a digital world")
    kB = einout(ramp(t, tB - .2, tB + .6)); ka = EB(t, tI - .1, .5)
    label(d, (80, 300 - 300 * kB), "posted on instagram", A * E(t, c.at("instagram") - .2) * (1 - kB), GREY, 24)
    ay = 340 + 60 * (1 - ka) - 110 * kB
    y1, lay = post(d, 60, ay, 1000, "@sam.writes", "· 2h", POST, F("sans", 54), 72, t, A * min(1, ka * 2) * (1 - .25 * kB), tP, likes="12")
    text(d, (960, ay + 75), "posted", F("monom", 24), GREEN, A * E(t, tP[-1] + .2) * (1 - kB), "rs", bg=CARD)
    kb = EB(t, tB - .1, .5)
    n = int(round(487 * eout(ramp(t, tR[-1] + .1, tR[-1] + 1.2))))
    post(d, 60, y1 + 40 + 80 * (1 - kb), 1000, "@techdad_77", "· 1h", REPLY, F("sans", 52), 68, t, A * min(1, kb * 2) * (tB - .15 < t), tR,
         likes=f"{n}", likec=mix(GREY, RED, ramp(t, tR[-1], tR[-1] + .4)), avatar=(170, 182, 176))
    sam = Track(dict(x=540, y=1960, s=1.45, seed=1, **P("phone2")), [
        (tP[0] - .2, dict(typing=1.0), .3), (tP[-1] + .2, dict(typing=0, smile=.5, nod=0, looky=.3), .5)])
    dan = Track(dict(x=540, y=1960, s=1.45, seed=2, angry=.3, **P("phone2")), [
        (tB + .2, dict(angry=.9, smile=-.3), .35), (tR[0] - .1, dict(typing=1.7, angry=1.0), .3),
        (tR[-1] + .2, dict(typing=0, looky=.1, smile=.3, angry=.5), .4)])
    ss = cstate(sam, t); ss["x"] -= 900 * kB; ss["y"] += 80 * (1 - ka)
    ds = cstate(dan, t); ds["x"] += 900 * (1 - kB)
    c.chars([("sam", ss), ("dan", ds)])

def cam_feed(c):
    return 1.0 + .025 * ease(c.p), 0, 0

# ===================== 7. watch the distortion happen =====================
def s_distort(c):
    t, d, A = c.t, c.d, c.A
    tn, tban = c.at("nobody suggested"), c.at("banning")
    to, tl = c.at("the original"), c.at("limiting")
    pA = ease(ramp(t, tl - .1, c.at("time") + .2))
    morph = ease(ramp(t, tn + .1, tban + .45))
    redp = ease(ramp(t, tban + .3, tban + .8))
    y1, la = post(d, 60, 260, 1000, "@sam.writes", "· 2h", POST, F("sans", 50), 66, t, A, likes=None,
                  marks=[(4, 7, "hl", max(pA, .999 * (morph > 0) * min(1, ramp(t, tn - .3, tn + .1))))])
    dimR = 1 - .45 * E(t, to - .1, .5)
    y2, lb = post(d, 60, 1010, 1000, "@techdad_77", "· 1h", REPLY, F("sans", 48), 64, t, A * dimR, likes=None,
                  marks=[(0, 4, "redhl", redp)])
    # the phrase lifts out of the original, travels, and turns into something else
    if 0 < morph < 1 or (morph >= 1 and redp < 1):
        r0 = rects(la, 4, 7)[0]; r1 = rects(lb, 0, 4)
        sx0 = (r0[0] + r0[2]) / 2; sy0 = r0[1]
        sx1 = (r1[0][0] + r1[-1][2]) / 2; sy1 = r1[0][1] + (r1[-1][1] - r1[0][1]) / 2
        mx = sx0 + (sx1 - sx0) * morph; my = sy0 + (sy1 - sy0) * morph - 120 * math.sin(math.pi * morph)
        scramble(c.img, mx, my, "limit how much time", "away from technology", F("sansb", 50), morph, col1=INK, col2=RED,
                 chaos=.8, a=A * (1 - ramp(t, tban + .45, tban + .8)))
    ne = EB(t, tban + .55, .4)
    if ne > 0:
        f2 = F("sansb", int(190 * ne)); text(d, (CX, (y1 + 1010) / 2 + 55), "≠", f2, RED, A * min(1, ne * 2) * dimR, "ms")
    la_ = A * E(t, tban + .5) * dimR
    label(d, (CX, y2 + 60), "nobody said this", la_, RED, 26, "ms")
    stA = A * E(t, tl)
    label(d, (CX, y1 + 60), "the actual argument", stA, GREEN, 26, "ms")

# ===================== 8. a restriction becomes a ban; the crowd fights a straw man =====================
def s_ban(c):
    t, d, A = c.t, c.d, c.A
    tr, tb, ts_, tdb, tno = c.at("restriction"), c.at("ban"), c.at("suddenly"), c.at("debating"), c.at("nobody had")
    f = F("serif", 96)
    lay = layout("a restriction", f, CX, 420, 1000, 100, "center")
    words(d, lay, f, t, A, wtimes=c.times("a restriction"))
    strike(d, rects(lay, 0, 1), ease(ramp(t, tb - .1, tb + .2)), 96, a=A)
    stamp(d, CX + 40, 560, "BAN", t, tb - .05, RED, 130)
    label(d, (CX, 720), "the debate now", A * E(t, tdb - .2), RED, 26, "ms")
    fi = F("serifi", 66)
    l2 = layout("Something nobody proposed.", fi, CX, 810, 950, 70, "center")
    tt = c.times("something nobody had proposed")
    words(d, l2, fi, t, A, wtimes=[tt[0], tt[1], tt[3]])
    # the distorted claim becomes a straw man — and that's what everyone argues with
    kb = ease(ramp(t, ts_ - .2, ts_ + .9))
    SW.draw_straw(d, CX - 20, 1500, 1.05, SW.wobble(t, tdb + .2, .06, 1.6), build=kb, a=A)
    SW.placard(d, CX - 20, 1500, 1.05, "BAN ALL TECH", A * E(t, ts_ + .6), SW.wobble(t, tdb + .2, .06, 1.6))
    crowd = [("c1", 60, 1, P("point_r", ru=1.6, rf=1.85, turn=.45, lookx=1, looky=-.4, talk=.9, angry=.7)),
             ("c5", 1020, -1, P("explain_l", turn=-.45, lookx=-1, looky=-.4, talk=.8, angry=.6))]
    items = []
    for i, (w, x, sd, pose) in enumerate(crowd):
        k = E(t, ts_ - .1 + i * .15, .55)
        tr_ = Track(dict(x=x, y=1900, s=1.05, seed=3 + i, **P("phone1")), [(ts_ + .3 + i * .25, pose, .4),
                     (tdb + .6 + i * .3, dict(lf=pose["lf"] + .15 * sd, rf=pose["rf"] - .15 * sd), .25)])
        st = cstate(tr_, t); st["y"] += 360 * (1 - k); items.append((w, st))
    c.chars(items)
    for (bx, by, w, t0, fl) in ((250, 1150, 200, ts_ + .7, False), (820, 1090, 210, ts_ + 1.0, True), (300, 1010, 160, tdb + .5, False)):
        k = E(t, t0, .3); bubble(d, bx, by + 10 * (1 - k), w, A * k, fl)

def cam_ban(c):
    sx, sy = shake(c.t, c.at("ban") - .05, 9, .3)
    return 1.0 + .04 * ease(c.p), sx, sy

# ===================== 9. definition =====================
def s_def(c):
    t, d, A = c.t, c.d, c.A
    ts = c.at("strawman")
    f = F("serifb", 112)
    lay = layout("The straw man \\n fallacy", f, CX, 360, 1000, 112, "center")
    words(d, lay, f, t, A, wtimes=[c.at("the strawman"), ts, ts + .15, c.at("fallacy")])
    line_p(d, (CX - 200, 515), (CX + 200, 515), ease(ramp(t, c.at("fallacy") + .3, c.at("fallacy") + .9)), INK, A, 3)
    ta = c.at("actual")
    k = EB(t, ta - .35, .5); a = A * min(1, k * 2); oy = 40 * (1 - k)
    card(d, (80, 590 + oy, 1000, 890 + oy), a)
    label(d, (130, 660 + oy), "their actual argument", a, GREEN, 24, bg=CARD)
    lq = layout("“Parents should limit how much time kids spend on social media.”", F("serif", 52), 130, 740 + oy, 830, 62)
    words(d, lq, F("serif", 52), t, a, bg=CARD)
    tw = c.at("with")
    arrow(d, (CX, 915), (CX, 1000), ease(ramp(t, tw - .2, tw + .3)), GREY, A, 3)
    label(d, (CX + 30, 968), "replaced with", A * E(t, tw - .2), GREY, 22)
    tv = c.at("distorted"); tat = c.at("attack")
    SW.draw_straw(d, 380, 1450, .95, SW.wobble(t, tat + .05, .14), build=ease(ramp(t, tv - .4, tv + .8)), a=A)
    text(d, (560, 1230), "a distorted", F("serifi", 58), INK, A * E(t, tv), "ls")
    text(d, (560, 1292), "version", F("serifi", 58), INK, A * E(t, tv + .2), "ls")
    te = c.at("easier")
    fe = F("monom", 26); w = fe.getlength("EASIER TO ATTACK") + 2 * 15
    if A * E(t, te) > .01:
        highlight(d, [[568, 1358, 560 + w - 8]], ease(ramp(t, te, te + .5)), 30, a=A)
    label(d, (560, 1358), "easier to attack", A * E(t, te), INK, 26)

def cam_def(c):
    sx, sy = shake(c.t, c.at("attack") + .05, 7, .3)
    return 1.0 + .03 * ease(c.p), sx, sy

# ===================== 10. deliberate vs misunderstanding =====================
def s_why(c):
    t, d, A = c.t, c.d, c.A
    td, t2, tm = c.at("deliberate"), c.at("sometimes it's simply"), c.at("misunderstanding")
    f = F("serif", 66)
    dim = A * (1 - .5 * E(t, t2 - .1))
    l1 = layout("Sometimes it’s deliberate.", f, CX, 330, 960, 76, "center")
    highlight(d, rects(l1, 2, 2), ease(ramp(t, td, td + .5)), 66, a=dim)
    words(d, l1, f, t, dim, wtimes=c.times("sometimes it's deliberate"))
    l2 = layout("Sometimes it’s simply a misunderstanding.", f, CX, 430, 960, 76, "center")
    highlight(d, rects(l2, 4, 4), ease(ramp(t, tm, tm + .6)), 66, a=A)
    words(d, l2, f, t, A, wtimes=c.times("sometimes it's simply a misunderstanding"))
    SY, DY, R = 740, 1320, 150
    sam = cstate(Track(dict(x=CX, y=SY + 225, s=.66, seed=1, **P("phone1")), [(tm, dict(sad=.6, brow=1, looky=0, nod=0), .4)]), t)
    dan = cstate(Track(dict(x=CX, y=DY + 225, s=.66, seed=2, **P("phone1")), [
        (td - .2, dict(smile=.45, angry=.6, looky=0, nod=0), .4), (t2, dict(smile=0, angry=0, brow=1.2, sad=.5, looky=.2), .4)]), t)
    pa = E(c.t, c.s0 + .1, .5)
    c.chars_mid([("sam", sam)], pa, clip=(CX, SY, R), box=(CX - R - 5, SY - R - 5, CX + R + 5, SY + R + 5))
    c.chars_mid([("dan", dan)], pa, clip=(CX, DY, R), box=(CX - R - 5, DY - R - 5, CX + R + 5, DY + R + 5))
    label(d, (CX + R + 20, SY - 40), "what", A * pa, INK, 24); label(d, (CX + R + 20, SY), "was said", A * pa, INK, 24)
    label(d, (CX + R + 20, DY - 40), "what", A * pa, RED, 24); label(d, (CX + R + 20, DY), "was heard", A * pa, RED, 24)
    y0, y1 = SY + R + 12, DY - R - 12
    if t < t2 - .05:
        bend = 130 * EB(t, td, .45)
        col = mix(INK, RED, ramp(t, td, td + .3))
        dashed(d, [(CX, y0), (CX - bend, (y0 + y1) / 2), (CX, y1)], col, A * (1 - E(t, t2 - .35, .3)), 4, 10000, 1,
               p=ease(ramp(t, c.s0 + .2, td + .1)))
    else:
        pts = [(CX + 34 * math.sin(i * 1.25 + t * 3), y0 + i * (y1 - y0) / 24) for i in range(25)]
        dashed(d, pts, INK, A, 3, 12, 9, p=ease(ramp(t, t2, tm + .5)))

# ===================== 11. ask yourself =====================
def s_ask(c):
    t, d, A = c.t, c.d, c.A
    T = c.times("am i challenging what this person actually said or what i've imagined they meant")
    ta = c.at("ask yourself")
    label(d, (CX, 300), "ask yourself", A * E(t, ta), GREY, 26, "ms")
    f = F("serif", 70)
    lay = layout(QQ, f, CX, 430, 840, 86, "center")
    highlight(d, rects(lay, 6, 7), ease(ramp(t, T[6], T[7] + .35)), 70, a=A)
    words(d, lay, f, t, A, wtimes=T)
    underline(d, rects(lay, 10, 13), ease(ramp(t, T[11], T[13] + .4)), RED, A, 16)
    sam = Track(dict(x=270, y=1950, s=1.3, seed=1, **P("defend", brow=.9, sad=.4, turn=.45, lookx=1)), [
        (ta, P("relaxed", brow=.7, sad=.3, turn=.45, lookx=1), .6),
        (T[12], dict(smile=.5, brow=.5, sad=0, nodding=.5), .5)])
    dan = Track(dict(x=840, y=1950, s=1.3, seed=2, **P("point_l", angry=.7, talk=.8, turn=-.45, lookx=-1)), [
        (ta - .2, P("chin", talk=0, angry=0, brow=1.0, turn=-.15, lookx=-.2, looky=-.4), .55),
        (T[6], dict(lookx=-1, turn=-.45, looky=0), .4),
        (T[9], dict(sad=.35, brow=.6), .4),
        (T[11], P("offer_l", turn=-.45, lookx=-1, brow=.4, smile=.45, sad=0), .55)])
    c.chars([("sam", cstate(sam, t)), ("dan", cstate(dan, t))])

def cam_ask(c):
    k = ease(c.p)
    return 1.0 + .04 * k, 0, 0

# ===================== 12. no victory =====================
def s_end(c):
    t, d, A = c.t, c.d, c.A
    T = c.times("because defeating an argument nobody made isn't much of a victory")
    f = F("serifi", 70)
    lay = layout("Defeating an argument nobody made isn’t much of a victory.", f, CX, 360, 800, 86, "center")
    highlight(d, rects(lay, 5, 9), ease(ramp(t, T[6], T[-1] + .4)), 70, a=A)
    words(d, lay, f, t, A, wtimes=list(T[1:]))
    SW.draw_straw(d, CX - 20, 1440, 1.25, -.1 * ease(ramp(t, T[1] + .1, T[1] + .5)), a=A * E(t, c.s0, .4), squash=SW.fall_back(t, T[1] + .1, .55))
    tally(d, t, A, [("Wins", "1", T[5], INK), ("Real arguments defeated", "0", T[8], RED)], 110, 760, 820, 36)

def cam_end(c):
    sx, sy = shake(c.t, c.at("defeating") + .5, 8, .3)
    return 1.0 + .025 * ease(c.p), sx, sy

# ===================== 13. end card =====================
def s_card(c):
    t, d, A = c.t, c.d, c.A
    t0 = c.s0
    f = F("serifb", 98)
    f = F("serifb", 120)
    lay = layout("There’s a Name \\n for That", f, CX, 900, 1000, 130, "center")
    highlight(d, rects(lay, 2, 2), ease(ramp(t, t0 + .25, t0 + .7)), 120, a=A, pad=10)
    words(d, lay, f, t, A * E(t, t0, .4))
    label(d, (CX, 1150), "01 · the straw man", A * E(t, t0 + .4), GREY, 24, "ms")
    SW.draw_straw(d, CX - 80, 1380, .45, 1.3, a=A * E(t, t0 + .5) * .9)

# ===================== sound =====================
def cues(ep):
    n = ep.narr; at = n.at
    c = [(0.0, "pop", 2), (0.02, "whoosh", -6)]
    c += [(at("there's a name") - .25, "whoosh"), (at("name", 4) + .05, "tick", -4)]
    c += [(at("the expression") - .2, "paper")]
    c += [(at("imagine an"), "rustle", -2), (at("entirely") , "rustle", -4), (at("knock") + .05, "rustle", -2), (at("knock") + .5, "thud", 2),
          (at("victorious") - .3, "pop", -8)]
    c += [(at("in seventeen") - .15, "paper"), (at("argument", 27), "glitch", -2), (at("defeat") + .7, "thud", -6)]
    c += [(at("four hundred") - .1, "tick", -6), (at("later") - .1, "tick", -6), (at("social", 30) - .3, "pop", -6),
          (at("imagine someone") - .5, "whoosh", -2)]
    from tnft import audio as au
    tP = n.times(POST, 36); tR = n.times("keeping children away from technology is ridiculous", 42)
    c += [(tP[0], au.typing(tP[-1] - tP[0] + .3, 10), -4), (tP[-1] + .4, "pop", -6)]
    c += [(at("someone replies") - .2, "whoosh", -6), (tR[0], au.typing(at("world", 47) - tR[0] + .2, 14, hard=True), -2)]
    for k in range(10): c.append((at("world", 47) + .25 + k * .09, "tick", -10))
    c += [(at("nobody suggested") + .1, "glitch", -4), (at("banning") + .4, "pop", -8), (at("limiting") - .1, "tick", -4)]
    c += [(at("ban", 55) - .05, "stamp", 2), (at("suddenly") - .2, "rustle", -4), (at("suddenly") - .1, "murmur", -4)]
    c += [(at("that's the strawman") - .1, "chime", -8), (at("attack") + .05, "thud", -2)]
    c += [(at("deliberate") , "bend", -2), (at("misunderstanding") - .2, "bend", -6)]
    c += [(at("ask yourself") - .1, "tick", -6), (at("meant") + .1, "chime", -10)]
    c += [(at("defeating") + .1, "rustle", -4), (at("defeating") + .5, "thud", 0)]
    c += [(ep.bounds[-1][0] + .05, "chime", -4)]
    return c

# ===================== episode =====================
def build(fmt="vertical"):
    narr = Narration(os.path.join(HERE, "words.json"), os.path.join(HERE, "narration.mp3"))
    sc = [
        Scene("cold open", 0, s_open, cam_open, tin="cut", tout="lift"),
        Scene("series title", "there's a name", s_title, tin="rise", tout="fade", lead=.2),
        Scene("the expression", "the expression", s_expr, tin="fade", tout="fade", lead=.35),
        Scene("straw build", "imagine an opponent", s_straw, cam_straw, tin="fade", tout="lift"),
        Scene("isaac watts", "in seventeen", s_watts, cam_watts, tin="rise", tout="fade"),
        Scene("400 years", "four hundred", s_years, cam_years, tin="fade", tout="cut", lead=.25),
        Scene("the post", "imagine someone", s_feed, cam_feed, tin="zoom", tout="fade", lead=.35),
        Scene("distortion", "but nobody", s_distort, tin="fade", tout="lift", lead=.3),
        Scene("restriction to ban", "a restriction", s_ban, cam_ban, tin="rise", tout="fade", lead=.3),
        Scene("definition", "that's the strawman", s_def, cam_def, tin="fade", tout="lift"),
        Scene("why", "sometimes it's deliberate", s_why, tin="rise", tout="fade"),
        Scene("ask yourself", "so the next time", s_ask, cam_ask, tin="fade", tout="fade"),
        Scene("no victory", "because defeating", s_end, cam_end, tin="fade", tout="fade", lead=.25),
        Scene("end card", narr.end - .2, s_card, tin="fade", tout="fade"),
    ]
    return Episode("The Straw Man", 1, narr, sc, fmt=fmt, tail=2.8, cues=cues, music=dict(music_db=-25, duck_db=-8, sfx_db=-13))
