"""There's a Name for That — Episode 07: Gaslighting.
Metaphor: a gas lamp. Someone turns it down, then tells you it's as bright as ever — until you stop trusting
your own eyes. The flame is the person's confidence in their own memory. Every timing is a word in the narration."""
import os, math
from tnft.brand import *
from tnft.draw import *
from tnft import props as PR
from tnft.rig import Track, P, cstate
from tnft.engine import Scene, Episode
from tnft.timing import Narration

HERE = os.path.dirname(os.path.abspath(__file__))
CX = 540
WALL = (214, 200, 178)          # Victorian parlour wallpaper
WALL_DIM = (120, 112, 104)
PAPERED = (226, 214, 196)

def push_cam(c, amt=.035): return 1.0 + amt * ease(c.p), 0, 0

def caption(d, t, A, s, t0, t1=None, y=360, size=62, col=INK):
    a = A * E(t, t0 - .1, .3) * (1 - (E(t, t1 - .25, .25) if t1 else 0))
    if a > .01:
        lay = layout(s, F("serifi", size), CX, y, 840, int(size * 1.2), "center")
        words(d, lay, F("serifi", size), t, a, color=col)

def lamp(c, x, y, s, flame, a, t, wobble=0.0, wall=True, box=None, glow=True):
    """Gas lamp prop composited at (x, y). wobble 0..1 makes it sway and double (doubt)."""
    if a <= .01: return
    R = 360 * s
    box = box or (x - R, y - R, x + R, y + R)
    def f(cx):
        if wobble > 0:   # ghost copy, offset: "am I seeing this right?"
            cx.push_group()
            cx.save(); cx.translate(x + 34 * s * wobble, y); cx.rotate(.08 * wobble * math.sin(t * 3)); cx.translate(-x, -y)
            PR.gas_lamp(cx, x, y, s, flame, t, 3, wall=False, glow=False); cx.restore()
            cx.pop_group_to_source(); cx.paint_with_alpha(.35 * wobble)
        cx.save(); cx.translate(x, y); cx.rotate(.06 * wobble * math.sin(t * 2.3)); cx.translate(-x, -y)
        PR.gas_lamp(cx, x, y, s, flame, t, 1, wall=wall, glow=glow); cx.restore()
    PR.patch(c.img, box, f, a)

def parlour(c, a, dim=0.0, frame_gone=0.0, y0=520, y1=1500, frame=True):
    def f(cx):
        PR.rr(cx, 0, y0, 1080, y1, 0); PR.fill(cx, mix(WALL, WALL_DIM, dim))
        for i in range(12):   # wallpaper stripes
            x = 45 + i * 90
            cx.move_to(x, y0); cx.line_to(x, y1); PR.stroke(cx, mix((200, 184, 160), (106, 98, 92), dim), 10, .7)
        PR.rr(cx, 0, y1 - 60, 1080, y1, 0); PR.fill(cx, mix((150, 112, 80), (80, 64, 54), dim))   # dado
        if frame: PR.picture_frame(cx, 640, y0 + 120, 250, 200, frame_gone)
    PR.patch(c.img, (0, y0, 1080, y1), f, a)

# ===================== 0. cold open =====================
def s_open(c):
    t, d, A = c.t, c.d, c.A
    Q = "Ever been told something never happened, when it did?"
    T = c.times("ever been told something never happened when it did")
    f = F("serif", 70)
    lay = layout(Q, f, CX, 300, 880, 84, "center")
    highlight(d, rects(lay, 4, 5), ease(ramp(t, T[4], T[5] + .4)), 70, a=A)
    words(d, lay, f, t, A, wtimes=T)
    # the lamp between them dims while Dan shrugs it off
    fl = 1 - .65 * ease(ramp(t, T[4], T[5] + .6))
    lamp(c, CX, 820, 1.1, fl, A, t)
    sam = Track(dict(x=250, y=1960, s=1.2, seed=1, **P("relaxed", turn=.4, lookx=1, brow=.4)), [
        (T[1], P("explain_r", turn=.4, lookx=1, talk=.7), .4),
        (T[4], P("defend", turn=.4, lookx=1, brow=1.2, sad=.5, talk=0), .4),
        (T[7], dict(looky=-.5, lookx=.3), .4)])
    dan = Track(dict(x=840, y=1960, s=1.2, seed=2, **P("relaxed", turn=-.45, lookx=-1)), [
        (T[3], P("shrug", turn=-.45, lookx=-1, smile=.4, brow=-.2), .4)])
    c.chars([("sam", cstate(sam, t)), ("dan", cstate(dan, t))])

