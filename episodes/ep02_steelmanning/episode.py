"""There's a Name for That — Episode 02: Steelmanning.
Every timing is a word in the narration (c.at / c.times). Visual metaphor: the steel man (tnft.steel),
the straw man's counterpart from episode 01."""
import os, math, random
from tnft.brand import *
from tnft.draw import *
from tnft import straw as SW
from tnft import steel as ST
from tnft.rig import Track, P, cstate
from tnft.engine import Scene, Episode
from tnft.timing import Narration

HERE = os.path.dirname(os.path.abspath(__file__))
CX = 540
Q = "What if the best way to win an argument was to make your opponent's argument stronger?"
POST = "Working from home is bad for businesses."
REPLY = "So you think everyone should be chained to a desk five days a week?"
STRONG = "Remote working can make collaboration, mentoring and training new employees more difficult."

def shake(t, t0, amp=10, d=.35):
    k = ramp(t, t0, t0 + d)
    if k <= 0 or k >= 1: return 0, 0
    return amp * (1 - k) * math.sin(t * 90), amp * (1 - k) * math.cos(t * 77)

def push_cam(c, amt=.035):
    return 1.0 + amt * ease(c.p), 0, 0

def part_times(t0, t1):
    """When each steel part lands for a linear build t0→t1 (for sound cues)."""
    n = len(ST.PARTS); return [t0 + (i * .85 / n + .6 / n) * (t1 - t0) for i in range(n)]

# ===================== 0. cold open: someone reinforces the straw man =====================
def open_build(c):
    T = c.times(Q); return T[13] - .1, T[15] + .9

def s_open(c):
    t, d, A = c.t, c.d, c.A
    T = c.times(Q)
    f = F("serif", 68)
    lay = layout(Q, f, CX, 300, 880, 84, "center")
    highlight(d, rects(lay, 15, 15), ease(ramp(t, T[15], T[15] + .4)), 68, a=A)
    words(d, lay, f, t, A, wtimes=T)
    b0, b1 = open_build(c)
    k = ease(ramp(t, b0, b1))
    SW.draw_straw(d, 600, 1430, 1.2, a=A * (1 - ease(ramp(t, b0 + .3, b1 - .2))))
    ST.draw_steel(c.img, 600, 1430, 1.2, build=k, a=A, shine=ramp(t, b1 - .1, b1 + .9))
    dan = Track(dict(x=150, y=1850, s=1.3, seed=2, **P("relaxed", turn=.4, lookx=1, angry=.5, smile=.2)), [
        (T[5] - .2, P("push_r", ru=1.6, rf=1.9, turn=.4, lookx=1, angry=.7, mopen=.2), .4),
        (T[13], P("relaxed", turn=.4, lookx=1, brow=1.3, mopen=.45, angry=0), .45),
        (T[15] + .6, dict(lookx=.6, tilt=-.06, brow=1.1, mopen=.2), .4)])
    sam = Track(dict(x=1240, y=1880, s=1.3, seed=1, **P("relaxed", turn=-.4, lookx=-1, smile=.3)), [
        (T[9] - .3, dict(x=960), .5),
        (T[11], P("offer_l", turn=-.4, lookx=-1, smile=.45, brow=.5), .4)])
    c.chars([("dan", cstate(dan, t)), ("sam", cstate(sam, t))])

# ===================== 1. counterintuitive =====================
def s_counter(c):
    t, d, A = c.t, c.d, c.A
    T = c.times("it sounds counterintuitive")
    label(d, (CX, 760), "there's a name for that · episode 02", A * E(t, c.s0 + .1), GREY, 22, "ms")
    f = F("serifi", 96)
    lay = layout("It sounds \\n counterintuitive.", f, CX, 930, 1000, 110, "center")
    highlight(d, rects(lay, 2, 2), ease(ramp(t, T[2] + .2, T[2] + .8)), 96, a=A)
    words(d, lay, f, t, A, wtimes=T)