# ===================== 1. London, 1938: the play =====================
def s_play(c):
    t, d, A = c.t, c.d, c.A
    tl = c.at("london"); tp = c.at("a play called"); tg = c.at("gas light")
    tdim = c.at("dims"); ts = c.at("secretly")
    text(d, (CX, 370), "London, 1938", F("serifb", 112), INK, A * E(t, tl - .1), "ms")
    label(d, (CX, 440), "a play by patrick hamilton", A * E(t, tp - .1), GREY, 24, "ms")
    op = ease(ramp(t, tp - .1, tg + .9))
    dim = ease(ramp(t, tdim - .1, tdim + .9))
    parlour(c, A * E(t, tp - .2, .4), dim * .7, y0=540, y1=1460, frame=False)
    lamp(c, CX, 960, 1.6, 1 - .7 * dim, A * E(t, tp - .2, .4), t, box=(0, 540, 1080, 1460))
    PR.patch(c.img, (0, 480, 1080, 1480), lambda cx: PR.stage_curtains(cx, 1080, 540, 1460, op), A * E(t, tp - .3, .3))
    # the title on the pelmet
    ka = A * E(t, tg - .1)
    if ka > .01:
        f = F("serifb", 64); w = f.getlength("GAS LIGHT")
        d.rounded_rectangle((CX - w / 2 - 30, 1500, CX + w / 2 + 30, 1590), 14, fill=ink(INK, ka))
        text(d, (CX, 1568), "GAS LIGHT", f, CARD, ka, "ms", bg=INK)
    # a hand on the valve: the husband turns the gas down
    kv = ease(ramp(t, ts - .1, tdim + .6))
    PR.patch(c.img, (700, 1180, 1000, 1440), lambda cx: PR.gas_valve(cx, 850, 1340, 1.2, kv), A * E(t, c.at("husband") - .1))
    label(d, (850, 1250), "secretly", A * E(t, ts - .1), RED, 24, "ms", bg=mix(WALL, WALL_DIM, dim * .7))
    arrow(d, (CX + 120, 900), (CX + 120, 1040), ease(ramp(t, tdim, tdim + .5)), RED, A * E(t, tdim), 6, 22,
          bg=mix(WALL, WALL_DIM, dim * .7))

# ===================== 2. "You're imagining it." =====================
def s_insist(c):
    t, d, A = c.t, c.d, c.A
    tn = c.at("notices"); ti = c.at("insists"); th = c.at("hides"); tb = c.at("blames")
    tm = c.at("losing"); tend = c.s1
    gone = ease(ramp(t, th, th + .8))
    wob = ease(ramp(t, tm - .3, tm + .8))
    parlour(c, A, .55, gone, y0=520, y1=1500)
    lamp(c, 320, 820, 1.25, .32, A, t, wobble=wob, box=(0, 520, 700, 1500))
    caption(d, t, A, "When his wife notices…", c.s0 + .2, ti - .1, 360)
    caption(d, t, A, "…he insists she’s imagining it.", ti - .1, th - .2, 360)
    caption(d, t, A, "He hides her things.", th - .2, tb - .1, 360)
    caption(d, t, A, "Then blames her memory.", tb - .1, c.at("she starts") - .2, 360)
    caption(d, t, A, "She starts to doubt her own mind.", c.at("she starts") - .2, None, 360)
    bg = mix(WALL, WALL_DIM, .55)
    label(d, (765, 870), "hidden", A * E(t, th + .4) * (1 - E(t, tm - .3)), RED, 22, "ms", bg=bg)
    if t > ti - .1:
        say(d, 470, 1010, "“You’re imagining it.”", F("serifi", 46), A * E(t, ti - .1, .3) * (1 - E(t, th - .3, .3)), 470, "right")
    if t > tb - .1:
        say(d, 480, 1010, "“You forget things.”", F("serifi", 46), A * E(t, tb - .1, .3) * (1 - E(t, tm - .5, .3)), 470, "right")
    if t > tm - .2:
        for i, (qx, qy) in enumerate(((180, 640), (470, 600), (130, 980))):
            text(d, (qx, qy), "?", F("serifb", 90), GREY, A * E(t, tm - .2 + i * .25), "ms", bg=bg)
    wife = Track(dict(x=260, y=1990, s=1.05, seed=4, **P("relaxed", turn=.3, lookx=-.6, looky=-.8)), [
        (tn, dict(lookx=-.8, looky=-.9, brow=.8), .4),
        (ti, dict(turn=.4, lookx=1, looky=0, sad=.4, brow=1), .4),
        (tb, P("defend", turn=.3, lookx=1, sad=.7, brow=1.2), .4),
        (tm, P("scratch", sad=.9, brow=1.3, looky=.5, lookx=-.3, turn=0), .5)])
    husb = Track(dict(x=850, y=1990, s=1.1, seed=5, **P("relaxed", turn=-.45, lookx=-1)), [
        (ti - .1, P("explain_l", turn=-.45, lookx=-1, smile=.3, talk=.8), .35),
        (th - .3, dict(talk=0), .3),
        (tb - .1, P("shrug", turn=-.45, lookx=-1, smile=.4, talk=.8), .35),
        (tm - .4, P("relaxed", talk=0, smile=.5, turn=-.45, lookx=-1), .4)])
    c.chars([("c1", cstate(wife, t)), ("c5", cstate(husb, t))])

# ===================== 3. 1944 film, 1969 case reports =====================
def s_film(c):
    t, d, A = c.t, c.d, c.A
    t44 = c.at("1944"); tf = c.at("hit film"); t69 = c.at("1969"); tps = c.at("psychiatrists"); tr = c.at("real cases")
    text(d, (CX, 380), "1944", F("serifb", 150), INK, A * E(t, t44 - .2) * (1 - E(t, t69 - .3)), "ms")
    text(d, (CX, 380), "1969", F("serifb", 150), INK, A * E(t, t69 - .1), "ms")
    # cinema screen with the lamp, film-strip edges
    ka = A * E(t, tf - .4)
    if ka > .01:
        x0, y0, x1, y1 = 170, 470, 910, 900
        d.rectangle((x0 - 40, y0 - 30, x1 + 40, y1 + 30), fill=ink(INK, ka))
        for i in range(10):
            yy = y0 - 10 + i * 46
            for xx in (x0 - 28, x1 + 12):
                d.rounded_rectangle((xx, yy, xx + 16, yy + 24), 3, fill=ink(CARD, ka, INK))
        d.rectangle((x0, y0, x1, y1), fill=ink((60, 56, 54), ka, INK))
        lamp(c, CX, 680, .95, .35 + .1 * math.sin(t * 2), ka, t, box=(x0, y0, x1, y1))
        label(d, (CX, 960), "gaslight · the hit film", ka, GREY, 24, "ms")
    # 1969: case files
    kc = A * E(t, tps - .2)
    if kc > .01:
        for i in range(3):
            k = EB(t, tps + i * .25, .45); x = 160 + i * 270; y = 1080 + 40 * (1 - k)
            a = kc * min(1, k * 2)
            card(d, (x, y, x + 230, y + 290), a)
            label(d, (x + 24, y + 50), f"case {i + 1}", a, GREY, 20, bg=CARD)
            for j, w in enumerate((.8, .6, .9, .5)):
                d.rounded_rectangle((x + 24, y + 90 + j * 40, x + 24 + 180 * w, y + 102 + j * 40), 5, fill=ink(LINE, a, CARD))
        label(d, (CX, 1440), "psychiatrists describe real cases", kc, INK, 24, "ms")