# ===================== 2. the term: steel man =====================
def s_term(c):
    t, d, A = c.t, c.d, c.A
    t0 = c.at("in 2011")
    k = EB(t, t0 - .1, .55); oy = 70 * (1 - k)
    card(d, (70, 330 + oy, 1010, 960 + oy), A * min(1, k * 2))
    x0 = 130
    label(d, (x0, 430 + oy), "English expression", A * E(t, t0 + .1), GREY, 24, bg=CARD)
    fy = F("serifb", 60); text(d, (950, 440 + oy), "2011", fy, INK, A * E(t, c.at("2011") - .1), "rs", bg=CARD)
    fh = F("serifb", 150)
    lay = layout("steel man", fh, x0 - 4, 610 + oy, 900, 100)
    words(d, lay, fh, t, A, wtimes=c.times("steel man"), bg=CARD, rise=16)
    end = lay[-1]["x"] + lay[-1]["wl"]
    text(d, (end + 22, 610 + oy), "n.", F("serifi", 50), GREY, A * E(t, c.at("appeared")), bg=CARD)
    line_p(d, (x0, 670 + oy), (950, 670 + oy), ease(ramp(t, c.at("appeared"), c.at("appeared") + .6)), LINE, A, 2, bg=CARD)
    fi, fb = F("serifi", 54), F("serifb", 54)
    text(d, (x0, 770 + oy), "first discussed on", fi, GREY, A * E(t, c.at("online") - .1), bg=CARD)
    tl = c.at("less wrong")
    x2 = x0 + fi.getlength("first discussed on ")
    highlight(d, [[x2, 770 + oy, x2 + fb.getlength("LessWrong")]], ease(ramp(t, tl, tl + .5)), 54, a=A * E(t, tl), bg=CARD)
    text(d, (x2, 770 + oy), "LessWrong", fb, INK, A * E(t, tl - .05), bg=CARD)
    text(d, (x0, 860 + oy), "a philosophy community", fi, GREY, A * E(t, tl + .2), bg=CARD)
    # the deliberate opposite
    to, ts = c.at("deliberate"), c.at("straw man")
    SW.draw_straw(d, 300, 1400, .78, build=ease(ramp(t, ts - .4, ts + .6)), a=A)
    ST.draw_steel(c.img, 780, 1400, .78, build=ease(ramp(t, to - .2, to + .9)), a=A)
    label(d, (300, 1455), "straw man", A * E(t, ts), INK, 24, "ms")
    label(d, (780, 1455), "steel man", A * E(t, to + .4), INK, 24, "ms")
    arrow(d, (460, 1180), (620, 1180), ease(ramp(t, c.at("opposite"), c.at("opposite") + .4)), RED, A, 4)
    arrow(d, (620, 1180), (460, 1180), ease(ramp(t, c.at("opposite") + .1, c.at("opposite") + .5)), RED, A, 4)
    label(d, (CX, 1130), "opposites", A * E(t, c.at("opposite")), RED, 22, "ms")

# ===================== 3. much older: rewind =====================
def s_older(c):
    t, d, A = c.t, c.d, c.A
    T = c.times("but the thinking behind it is much older")
    k = einout(ramp(t, T[1], T[-1] + .3))
    yr = int(round(2011 - 52 * k))
    text(d, (CX, 1000), str(yr), F("serifb", 230), INK, A, "ms")
    f = F("serifi", 66)
    lay = layout("But the thinking behind it is much older.", f, CX, 640, 860, 78, "center")
    words(d, lay, f, t, A, wtimes=T)
    highlight(d, rects(lay, 6, 7), ease(ramp(t, T[6], T[7] + .4)), 66, a=A)
    label(d, (CX, 1090), "rewind", A * (1 - k) * E(t, T[1]), GREY, 22, "ms")