# ===================== 4. That's called gaslighting =====================
def s_def(c):
    t, d, A = c.t, c.d, c.A
    tc = c.at("that's called")
    k = EB(t, tc - .3, .55); oy = 60 * (1 - k); a = A * min(1, k * 2)
    card(d, (70, 330 + oy, 1010, 780 + oy), a)
    label(d, (130, 420 + oy), "that's called", a, GREY, 22, bg=CARD)
    line_p(d, (130, 460 + oy), (950, 460 + oy), ease(ramp(t, tc, tc + .5)), LINE, A, 2, bg=CARD)
    fh = F("serifb", 118)
    lay = layout("gaslighting", fh, 126, 610 + oy, 880, 120)
    T = c.times("gaslighting")
    highlight(d, rects(lay, 0, 0), ease(ramp(t, T[0], T[0] + .55)), 118, a=A, bg=CARD)
    words(d, lay, fh, t, A, wtimes=T, bg=CARD, rise=14)
    label(d, (130, 720 + oy), "verb · from “gas light”, 1938", A * E(t, T[0] + .2), GREY, 20, bg=CARD)
    D = "Making someone doubt their own memory, or even their sanity."
    TD = c.times("making someone doubt their own memory or even their sanity")
    fd = F("serif", 60)
    l2 = layout(D, fd, CX, 900, 880, 74, "center")
    highlight(d, rects(l2, 2, 2), ease(ramp(t, TD[2], TD[2] + .4)), 60, a=A)
    underline(d, rects(l2, 5, 5), ease(ramp(t, TD[5], TD[5] + .4)), RED, A, 14)
    underline(d, rects(l2, 9, 9), ease(ramp(t, TD[9], TD[9] + .4)), RED, A, 14)
    words(d, l2, fd, t, A, wtimes=TD)
    fl = 1 - .75 * ease(ramp(t, TD[2], TD[9] + .6))
    lamp(c, CX, 1260, 1.0, fl, A * E(t, TD[0] - .2), t, wall=False, wobble=ease(ramp(t, TD[9], TD[9] + .6)) * .6)

# ===================== 5. Sam's birthday =====================
def s_sam(c):
    t, d, A = c.t, c.d, c.A
    tps = c.at("picture sam"); tpr = c.at("promised"); tbk = c.at("book a table"); tbd = c.at("birthday")
    tno = c.at("nothing is booked"); tnv = c.at("i never said"); tcf = c.at("you always get")
    caption(d, t, A, "Dan promised to book a table…", tpr - .1, tno - .2, 340, 58)
    caption(d, t, A, "Nothing is booked.", tno - .2, tnv - .2, 340, 58)
    # booking card
    kb = A * E(t, tbk - .2)
    if kb > .01:
        card(d, (200, 450, 800, 760), kb)
        label(d, (250, 520), "sam's birthday", kb * E(t, tbd - .1), GREY, 22, bg=CARD)
        text(d, (250, 620), "Table for two", F("serifb", 62), INK, kb, bg=CARD)
        text(d, (250, 705), "8 pm · booked?", F("serif", 46), GREY, kb, bg=CARD)
        if t > tno - .05:
            stamp(d, CX, 850, "NOT BOOKED", t, tno, RED, 50)
    # the lamp on the wall behind them flickers down when Dan denies it
    fl = 1 - .45 * ease(ramp(t, tnv, tcf + .6))
    lamp(c, 885, 560, .55, fl, A * E(t, tps - .2), t, wall=False)
    if t > tnv - .2:
        say(d, 400, 930, "“I never said that.”", F("serifi", 50), A * E(t, tnv - .2, .3), 540, "right")
    if t > tcf - .2:
        say(d, 280, 1090, "“You always get confused.”", F("serifi", 50), A * E(t, tcf - .2, .3), 700, "right")
    sam = Track(dict(x=240, y=1960, s=1.15, seed=1, **P("relaxed", turn=.35, lookx=.8, smile=.6)), [
        (tbd, dict(smile=.9, looky=-.4), .4),
        (tno, P("shrug", turn=.35, lookx=.9, smile=0, brow=1.0, sad=.3), .4),
        (tnv, P("relaxed", turn=.4, lookx=1, sad=.6, brow=1.2), .4),
        (tcf, dict(sad=.9, looky=.5, lookx=.3, brow=1.4), .5)])
    dan = Track(dict(x=860, y=1960, s=1.15, seed=2, **P("relaxed", turn=-.4, lookx=-1)), [
        (tpr - .1, P("point_l", turn=-.4, lookx=-1, smile=.5, talk=.6), .4),
        (tbk + .8, P("relaxed", turn=-.4, lookx=-1, talk=0), .4),
        (tnv - .2, P("shrug", turn=-.45, lookx=-1, smile=.3, talk=.9, brow=-.2), .35),
        (tcf - .2, P("explain_l", turn=-.45, lookx=-1, talk=.9, smile=.2), .35),
        (c.end_of("confused") + .1, dict(talk=0), .2)])
    c.chars([("sam", cstate(sam, t)), ("dan", cstate(dan, t))])

# ===================== 6. it keeps happening → scrolling for proof =====================
REPEATS = ["“That never happened.”", "“You’re remembering it wrong.”", "“You’re too sensitive.”"]
def s_scroll(c):
    t, d, A = c.t, c.d, c.A
    tk = c.at("keeps happening"); tso = c.at("soon"); tsc = c.at("scrolling"); tj = c.at("just to"); tt = c.at("trust a memory")
    caption(d, t, A, "It keeps happening.", c.s0 + .2, tso - .2, 340, 58)
    caption(d, t, A, "Sam scrolls back, just to trust a memory.", tso - .2, None, 340, 54)
    # the repeats pile up, then fade as the phone takes over
    for i, s in enumerate(REPEATS):
        t0 = tk - .2 + i * .45
        a = A * E(t, t0, .3) * (1 - E(t, tso - .3, .3))
        if a > .01: say(d, 150 + (i % 2) * 120, 470 + i * 190, s, F("serifi", 44), a, 760, "right")
    kp = A * E(t, tso - .1)
    if kp > .01:
        oy = int(60 * (1 - eout(ramp(t, tso - .1, tso + .5))))
        PH = (260, 470, 820, 1330)
        d.rounded_rectangle((PH[0], PH[1] + oy, PH[2], PH[3] + oy), 40, fill=ink(CARD, kp), outline=ink(INK, kp), width=6)
        label(d, (CX, PH[1] + 60 + oy), "dan · messages", kp, GREY, 20, "ms", bg=CARD)
        scroll = 260 * ease(ramp(t, tsc, tj))
        msgs = [("Running late, sorry!", 0), ("Sure, sounds good", 1), ("Did you get milk?", 0), ("I’ll book us a table for your birthday", 0)]
        for i, (m, mine) in enumerate(msgs):
            y = PH[1] + 140 + oy + i * 170 - scroll + 260
            if y < PH[1] + 90 + oy or y > PH[3] - 120 + oy: continue
            f = F("sans", 32)
            lay = layout(m, f, 0, 0, 340, 40)
            nl = nlines(lay); w = max(l["x"] + l["wl"] for l in lay) + 48; h = nl * 40 + 34
            x0 = PH[0] + 30 if not mine else PH[2] - 30 - w
            last = i == len(msgs) - 1
            col = mix(LINE, YEL, ease(ramp(t, tt, tt + .4))) if last else LINE
            d.rounded_rectangle((x0, y, x0 + w, y + h), 22, fill=ink(col, kp, CARD))
            l2 = layout(m, f, x0 + 24, y + 46, 340, 40)
            for wd in l2: d.text((wd["x"], wd["y"]), wd["w"], font=f, fill=ink(INK, kp, col), anchor="ls")
            if last and t > tt:
                text(d, (x0 + w + 30, y + h - 10), "✓", F("sansbb", 70), GREEN, kp * E(t, tt), "ls", bg=CARD)
    sam = Track(dict(x=CX, y=2010, s=1.15, seed=1, **P("relaxed", sad=.7, brow=1.1, looky=.3)), [
        (tso, P("phone2", sad=.6, brow=1.2), .4),
        (tt + .2, dict(sad=.3, brow=.6), .4)])
    c.chars([("sam", cstate(sam, t))])