# ===================== 4. the principle of charity =====================
def s_charity(c):
    t, d, A = c.t, c.d, c.A
    a1 = E(t, c.at("1959") - .1)
    text(d, (CX, 380), "1959", F("serifb", 130), INK, A * a1, "ms")
    text(d, (CX, 460), "Neil Wilson", F("serif", 64), INK, A * E(t, c.at("neil") - .1), "ms")
    label(d, (CX, 512), "philosopher", A * E(t, c.at("philosopher")), GREY, 22, "ms")
    tp = c.at("principle")
    k = EB(t, tp - .5, .5); oy = 60 * (1 - k); a = A * min(1, k * 2)
    card(d, (70, 590 + oy, 1010, 1080 + oy), a)
    label(d, (130, 670 + oy), "a concept", a, GREY, 24, bg=CARD)
    words(d, layout("the principle of charity", F("serifb", 74), 128, 770 + oy, 860, 80), F("serifb", 74), t, a,
          wtimes=c.times("the principle of charity"), bg=CARD)
    D = "Interpreting another person’s words in a reasonable and charitable way."
    lay = layout(D, F("serif", 54), 130, 880 + oy, 830, 66)
    Tw = c.times("interpreting another person's words in a reasonable and charitable way")
    highlight(d, rects(lay, 6, 6), ease(ramp(t, Tw[6], Tw[6] + .5)), 54, a=a, bg=CARD)
    highlight(d, rects(lay, 8, 8), ease(ramp(t, Tw[8], Tw[8] + .5)), 54, a=a, bg=CARD)
    words(d, lay, F("serif", 54), t, a, wtimes=Tw, bg=CARD)
    # listening charitably
    ti = c.at("interpreting")
    kk = E(t, ti - .6, .6)
    dan = Track(dict(x=840, y=1960, s=1.15, seed=2, **P("explain_l", turn=-.4, lookx=-1, talk=.8)), [(Tw[-1], dict(talk=0, smile=.35), .4)])
    sam = Track(dict(x=250, y=1960, s=1.15, seed=1, **P("relaxed", turn=.4, lookx=1, brow=.5, smile=.15)), [
        (Tw[6], dict(nodding=.7, smile=.4), .4), (Tw[-1] + .2, dict(nodding=0), .3)])
    ds, ss = cstate(dan, t), cstate(sam, t); ds["y"] += 300 * (1 - kk); ss["y"] += 300 * (1 - kk)
    c.chars([("sam", ss), ("dan", ds)])
    bubble(d, 760, 1300, 220, A * E(t, ti - .2, .3), flip=True)

# ===================== 5. weakest vs strongest version =====================
def s_further(c):
    t, d, A = c.t, c.d, c.A
    ts = c.at("steelmanning")
    f = F("serifb", 116)
    words(d, layout("Steelmanning", f, CX, 390, 1000, 100, "center"), f, t, A, wtimes=[ts])
    label(d, (CX, 460), "takes it further", A * E(t, c.at("further") - .2), GREY, 24, "ms")
    fi = F("serifi", 56)
    l1 = layout("Not the weakest version of an argument…", fi, CX, 620, 880, 68, "center")
    l2 = layout("…but its strongest.", fi, CX, 760, 880, 68, "center")
    tw, tst = c.at("weakest"), c.at("strongest")
    words(d, l1, fi, t, A * (1 - .5 * E(t, tst - .2)), wtimes=[c.at("instead"), c.at("attacking"), tw] + list(c.times("version of an argument")))
    highlight(d, rects(l2, 2, 2), ease(ramp(t, tst, tst + .5)), 56, a=A)
    words(d, l2, fi, t, A, wtimes=[c.at("you engage")] + [c.at("its")] + [tst])
    # the spectrum
    Y = 1360; X0, X1 = 200, 880
    line_p(d, (X0, Y), (X1, Y), ease(ramp(t, ts, ts + .8)), INK, A, 4)
    SW.draw_straw(d, 270, 1270, .95, SW.wobble(t, c.at("attacking") + .1, .1), a=A * E(t, ts + .3))
    ST.draw_steel(c.img, 810, 1270, .95, a=A * E(t, ts + .5), shine=ramp(t, tst + .1, tst + 1.1))
    label(d, (270, 1425), "weakest", A * E(t, tw - .1), RED, 24, "ms")
    label(d, (810, 1425), "strongest", A * E(t, tst - .1), GREEN, 24, "ms")
    mp = einout(ramp(t, c.at("you engage") - .2, tst + .1))
    mx = X0 + (X1 - X0) * mp; col = mix(RED, GREEN, mp)
    ma = A * E(t, c.at("attacking") - .2)
    if ma > .01:
        d.ellipse((mx - 18, Y - 18, mx + 18, Y + 18), fill=ink(col, ma), outline=ink(INK, ma), width=3)

def cam_further(c): return push_cam(c, .03)

# ===================== 6. the post =====================
def s_post(c):
    t, d, A = c.t, c.d, c.A
    tI = c.at("imagine someone"); tP = c.times(POST)
    ka = EB(t, tI - .1, .5)
    label(d, (80, 330), "posted on x", A * E(t, c.at("x", c.s0) - .2), GREY, 24)
    post(d, 60, 380 + 60 * (1 - ka), 1000, "@dan.ops", "· 3h", POST, F("sans", 62), 80, t, A * min(1, ka * 2), tP, likes="1.2K")
    dan = Track(dict(x=540, y=1960, s=1.45, seed=2, **P("phone2", angry=.3)), [
        (tP[0] - .2, dict(typing=1.2), .3), (tP[-1] + .3, dict(typing=0, looky=-.2, nod=0, smile=.35, angry=.1), .5)])
    ds = cstate(dan, t); ds["y"] += 80 * (1 - ka)
    c.chars([("dan", ds)])

# ===================== 7. the easy response =====================
def s_easy(c):
    t, d, A = c.t, c.d, c.A
    te = c.at("the easy"); tR = c.times("so you think everyone should be chained to a desk five days a week")
    y1, _ = post(d, 60, 240, 1000, "@dan.ops", "· 3h", POST, F("sans", 50), 66, t, A * .9, likes=None)
    label(d, (CX, y1 + 80), "the easy response", A * E(t, te), GREY, 26, "ms")
    kb = EB(t, tR[0] - .5, .5)
    y2, lay = post(d, 60, y1 + 130 + 60 * (1 - kb), 1000, "@sam.writes", "· now", REPLY, F("sans", 54), 70, t,
                   A * min(1, kb * 2), tR, likes=None, avatar=(196, 186, 168))
    ts = tR[-1] + .3
    stamp(d, CX, (y1 + 130 + y2) / 2 + 40, "STRAW MAN", t, ts, RED, 92)
    sam = Track(dict(x=540, y=1960, s=1.4, seed=1, **P("phone2")), [
        (c.at("huh") - .1, dict(smile=.45, angry=.35, tilt=.06, looky=.8), .3),
        (tR[0] - .1, dict(typing=1.3), .3), (tR[-1] + .1, dict(typing=0), .3),
        (ts + .1, dict(looky=-.2, nod=0, smile=-.1, brow=1.0, sad=.3, angry=0, tilt=0), .4)])
    c.chars([("sam", cstate(sam, t))])

def cam_easy(c):
    sx, sy = shake(c.t, c.times("so you think everyone should be chained to a desk five days a week")[-1] + .3, 9, .3)
    return 1.0 + .03 * ease(c.p), sx, sy

# ===================== 8. build the steel man =====================
def steel_build(c):
    T = c.times("remote working can make collaboration mentoring and training new employees more difficult")
    tc = c.at("perhaps")
    return {"ll": (tc, tc + .5), "rl": (tc + .25, tc + .75), "spine": (T[4], T[4] + .5), "la": (T[5], T[5] + .5),
            "ra": (T[5] + .25, T[5] + .75), "head": (T[7], T[7] + .55)}