# ===================== 7. why it works =====================
def s_why(c):
    t, d, A = c.t, c.d, c.A
    text(d, (CX, 330), "Why does it work?", F("serifb", 90), INK, A * E(t, c.at("why") - .1), "ms")
    T1 = c.times("we trust the people close to us")
    f = F("serif", 54)
    l1 = layout("We trust the people close to us.", f, CX, 480, 820, 66, "center")
    underline(d, rects(l1, 1, 1), ease(ramp(t, T1[1], T1[1] + .4)), GREEN, A, 14, dash=False)
    words(d, l1, f, t, A, wtimes=T1)
    T2 = c.times("hear it often enough and your own memory starts to wobble")
    l2 = layout("Hear it often enough, and your own memory starts to wobble.", f, CX, 640, 820, 66, "center")
    highlight(d, rects(l2, 2, 3), ease(ramp(t, T2[2], T2[3] + .4)), 54, a=A)
    underline(d, rects(l2, 7, 10), ease(ramp(t, T2[7], T2[10] + .5)), RED, A, 14)
    words(d, l2, f, t, A, wtimes=T2)
    # each repetition turns the flame down a notch
    reps = [T2[0] + i * (T2[4] - T2[0]) / 4 for i in range(5)]
    fl = 1 - sum(.13 * ease(ramp(t, r, r + .3)) for r in reps)
    wob = ease(ramp(t, T2[10], T2[10] + .5))
    lamp(c, CX, 1130, 1.15, fl, A * E(t, c.s0 + .1), t, wall=False, wobble=wob)
    for i, r in enumerate(reps):
        label(d, (200 + i * 170, 1460), "again", A * E(t, r) * (1 - E(t, c.s1 - .6)), GREY, 20, "ms")

# ===================== 8. to be fair: it's a pattern =====================
def s_fair(c):
    t, d, A = c.t, c.d, c.A
    T1 = c.times("to be fair everyone misremembers sometimes")
    f = F("serif", 54)
    l1 = layout("To be fair, everyone misremembers sometimes.", f, CX, 340, 820, 66, "center")
    underline(d, rects(l1, 3, 4), ease(ramp(t, T1[3], T1[5] + .4)), GREEN, A, 14, dash=False)
    words(d, l1, f, t, A, wtimes=T1)
    T2 = c.times("one disagreement isn't gaslighting")
    l2 = layout("One disagreement isn’t gaslighting.", f, CX, 560, 820, 66, "center")
    words(d, l2, f, t, A, wtimes=T2)
    T3 = c.times("it's a pattern")
    fb = F("serifb", 96)
    l3 = layout("It’s a pattern.", fb, CX, 760, 900, 100, "center")
    highlight(d, rects(l3, 2, 2), ease(ramp(t, T3[2], T3[2] + .45)), 96, a=A)
    words(d, l3, fb, t, A, wtimes=T3)
    # one lamp (one disagreement): steady. Then a row, each dimmer than the last.
    k1 = A * E(t, T2[0] - .1) * (1 - E(t, T3[0] - .2))
    lamp(c, CX, 1150, .9, 1, k1, t, wall=False)
    label(d, (CX, 1420), "one disagreement", k1, GREEN, 22, "ms")
    for i in range(5):
        ti = T3[0] + i * .18
        lamp(c, 150 + i * 195, 1150, .55, 1 - .19 * i, A * E(t, ti, .3), t, wall=False, glow=i == 0)
    label(d, (CX, 1420), "again and again", A * E(t, T3[2]), RED, 22, "ms")

# ===================== 9. ask yourself =====================
def s_ask(c):
    t, d, A = c.t, c.d, c.A
    label(d, (CX, 280), "ask yourself", A * E(t, c.at("ask") - .1), GREY, 24, "ms")
    T = c.times("am i being told i'm wrong or that i can't trust my own mind")
    f = F("serif", 66)
    Q = "Am I being told I’m wrong, or that I can’t trust my own mind?"
    lay = layout(Q, f, CX, 390, 860, 80, "center")
    underline(d, rects(lay, 4, 5), ease(ramp(t, T[4], T[5] + .4)), GREEN, A, 14, dash=False)
    highlight(d, rects(lay, 8, 12), ease(ramp(t, T[8], T[12] + .4)), 66, a=A)
    words(d, lay, f, t, A, wtimes=T)
    fl = .35 + .65 * ease(ramp(t, T[-1], T[-1] + .8))
    lamp(c, 760, 1020, 1.05, fl, A * E(t, c.s0 + .2), t, wall=False)
    sam = Track(dict(x=290, y=1980, s=1.05, seed=1, **P("chin", lookx=.7, turn=.25, brow=.8, looky=-.4)), [
        (T[-1] + .2, dict(smile=.5, brow=.4, nodding=.4), .4)])
    c.chars([("sam", cstate(sam, t))])