def s_steel(c):
    t, d, A = c.t, c.d, c.A
    tb = c.at("but what if")
    T = c.times("remote working can make collaboration mentoring and training new employees more difficult")
    # Sam stops, deletes the reply and thinks again
    y1, _ = post(d, 60, 240, 1000, "@dan.ops", "· 3h", POST, F("sans", 50), 66, t, A * .9, likes=None)
    label(d, (CX, y1 + 78), "what might they mean?", A * E(t, c.at("differently") - .3) * (1 - E(t, T[0] - .4)), GREY, 26, "ms")
    f = F("serif", 58)
    lay = layout(STRONG, f, 90, y1 + 150, 900, 72)
    for i, (kw0, kw1) in enumerate(((4, 4), (5, 5), (7, 9))):
        highlight(d, rects(lay, kw0, kw1), ease(ramp(t, T[kw0], T[kw1] + .4)), 58, a=A)
    words(d, lay, f, t, A, wtimes=T)
    label(d, (90, y1 + 78), "their concern", A * E(t, T[0] - .5), GREEN, 26)
    bt = steel_build(c)
    build = {k: ease(ramp(t, a_, b_)) for k, (a_, b_) in bt.items()}
    tn = c.at("now there's")
    sx_, sy_, sc = 690, 1430, 1.25
    ST.draw_steel(c.img, sx_, sy_, sc, build=build, a=A, shine=ramp(t, tn + .1, tn + 1.2))
    # each reason bolts on a part
    anchor = {4: (0, -220), 5: (-90, -200), 7: (0, -330)}
    for idx, (kw, part) in enumerate(((4, "spine"), (5, "la"), (7, "head"))):
        r = rects(lay, kw, kw)[0]; p0 = ((r[0] + r[2]) / 2, r[1] + 18)
        ax, ay = anchor[kw]; p1 = (sx_ + ax * sc, sy_ + ay * sc)
        pa = ramp(t, T[kw], T[kw] + .45)
        dashed(d, [p0, p1], GREY, A * (1 - E(t, T[kw] + 1.6, .5)), 3, 8, 7, p=ease(pa))
    label(d, (sx_, sy_ - 400 * sc - 40), "the strongest version", A * E(t, tn + .2), GREEN, 24, "ms")
    sam = Track(dict(x=150, y=1960, s=1.05, seed=1, **P("chin", turn=.45, lookx=1, looky=-.6, brow=.8)), [
        (tn, P("relaxed", turn=.45, lookx=1, looky=-.6, smile=.45, brow=.5, nodding=.6), .5)])
    c.chars([("sam", cstate(sam, t))], a=E(t, tb, .5))

def cam_steel(c): return push_cam(c, .03)