# ===================== 10. end card =====================
def s_card(c):
    t, d, A = c.t, c.d, c.A
    T = c.times("there's a name for that")
    f = F("serifb", 120)
    lay = layout("There’s a Name \\n for That", f, CX, 900, 1000, 130, "center")
    highlight(d, rects(lay, 2, 2), ease(ramp(t, T[2], T[2] + .35)), 120, a=A, pad=10)
    words(d, lay, f, t, A, wtimes=T)
    label(d, (CX, 1150), "07 · gaslighting", A * E(t, T[-1] + .2), GREY, 24, "ms")
    lamp(c, CX, 1330, .6, ease(ramp(t, T[-1] + .2, T[-1] + 1.0)), A * E(t, T[-1] + .1), t, wall=False)

# ===================== sound =====================
def cues(ep):
    at = ep.narr.at
    from tnft import audio as au
    c = [(0.0, "pop", 0), (at("never happened") - .05, au.whoosh(.6, False), -12)]
    c += [(at("london") - .2, "paper"), (at("a play called") - .1, au.rustle(2.0, 60), -14), (at("gas light") + .1, "chime", -12),
          (at("dims") - .1, au.whoosh(.9, False), -10), (at("secretly") , "tick", -8)]
    c += [(at("insists") - .1, "pop", -10), (at("hides") + .1, au.whoosh(.6), -12), (at("blames") - .1, "pop", -10),
          (at("losing") - .1, "bend", -10)]
    c += [(at("it became") - .2, "paper"), (at("1944") - .2, "whoosh", -10), (at("1969") - .2, "paper"),
          (at("psychiatrists"), "tick", -8), (at("real cases"), "chime", -14)]
    c += [(at("that's called") - .2, "whoosh", -10), (at("gaslighting", 28) + .1, "chime", -8), (at("sanity") , "bend", -12)]
    c += [(at("picture sam") - .2, "whoosh", -10), (at("book a table") - .2, "pop", -8), (at("nothing is booked") , "stamp", -6),
          (at("i never said") - .2, "pop", -10), (at("you always get") - .2, "pop", -10)]
    tk = at("keeps happening")
    c += [(tk - .2 + i * .45, "pop", -11) for i in range(3)]
    c += [(at("soon") - .1, "whoosh", -10), (at("scrolling"), au.rustle(1.4, 40), -16), (at("trust a memory"), "chime", -10)]
    c += [(at("why does") - .2, "whoosh", -10), (at("often enough"), "tick", -8), (at("wobble"), "bend", -10)]
    c += [(at("to be fair") - .2, "whoosh", -10), (at("pattern") , "tick", -6)]
    c += [(at("so ask") - .2, "whoosh", -10), (at("mind", 64) + .2, "chime", -10)]
    c += [(at("name", 66) + .05, "chime", -4), (at("that", 67) + .6, "pop", -12)]
    return c

def build(fmt="vertical"):
    narr = Narration(os.path.join(HERE, "words.json"), os.path.join(HERE, "narration.mp3"))
    sc = [
        Scene("cold open", 0, s_open, push_cam, tin="cut", tout="lift"),
        Scene("1938 play", "london 1938", s_play, push_cam, tin="rise", tout="fade", lead=.3),
        Scene("you're imagining it", "when his wife", s_insist, push_cam, tin="fade", tout="fade", lead=.3),
        Scene("film and cases", "it became a hit", s_film, push_cam, tin="rise", tout="fade", lead=.3),
        Scene("definition", "that's called gaslighting", s_def, push_cam, tin="fade", tout="lift", lead=.3),
        Scene("sam's birthday", "picture sam", s_sam, push_cam, tin="zoom", tout="fade", lead=.3),
        Scene("scrolling for proof", "it keeps happening", s_scroll, push_cam, tin="fade", tout="fade", lead=.3),
        Scene("why", "why does it work", s_why, push_cam, tin="rise", tout="fade", lead=.3),
        Scene("a pattern", "to be fair", s_fair, push_cam, tin="fade", tout="fade", lead=.3),
        Scene("ask yourself", "so ask yourself", s_ask, push_cam, tin="fade", tout="lift", lead=.3),
        Scene("end card", "and there's a name", s_card, tin="rise", tout="fade", lead=.2),
    ]
    return Episode("Gaslighting", 7, narr, sc, fmt=fmt, tail=2.8, cues=cues, music=dict(music_db=-25, duck_db=-8, sfx_db=-13))