# ===================== 9. weigh it =====================
def s_scale(c):
    t, d, A = c.t, c.d, c.A
    S = "You might still believe the benefits of remote working outweigh those disadvantages."
    T = c.times("you might still believe the benefits of remote working outweigh those disadvantages")
    f = F("serif", 60)
    lay = layout(S, f, CX, 320, 880, 74, "center")
    highlight(d, rects(lay, 5, 5), ease(ramp(t, T[5], T[5] + .4)), 60, a=A)
    words(d, lay, f, t, A, wtimes=T)
    to = c.at("outweigh")
    ang = -0.16 * EB(t, to, .8)
    PX, PY, L = CX, 760, 300
    a = A * E(t, c.s0 + .1, .5)
    d.polygon([(PX, PY), (PX - 60, 1300), (PX + 60, 1300)], fill=ink(LINE, a))
    d.line([(PX - 150, 1300), (PX + 150, 1300)], fill=ink(INK, a), width=6)
    ca, sa = math.cos(ang), math.sin(ang)
    lx, ly = PX - L * ca, PY - L * sa; rx, ry = PX + L * ca, PY + L * sa
    d.line([(lx, ly), (rx, ry)], fill=ink(INK, a), width=8)
    d.ellipse((PX - 14, PY - 14, PX + 14, PY + 14), fill=ink(INK, a))
    for (hx, hy) in ((lx, ly), (rx, ry)):
        for dx in (-90, 90): d.line([(hx, hy), (hx + dx, hy + 250)], fill=ink(GREY, a), width=2)
        d.line([(hx - 120, hy + 250), (hx + 120, hy + 250)], fill=ink(INK, a), width=6)
    # left pan: the benefits (your view); right pan: the steel man's concerns
    kb = E(t, T[5] - .1, .4)
    for i, w in enumerate(("flexibility", "no commute", "focus time")):
        yy = ly + 236 - i * 58
        card(d, (lx - 140, yy - 50, lx + 140, yy), a * kb, shadow=False, r=12)
        text(d, (lx, yy - 14), w, F("sansm", 34), INK, a * kb, "ms", bg=CARD)
    ST.draw_steel(c.img, rx, ry + 246, .5, a=a * E(t, T[-1] - .5))
    label(d, (lx, ly + 300), "the benefits", a * kb, GREEN, 26, "ms")
    label(d, (rx, ry + 300), "the concerns", a * E(t, T[-1] - .5), INK, 26, "ms")

# ===================== 10. respect, not conversion =====================
def s_respect(c):
    t, d, A = c.t, c.d, c.A
    S = "You haven’t changed your opinion. You’ve simply taken the opposing argument seriously."
    T = c.times("you haven't changed your opinion you've simply taken the opposing argument seriously")
    f = F("serif", 66)
    lay = layout(S, f, CX, 320, 880, 80, "center")
    highlight(d, rects(lay, 11, 11), ease(ramp(t, T[11], T[11] + .5)), 66, a=A)
    underline(d, rects(lay, 2, 4), ease(ramp(t, T[2], T[4] + .4)), GREEN, A, 14, dash=False)
    words(d, lay, f, t, A, wtimes=T)
    label(d, (CX, 760), "opinion: unchanged", A * E(t, T[4] + .2), GREEN, 26, "ms")
    label(d, (CX, 810), "argument: taken seriously", A * E(t, T[11]), INK, 26, "ms")
    sam = Track(dict(x=270, y=1950, s=1.3, seed=1, **P("relaxed", turn=.45, lookx=1, smile=.3)), [
        (T[5], P("offer_r", turn=.45, lookx=1, smile=.45, brow=.5), .5)])
    dan = Track(dict(x=840, y=1950, s=1.3, seed=2, **P("relaxed", turn=-.45, lookx=-1, brow=.8)), [
        (T[7], dict(smile=.45, nodding=.7, brow=.4), .4), (T[11], P("offer_l", turn=-.45, lookx=-1, smile=.55, nodding=0), .5)])
    c.chars([("sam", cstate(sam, t)), ("dan", cstate(dan, t))])

def cam_respect(c): return push_cam(c, .04)

# ===================== 11. straw vs steel =====================
def s_def(c):
    t, d, A = c.t, c.d, c.A
    ts = c.at("steel manning")
    f = F("serifb", 116)
    lay = layout("Steelmanning", f, CX, 380, 1000, 100, "center")
    highlight(d, [[lay[0]["x"], 380, lay[0]["x"] + f.getlength("Steel")]], ease(ramp(t, ts + .3, ts + .8)), 116, a=A, pad=6)
    words(d, lay, f, t, A, wtimes=[ts])
    tstraw, tsteel, tk = c.at("straw"), c.at("steel", c.at("build")), c.at("knock")
    fi = F("serifi", 60)
    l = layout("Something much harder to knock down.", fi, CX, 600, 880, 70, "center")
    highlight(d, rects(l, 2, 2), ease(ramp(t, c.at("harder"), c.at("harder") + .4)), 60, a=A)
    words(d, l, fi, t, A, wtimes=list(c.times("something much harder to knock down")))
    SW.draw_straw(d, 290, 1380, 1.0, -.1 * ease(ramp(t, tk + .1, tk + .4)), build=ease(ramp(t, c.at("building") - .2, tstraw + .4)), a=A,
                  squash=SW.fall_back(t, tk + .1, .5))
    ST.draw_steel(c.img, 790, 1380, 1.0, SW.wobble(t, tk + .1, .045, .7), build=ease(ramp(t, c.at("you build") - .1, tsteel + .5)), a=A)
    ST.clang_sparks(d, 790, 1180, t, tk + .1, A)
    label(d, (290, 1440), "straw", A * E(t, tstraw), RED, 26, "ms")
    label(d, (790, 1440), "steel", A * E(t, tsteel), GREEN, 26, "ms")

def cam_def(c):
    sx, sy = shake(c.t, c.at("knock") + .1, 8, .3)
    return 1.0 + .03 * ease(c.p), sx, sy

# ===================== 12. strength, not weakness =====================
def s_payoff(c):
    t, d, A = c.t, c.d, c.A
    S = "The strength of your argument shouldn’t depend on the weakness of someone else’s."
    T = c.times("the strength of your argument shouldn't depend on the weakness of someone else's")
    f = F("serifi", 70)
    lay = layout(S, f, CX, 340, 860, 86, "center")
    highlight(d, rects(lay, 1, 1), ease(ramp(t, T[1], T[1] + .4)), 70, a=A)
    underline(d, rects(lay, 9, 9), ease(ramp(t, T[9], T[9] + .4)), RED, A, 14)
    words(d, lay, f, t, A, wtimes=T)
    ST.draw_steel(c.img, CX, 1330, 1.05, a=A * E(t, c.s0, .4), shine=ramp(t, T[1] + .1, T[1] + 1.1))
    sam = Track(dict(x=120, y=1960, s=1.1, seed=1, **P("relaxed", turn=.4, lookx=1, smile=.4)), [(T[9], dict(nodding=.5), .4)])
    dan = Track(dict(x=960, y=1960, s=1.1, seed=2, **P("relaxed", turn=-.4, lookx=-1, smile=.4)), [(T[1], dict(lookx=-.5, looky=-.4), .4)])
    k = E(t, c.s0, .6)
    ss, ds = cstate(sam, t), cstate(dan, t); ss["x"] -= 200 * (1 - k); ds["x"] += 200 * (1 - k)
    c.chars([("sam", ss), ("dan", ds)])

# ===================== 13. end card: "And there's a name for that." =====================
def s_card(c):
    t, d, A = c.t, c.d, c.A
    T = c.times("there's a name for that")
    f = F("serifb", 120)
    lay = layout("There’s a Name \\n for That", f, CX, 900, 1000, 130, "center")
    highlight(d, rects(lay, 2, 2), ease(ramp(t, T[2], T[2] + .35)), 120, a=A, pad=10)
    words(d, lay, f, t, A, wtimes=T)
    label(d, (CX, 1150), "02 · steelmanning", A * E(t, T[-1] + .2), GREY, 24, "ms")
    ST.draw_steel(c.img, CX, 1450, .42, a=A * E(t, T[-1] + .4), shine=ramp(t, T[-1] + .6, T[-1] + 1.5))

# ===================== sound =====================
def cues(ep):
    n = ep.narr; at = n.at
    from tnft import audio as au
    c = [(0.0, "whoosh", -6), (0.05, "rustle", -8)]
    T = n.times(Q); b0, b1 = T[13] - .1, T[15] + .9
    c += [(x, "bolt", -2) for x in part_times(b0, b1)] + [(b1 - .1, "chime", -10)]
    c += [(at("it sounds") - .25, "whoosh", -6)]
    c += [(at("in 2011") - .2, "paper"), (at("deliberate"), "bolt", -6), (at("straw man") - .2, "rustle", -6)]
    c += [(at("but the thinking") - .1, au.whoosh(.9, False), -8)]
    c += [(at("in 1959") - .15, "tick", -6), (at("principle") - .5, "paper")]
    c += [(at("steelmanning") - .2, "whoosh", -6), (at("attacking"), "tick", -6), (at("strongest") + .1, "chime", -12)]
    tP = n.times(POST, 38)
    c += [(at("imagine someone") - .3, "pop", -6), (tP[0], au.typing(tP[-1] - tP[0] + .4, 10), -4)]
    tR = n.times("so you think everyone should be chained to a desk five days a week", 44)
    c += [(at("the easy") - .2, "whoosh", -8), (tR[0], au.typing(tR[-1] - tR[0] + .3, 13), -4), (tR[-1] + .3, "stamp", 0)]
    c += [(at("but what if") - .1, au.whoosh(.4, False), -8)]
    T2 = n.times("remote working can make collaboration mentoring and training new employees more difficult", 50)
    tc = at("perhaps", 50)
    for x in (tc + .3, tc + .55, T2[4] + .3, T2[5] + .3, T2[5] + .55, T2[7] + .35): c.append((x, "bolt", -3))
    c += [(at("now there's") + .1, "chime", -8)]
    c += [(at("you might still") - .2, "paper"), (at("outweigh") + .1, "bend", -6)]
    c += [(at("you haven't") - .2, "whoosh", -10)]
    c += [(at("that's steel") - .2, "whoosh", -6), (at("straw", 74) - .1, "rustle", -6), (at("steel", 76) + .2, "bolt", -4),
          (at("knock") + .1, "clang", 0), (at("knock") + .15, "rustle", -4)]
    c += [(at("because the strength") - .2, "whoosh", -10)]
    c += [(at("name", 84) + .05, "chime", -4)]
    return c

def build(fmt="vertical"):
    narr = Narration(os.path.join(HERE, "words.json"), os.path.join(HERE, "narration.mp3"))
    sc = [
        Scene("cold open", 0, s_open, push_cam, tin="cut", tout="lift"),
        Scene("counterintuitive", "it sounds", s_counter, tin="rise", tout="fade", lead=.25),
        Scene("the term", "in 2011", s_term, tin="fade", tout="lift", lead=.3),
        Scene("much older", "but the thinking", s_older, tin="zoom", tout="fade", lead=.25),
        Scene("charity", "in 1959", s_charity, push_cam, tin="fade", tout="lift", lead=.3),
        Scene("further", "steelmanning takes", s_further, cam_further, tin="rise", tout="fade", lead=.35),
        Scene("the post", "imagine someone", s_post, push_cam, tin="zoom", tout="cut", lead=.35),
        Scene("easy response", "the easy", s_easy, cam_easy, tin="cut", tout="fade", lead=.25),
        Scene("build the steel man", "but what if", s_steel, cam_steel, tin="fade", tout="lift", lead=.25),
        Scene("weigh it", "you might still", s_scale, push_cam, tin="rise", tout="fade", lead=.3),
        Scene("respect", "you haven't", s_respect, cam_respect, tin="fade", tout="fade", lead=.3),
        Scene("straw vs steel", "that's steel", s_def, cam_def, tin="rise", tout="fade", lead=.3),
        Scene("payoff", "because the strength", s_payoff, push_cam, tin="fade", tout="fade", lead=.3),
        Scene("end card", "and there's a name", s_card, tin="fade", tout="fade", lead=.2),
    ]
    return Episode("Steelmanning", 2, narr, sc, fmt=fmt, tail=2.8, cues=cues, music=dict(music_db=-25, duck_db=-8, sfx_db=-13))
