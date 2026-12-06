"""There's a Name for That — Episode 07: The Doorway Effect.
Metaphor: a thought is a balloon tied to your head by a string. Walk through a doorway and it snags on the wall
above the door, the string snaps, and the thought floats off. Walking back doesn't bring it back.
Every timing is a word in the narration (c.at / c.times)."""
import os, math
from tnft.brand import *
from tnft.draw import *
from tnft import props as PR
from tnft.rig import Track, P, cstate
from tnft.engine import Scene, Episode
from tnft.timing import Narration

HERE = os.path.dirname(os.path.abspath(__file__))
CX = 540
WALL_L = (226, 214, 196)      # living room
WALL_K = (218, 222, 214)      # kitchen
HEADER = (204, 190, 168)

def push_cam(c, amt=.035): return 1.0 + amt * ease(c.p), 0, 0

def sentence(d, t, A, s, T, y, size=60, t1=None, font="serif", hl=None, ul=None, maxw=790):
    """Kinetic line timed to narration times T; fades out at t1. hl/ul = (i0, i1) word ranges."""
    a = A * (1 - (E(t, t1 - .3, .3) if t1 else 0))
    if a <= .01: return None
    f = F(font, size)
    lay = layout(s, f, 512, y, maxw, int(size * 1.2), "center")
    if hl: highlight(d, rects(lay, *hl), ease(ramp(t, T[hl[0]], T[hl[1]] + .4)), size, a=a)
    if ul: underline(d, rects(lay, *ul[:2]), ease(ramp(t, T[ul[0]], T[ul[1]] + .4)), ul[2], a, 14)
    words(d, lay, f, t, a, wtimes=T)
    return lay

def caption(d, t, A, s, t0, t1=None, y=360, size=62, col=INK):
    a = A * E(t, t0 - .1, .3) * (1 - (E(t, t1 - .25, .25) if t1 else 0))
    if a > .01:
        lay = layout(s, F("serifi", size), CX, y, 900, int(size * 1.2), "center")
        words(d, lay, F("serifi", size), t, a, color=col)

def check(cx, x, y, s, col, ok=True):
    c = cx
    if ok:
        c.move_to(x - 16 * s, y); c.line_to(x - 4 * s, y + 13 * s); c.line_to(x + 18 * s, y - 14 * s)
    else:
        c.move_to(x - 13 * s, y - 13 * s); c.line_to(x + 13 * s, y + 13 * s); c.move_to(x + 13 * s, y - 13 * s); c.line_to(x - 13 * s, y + 13 * s)
    c.set_line_cap(1); PR.stroke(c, col, 6 * s); c.set_line_cap(0)

def scissor_icon(c, x, y, s): PR.scissors(c, x, y + 4 * s, .95 * s)
def q_icon(c, x, y, s): PR.question(c, x, y - 6 * s, 1.1 * s)
def phone_icon(c, x, y, s): PR.icon(c, "phone", x, y, .62 * s)
def talk_icon(c, x, y, s): PR.icon(c, "talk", x + 2 * s, y + 6 * s, .62 * s)

def balloon_path(x_of, t, wall=None, r=70, lag=.22, ts=None, rise=0.0, top=None):
    """Balloon x/y that trails a moving anchor x_of(t). With a wall x, it can't pass the wall; after ts the string
    has snapped and it floats up (returns snap progress for the string drawing)."""
    bx = x_of(t - lag)
    if wall is not None: bx = min(bx, wall - r - 6)
    snap = 0.0; dy = 0.0
    if ts is not None and t > ts:
        k = t - ts; snap = min(1, k / .5)
        dy = -rise * (k ** 1.3)
        bx += 10 * math.sin(k * 2.4)
    return bx, dy, snap

# ===================== shared: a tiny two-room panel (pictogram person + balloon) =====================
def panel(c, t, box, xs, a=1.0, door=True, ts=None, label_txt=None, back=None):
    """box: panel; xs = (t0, t1, xa, xb) walk; back = (t2, t3) walk back to xa. Clipped to the panel."""
    x0, y0, x1, y1 = box
    fl = y1 - 34; lintel = fl - 190; wall = (x0 + x1) / 2 - 22
    t0, t1, xa, xb = xs
    def px(tt):
        x = xa + (xb - xa) * einout(ramp(tt, t0, t1))
        if back: x += (xa - xb) * einout(ramp(tt, back[0], back[1]))
        return x
    def f(cx):
        PR.rr(cx, x0, y0, x1, y1, 22); cx.save(); cx.clip()
        cx.rectangle(x0, y0, x1 - x0, y1 - y0); PR.fill(cx, WALL_L if not door else WALL_L)
        if door: cx.rectangle(wall + 44, y0, x1 - wall, y1 - y0); PR.fill(cx, WALL_K)
        cx.rectangle(x0, fl, x1 - x0, y1 - fl); PR.fill(cx, (196, 164, 126))
        if door: PR.partition(cx, wall, wall + 44, y0, lintel, fl, HEADER, door_open=.8)
        x = px(t); bob = 3 * math.sin(t * 7) * (0 < ramp(t, t0, t1) < 1)
        PR.mini_person(cx, x, fl + bob, 1.35)
        ax, ay = x, fl - 160 + bob
        bx, dy, snap = balloon_path(px, t, wall if door else None, 38, .2, ts, rise=260)
        by = ay - 135 + 4 * math.sin(t * 2) + dy
        ba = 1 - ramp(t, (ts or 1e9) + .5, (ts or 1e9) + 1.3)
        PR.thought_balloon(cx, bx, by, 38, None if snap else (ax, ay - 4), YEL, ba, snap, scissor_icon, sway=t)
        cx.restore()
        PR.rr(cx, x0, y0, x1, y1, 22); PR.stroke(cx, LINE, 3)
    PR.patch(c.img, (x0 - 4, y0 - 4, x1 + 4, y1 + 4), f, a)

# ===================== 0. cold open: in the kitchen, the thought has floated off =====================
def s_open(c):
    t, d, A = c.t, c.d, c.A
    Q = "Ever walked into a room and forgotten why you came in?"
    T = c.times("ever walked into a room and forgotten why you came in")
    def room(cx):
        PR.room(cx, 1080, 560, 1540, 1920, wall=WALL_L)
        cx.rectangle(470, 560, 610, 980); PR.fill(cx, WALL_K)
        PR.wall_tiles(cx, 560, 760, 1080, 1100, 70)
        PR.partition(cx, 430, 490, 560, 1040, 1540, HEADER, door_open=1)
        PR.fridge(cx, 830, 760, 220, 760)
        PR.sofa(cx, -120, 1200, 420, 250, (150, 120, 96))
        # the thought, string snapped, drifting up out of reach
        k = t
        PR.thought_balloon(cx, 330 + 8 * math.sin(k * 1.3), 920 - 60 * k, 62, None, YEL, 1 - ramp(t, 2.6, 3.4), .6 + .1 * k, scissor_icon, sway=k)
    PR.patch(c.img, (0, 540, 1080, 1920), room, A)
    f = F("serif", 66)
    lay = layout(Q, f, 512, 300, 800, 84, "center")
    highlight(d, rects(lay, 6, 6), ease(ramp(t, T[6], T[6] + .35)), 70, a=A)
    words(d, lay, f, t, A, wtimes=T)
    dan = Track(dict(x=640, y=1980, s=1.05, seed=2, **P("relaxed", lookx=.8, turn=.3, looky=-.1)), [
        (T[6], P("scratch", lookx=-.4, turn=-.15, looky=-.5, brow=1.1, mopen=.25), .5),
        (T[10] + .2, dict(mopen=0, sad=.2), .4)])
    st = cstate(dan, t)
    PR.patch(c.img, (700, 1100, 960, 1400), lambda cx: PR.question(cx, 860, 1250, 1.3 * E(t, T[6], .4), INK), A * E(t, T[6], .3))
    c.chars([("dan", st)])

# ===================== 1. 2006: the virtual building =====================
PLAN = (190, 720, 890, 1100)
def s_study(c):
    t, d, A = c.t, c.d, c.A
    text(d, (CX, 380), "2006", F("serifb", 150), INK, A * E(t, c.at("2006") - .1), "ms")
    label(d, (CX, 450), "psychologist", A * E(t, c.at("psychologist") - .1), GREY, 24, "ms")
    text(d, (CX, 530), "Gabriel Radvansky", F("serif", 60), INK, A * E(t, c.at("gabriel") - .1), "ms")
    label(d, (CX, 585), "+ a colleague", A * E(t, c.at("colleague") - .1), GREY, 22, "ms")
    tv = c.at("virtual"); tp = c.at("people"); tq = c.at("quizzed")
    km = EB(t, tv - .3, .55)
    x0, y0, x1, y1 = PLAN
    t0, t1 = c.at("from room"), c.at("holding") + .2
    def px(tt): return x0 + 80 + (x1 - x0 - 160) * einout(ramp(tt, t0, t1))
    def f(cx):
        PR.rr(cx, x0 - 50, y0 - 50, x1 + 50, y1 + 60, 26); PR.fill(cx, (60, 58, 56))
        PR.floor_plan(cx, x0, y0, x1, y1, 3, 90)
        cx.move_to(CX - 60, y1 + 60); cx.line_to(CX - 90, y1 + 130); cx.line_to(CX + 90, y1 + 130); cx.line_to(CX + 60, y1 + 60); cx.close_path(); PR.fill(cx, (60, 58, 56))
        if t > tp - .2:
            x = px(t); cy = (y0 + y1) / 2 + 10 * math.sin(ramp(t, t0, t1) * 18)
            ka = E(t, tp - .2, .3)
            # dotted trail
            cx.set_dash([6, 10]); cx.move_to(x0 + 80, (y0 + y1) / 2); cx.line_to(x, (y0 + y1) / 2); PR.stroke(cx, GREY, 3, ka * .7); cx.set_dash([])
            cx.arc(x, cy, 26, 0, 2 * math.pi); PR.fill(cx, GREEN, ka)
            carry = E(t, c.at("objects") - .1, .3)
            PR.rr(cx, x + 16, cy - 46, x + 50, cy - 12, 4); PR.fill(cx, YEL, ka * carry)
            PR.rr(cx, x + 16, cy - 46, x + 50, cy - 12, 4); PR.stroke(cx, (160, 126, 56), 3, ka * carry)
    PR.patch(c.img, (x0 - 60, y0 - 60, x1 + 60, y1 + 140), f, A * min(1, km * 1.5))
    label(d, (CX, 1290), "a virtual building", A * E(t, tv - .1) * (1 - E(t, tq - .3)), GREY, 24, "ms")
    if t > tq - .2:
        a = A * E(t, tq - .2)
        card(d, (150, 1240, 930, 1420), a)
        text(d, (CX, 1350), "“What are you holding?”", F("serifi", 58), INK, a, "ms", bg=CARD)

# ===================== 2. the result: doorway vs same distance =====================
def s_result(c):
    t, d, A = c.t, c.d, c.A
    T = c.times("walking through a doorway made them forget more than walking the same distance inside one room")
    s = "Walking through a doorway made them forget more than walking the same distance inside one room."
    sentence(d, t, A, s, T, 330, 56, hl=(3, 3), ul=(6, 7, RED))
    tA0, tA1 = T[0] - .2, T[6]
    panel(c, t, (120, 640, 950, 1010), (tA0, tA1, 220, 800), A * E(t, c.s0, .3), True, ts=T[4] + .25)
    label(d, (140, 1060), "through a doorway", A * E(t, T[3]), INK, 24)
    label(d, (930, 1060), "forgot more", A * E(t, T[6]), RED, 24, "rs")
    tB0, tB1 = T[9] - .1, T[15] + .2
    panel(c, t, (120, 1110, 950, 1480), (tB0, tB1, 220, 800), A * E(t, T[8] - .2, .3), False)
    label(d, (140, 1530), "same distance, one room", A * E(t, T[11]), INK, 24)

# ===================== 3. 2011: real rooms; walking back doesn't help =====================
def s_real(c):
    t, d, A = c.t, c.d, c.A
    text(d, (CX, 380), "2011", F("serifb", 150), INK, A * E(t, c.at("2011") - .1), "ms")
    tr = c.at("real rooms")
    label(d, (CX, 460), "real rooms, not a screen", A * E(t, tr - .1), GREY, 24, "ms")
    tb = c.at("walking back"); th = c.at("help")
    panel(c, t, (90, 560, 990, 1100), (c.at("his team") - .1, tr + .5, 240, 820), A * E(t, c.s0 + .2, .3), True,
          ts=c.at("found") + .35, back=(tb, c.at("room", tb) + .1))
    if t > tb - .2:
        arrow(d, (800, 1180), (280, 1180), ease(ramp(t, tb, c.at("room", tb) + .2)), INK, A * E(t, tb - .2), 5, 20)
        label(d, (CX, 1240), "back into room 1", A * E(t, c.at("first", tb)), INK, 24, "ms")
    stamp(d, CX, 1400, "STILL GONE", t, th - .05, RED, 80)

# ===================== 4. the name =====================
def s_name(c):
    t, d, A = c.t, c.d, c.A
    k = EB(t, c.s0 + .1, .55); oy = 60 * (1 - k); a = A * min(1, k * 2)
    card(d, (70, 420 + oy, 1010, 1120 + oy), a)
    tp = c.at("psychologists")
    label(d, (130, 500 + oy), "what psychologists call it", A * E(t, tp - .1), GREY, 22, bg=CARD)
    T1 = c.times("the location updating effect")
    f1 = F("serif", 64)
    l1 = layout("the location updating effect", f1, 130, 590 + oy, 820, 72)
    words(d, l1, f1, t, A * (1 - .45 * E(t, c.at("everyone"))), wtimes=T1, bg=CARD)
    line_p(d, (130, 650 + oy), (950, 650 + oy), ease(ramp(t, c.at("everyone") - .1, c.at("everyone") + .5)), LINE, A, 2, bg=CARD)
    label(d, (130, 720 + oy), "what everyone else calls it", A * E(t, c.at("everyone") - .1), GREY, 22, bg=CARD)
    T2 = c.times("the doorway effect")
    fh = F("serifb", 118)
    lay = layout("the doorway effect", fh, 126, 860 + oy, 880, 122)
    highlight(d, rects(lay, 1, 1), ease(ramp(t, T2[1], T2[1] + .5)), 118, a=A, bg=CARD)
    words(d, lay, fh, t, A, wtimes=T2, bg=CARD, rise=14)
    label(d, (130, 1070 + oy), "noun · memory, everyday", A * E(t, T2[-1] + .1), GREY, 20, bg=CARD)
    # under the card: a door, a balloon drifting off the top of it
    kd = E(t, T2[1] - .2, .4)
    def f(cx):
        PR.door_front(cx, CX, 1470, 150, 250, open_=.7 * ease(ramp(t, T2[1], T2[1] + .8)))
        kb = ramp(t, T2[1] + .2, c.s1)
        PR.thought_balloon(cx, CX + 140 + 30 * kb, 1230 - 70 * kb + 4 * math.sin(t * 2), 40, None, YEL, 1, .8, scissor_icon, sway=t)
    PR.patch(c.img, (300, 1150, 800, 1480), f, A * kd)

# ===================== 5. Dan and the scissors =====================
WALLX = 500; LINTEL = 1060
def dan_track(c):
    tn = c.at("needs"); tu = c.at("up"); tdn = c.at("down the hall"); tdoor = c.at("door", tdn)
    tno = c.at("nothing"); tst = c.at("staring")
    return Track(dict(x=230, y=2050, s=1.0, seed=2, **P("relaxed", smile=.2, lookx=.4, turn=.1)), [
        (tn, dict(looky=-.7, lookx=-.2, smile=.5, brow=.5), .4),
        (tu - .1, dict(y=1965, looky=-.2, lookx=.6, turn=.25), .45),
        (tdn - .1, dict(x=700, turn=.5, lookx=1, smile=.4, looky=0), tdoor - tdn + .9),
        (tno - .1, dict(smile=0, brow=1.1, mopen=.35, turn=.15, lookx=.2, looky=-.3), .4),
        (tst - .1, P("relaxed", mopen=.2, brow=.7, turn=.45, lookx=1, looky=.1, sad=.2), .4)]), tdoor

def s_dan(c):
    t, d, A = c.t, c.d, c.A
    dan, tdoor = dan_track(c)
    ts = tdoor + .05
    tsc = c.at("scissors"); tno = c.at("nothing"); tst = c.at("staring")
    st = cstate(dan, t)
    def head(tt):
        s0 = dan.at(tt); return s0["x"], s0["y"] - 515 * s0["s"]
    def room(cx):
        PR.room(cx, 1080, 560, 1540, 1920, wall=WALL_L)
        cx.rectangle(WALLX, 560, 580, 980); PR.fill(cx, WALL_K)
        PR.wall_tiles(cx, WALLX + 60, 780, 1080, 1120, 70)
        PR.window(cx, 90, 660, 260, 260)
        PR.sofa(cx, 20, 1230, 420, 250, (150, 120, 96))
        PR.fridge(cx, 860, 760, 210, 780)
        PR.partition(cx, WALLX, WALLX + 60, 560, LINTEL, 1540, HEADER, door_open=1)
        # the thought on a string
        ka = E(t, tsc - .15, .4)
        if ka > .01:
            bx, dy, snap = balloon_path(lambda tt: head(tt)[0] - 30, t, WALLX, 70, .3, ts, rise=320)
            hx, hy = head(t)
            by = min(head(t - .3)[1] - 520, 990) + 6 * math.sin(t * 2) + dy
            fade = 1 - ramp(t, ts + .6, ts + 1.6)
            PR.thought_balloon(cx, bx, by, 70 * (.4 + .6 * EB(t, tsc - .15, .5)), None if snap else (hx, hy + 10), YEL,
                               ka * fade, snap, scissor_icon, sway=t)
        if t > ts - .05 and t < ts + .4:   # the snap
            k = ramp(t, ts - .05, ts + .4)
            for i in range(6):
                ang = i * math.pi / 3
                cx.move_to(WALLX - 30 + 30 * k * math.cos(ang), LINTEL - 120 + 30 * k * math.sin(ang))
                cx.line_to(WALLX - 30 + 60 * k * math.cos(ang), LINTEL - 120 + 60 * k * math.sin(ang))
            PR.stroke(cx, INK, 4, 1 - k)
        if t > tno - .1:
            PR.question(cx, st["x"] + 170, st["y"] - 640, 1.2 * E(t, tno - .1, .4), INK)
    PR.patch(c.img, (0, 540, 1080, 1920), room, A)
    caption(d, t, A, "Dan, on the sofa.", c.at("picture") - .1, c.at("dan needs"), 360)
    caption(d, t, A, "Dan needs the scissors.", c.at("dan needs") - .05, c.at("up") - .05, 360)
    caption(d, t, A, "Up, down the hall,", c.at("up") - .05, c.at("through", c.at("up")) - .05, 360)
    caption(d, t, A, "through the kitchen door.", c.at("through", c.at("up")) - .05, tno - .5, 360)
    caption(d, t, A, "And… nothing.", tno - .4, c.at("just dan") - .1, 360)
    caption(d, t, A, "Just Dan, staring at the fridge.", c.at("just dan") - .1, None, 360)
    c.chars([("dan", st)])

def cam_dan(c):
    k = ease(ramp(c.t, c.at("staring") - .3, c.at("staring") + 1.6))
    return 1.0 + .025 * ease(c.p) + .03 * k, 0, 0

# ===================== 6. why: events and boundaries =====================
CARDS = [(80, 760, 340, 1050), (410, 760, 670, 1050), (740, 760, 1000, 1050)]
def s_why(c):
    t, d, A = c.t, c.d, c.A
    text(d, (CX, 330), "Why?", F("serifb", 110), INK, A * E(t, c.at("why") - .1), "ms")
    T1 = c.times("your brain stores life in chunks called events")
    tdw = c.at("a doorway"); tnew = c.at("so a new"); tpl = c.at("and the plan")
    sentence(d, t, A, "Your brain stores life in chunks, called events.", T1, 470, 56, t1=tdw - .05, hl=(7, 7))
    T2 = c.times("a doorway marks a boundary")
    sentence(d, t, A * E(t, tdw - .2, .2), "A doorway marks a boundary,", T2, 470, 56, t1=tnew - .05, ul=(3, 4, INK))
    T3 = c.times("so a new chunk begins")
    sentence(d, t, A * E(t, tnew - .2, .2), "so a new chunk begins,", T3, 470, 56, t1=tpl - .05, hl=(2, 3))
    T4 = c.times("and the plan from the last one gets harder to reach")
    sentence(d, t, A * E(t, tpl - .2, .2), "and the plan from the last one gets harder to reach.", T4, 470, 56, ul=(7, 9, RED))
    # event cards (film-strip of the day)
    appear = [T1[5] - .2, T1[5] + .2, T3[3] - .1]
    icons = ["sofa", "hall", "fridge"]
    kfade = E(t, T4[7], .6)
    for i, (box, ta, ic) in enumerate(zip(CARDS, appear, icons)):
        k = EB(t, ta, .5); a = A * min(1, k * 2)
        if a <= .01: continue
        oy = 40 * (1 - k); x0, y0, x1, y1 = box
        card(d, (x0, y0 + oy, x1, y1 + oy), a, edge=YEL if i == 2 else LINE)
        def f(cx, i=i, oy=oy, x0=x0, y0=y0, x1=x1, y1=y1):
            mx = (x0 + x1) / 2
            if i == 0: PR.sofa(cx, mx - 90, y1 - 150 + oy, 180, 110, (150, 120, 96))
            if i == 1: PR.door_front(cx, mx, y1 - 40 + oy, 90, 160, open_=.6)
            if i == 2: PR.fridge(cx, mx - 50, y1 - 210 + oy, 100, 180)
            if i < 2:
                ok = 1 - .75 * kfade if i == 1 else 1
                PR.thought_balloon(cx, mx + 70, y0 + 80 + oy, 32, None, mix(YEL, LINE, kfade) if i == 1 else YEL, ok * (1 if i == 1 else .55), 0, scissor_icon)
        PR.patch(c.img, (x0, y0 - 40, x1, y1 + 60), f, a)
        label(d, ((x0 + x1) / 2, y1 + oy + 50), f"event {i + 1}", a, YEL if False else GREY, 22, "ms")
    # the boundary
    kb = ease(ramp(t, T2[1] - .1, T2[4] + .3))
    if kb > 0:
        dashed(d, [(705, 700), (705, 700 + 440 * kb)], INK, A, 4, 14, 10)
        label(d, (705, 1200), "boundary", A * E(t, T2[3]), INK, 22, "ms")
    # reaching back from the new event falls short
    if t > T4[0]:
        k = ease(ramp(t, T4[0], T4[6]))
        arrow(d, (850, 1130), (850 - 260 * k, 1130), 1, RED, A, 5, 18)
        label(d, (560, 1280), "harder to reach", A * E(t, T4[7]), RED, 24, "ms")
    dan = Track(dict(x=200, y=2020, s=.95, seed=2, **P("chin", lookx=.8, turn=.3, brow=.7, looky=-.4)), [
        (tpl, dict(brow=1.1, sad=.3, mopen=.2), .4)])
    c.chars([("dan", cstate(dan, t))], a=E(t, T1[2], .4))

def cam_why(c): return push_cam(c, .025)

# ===================== 7. to be fair =====================
CHIPS = [(120, 600, 320, 740), (320, 600, 520, 740), (520, 600, 720, 740), (720, 600, 920, 740)]
def s_fair(c):
    t, d, A = c.t, c.d, c.A
    T1 = c.times("to be fair later studies haven't always found it")
    sentence(d, t, A, "To be fair, later studies haven’t always found it.", T1, 340, 58, ul=(5, 6, GREEN))
    label(d, (CX, 560), "one 2021 study · four experiments", A * E(t, T1[3] - .1), GREY, 22, "ms")
    tb = c.at("busy")
    T2 = c.times("it seems strongest when your head is already busy")
    for i, box in enumerate(CHIPS):
        ta = T1[3] + i * .35
        a = A * E(t, ta, .3)
        if a <= .01: continue
        x0, y0, x1, y1 = box; x0 += 8; x1 -= 8
        ok = i == 1
        glow = E(t, T2[2], .4) if ok else 0
        card(d, (x0, y0, x1, y1), a, edge=mix(LINE, GREEN, glow) if ok else LINE, shadow=False, r=16)
        label(d, ((x0 + x1) / 2, y0 + 40), f"exp {i + 1}", a, GREY, 18, "ms", bg=CARD)
        PR.patch(c.img, (x0, y0 + 46, x1, y1), lambda cx, x0=x0, x1=x1, ok=ok: check(cx, (x0 + x1) / 2, y0 + 96, 1.3, GREEN if ok else GREY, ok), a)
    label(d, (420, 790), "with a memory load", A * E(t, T2[5] - .1), GREEN, 20, "ms")
    sentence(d, t, A * E(t, T2[0] - .2, .2), "It seems strongest when your head is already busy.", T2, 890, 56, hl=(7, 8))
    # Dan, juggling thoughts
    dan = Track(dict(x=CX, y=2010, s=1.0, seed=2, **P("relaxed", looky=-.6, brow=.9, mopen=.2, sad=.2)), [
        (tb - .1, P("shrug", looky=-.6, brow=1.1, sad=.35, mopen=.3), .4)])
    st = cstate(dan, t)
    hx, hy = st["x"], st["y"] - 515
    kd = E(t, T2[0], .4)
    def f(cx):
        for j, (dx, dyy, ic, tj) in enumerate([(-170, -280, scissor_icon, T2[3]), (10, -340, phone_icon, T2[5]), (180, -270, talk_icon, T2[7])]):
            kj = EB(t, tj - .1, .5)
            if kj <= .01: continue
            PR.thought_balloon(cx, hx + dx + 6 * math.sin(t * 2 + j), hy + dyy + 5 * math.cos(t * 1.7 + j), 56 * kj, (hx, hy + 10), YEL, min(1, kj * 2), 0, ic, sway=t + j)
    PR.patch(c.img, (0, 900, 1080, 1700), f, A * kd)
    c.chars([("dan", st)], a=kd)

# ===================== 8. ask yourself =====================
def s_ask(c):
    t, d, A = c.t, c.d, c.A
    label(d, (CX, 280), "ask yourself", A * E(t, c.at("ask") - .1), GREY, 24, "ms")
    T = c.times("did i really forget or did i just change rooms")
    f = F("serif", 70)
    lay = layout("Did I really forget, or did I just change rooms?", f, 512, 390, 800, 86, "center")
    highlight(d, rects(lay, 8, 9), ease(ramp(t, T[8], T[9] + .4)), 70, a=A)
    words(d, lay, f, t, A, wtimes=T)
    def room(cx):
        PR.room(cx, 1080, 640, 1540, 1920, wall=WALL_L)
        cx.rectangle(WALLX + 30, 640, 580, 900); PR.fill(cx, WALL_K)
        PR.partition(cx, WALLX + 30, WALLX + 90, 640, LINTEL, 1540, HEADER, door_open=1)
        PR.thought_balloon(cx, 330 + 10 * math.sin(t * 1.1), 880 + 8 * math.sin(t * 1.7), 62, None, YEL, 1, .7, scissor_icon, sway=t)
        if t > T[8]:
            k = ease(ramp(t, T[8], T[9] + .5))
            cx.set_dash([10, 10]); cx.move_to(780, 1180); cx.curve_to(700, 980, 560, 900, 420 + 0 * k, 900)
            PR.stroke(cx, INK, 4, k); cx.set_dash([])
    PR.patch(c.img, (0, 620, 1080, 1920), room, A)
    dan = Track(dict(x=780, y=1990, s=1.0, seed=2, **P("chin", lookx=-.6, turn=-.3, brow=.8, looky=-.3)), [
        (T[8], dict(lookx=-1, looky=-.6, smile=.35, brow=.4, turn=-.4), .5)])
    c.chars([("dan", cstate(dan, t))])

# ===================== 9. end card =====================
def s_card(c):
    t, d, A = c.t, c.d, c.A
    T = c.times("there's a name for that")
    f = F("serifb", 120)
    lay = layout("There’s a Name \\n for That", f, CX, 900, 1000, 130, "center")
    highlight(d, rects(lay, 2, 2), ease(ramp(t, T[2], T[2] + .35)), 120, a=A, pad=10)
    words(d, lay, f, t, A, wtimes=T)
    label(d, (CX, 1150), "07 · the doorway effect", A * E(t, T[-1] + .2), GREY, 24, "ms")
    k = ramp(t, T[-1] + .4, c.s1)
    def f2(cx):
        PR.door_front(cx, CX, 1440, 120, 200, open_=.6)
        PR.thought_balloon(cx, CX + 100 + 20 * k, 1250 - 120 * ease(k), 34, None, YEL, 1, .8, scissor_icon, sway=t)
    PR.patch(c.img, (360, 1080, 720, 1460), f2, A * E(t, T[-1] + .2))

# ===================== sound =====================
def cues(ep):
    n = ep.narr; at = n.at
    from tnft import audio as au
    c = [(0.0, "pop", 0), (0.05, au.whoosh(1.0), -14), (at("forgotten") , "bend", -12)]
    c += [(at("in 2006") - .2, "paper"), (at("virtual") - .1, "switch", -6), (at("objects") - .1, "pop", -10),
          (at("quizzed") - .1, "pop", -8)]
    tW = at("walking through a doorway")
    c += [(tW - .2, "whoosh", -10), (at("forget", tW) - .05, "pop", -8), (at("forget", tW) + .2, au.whoosh(.8), -14),
          (at("inside", tW) - .1, "tick", -8)]
    c += [(at("in 2011") - .2, "paper"), (at("found", 21) + .3, "pop", -8), (at("walking back") - .1, au.whoosh(.6, False), -12),
          (at("help", 24) - .05, "stamp", -6)]
    c += [(at("psychologists call") - .2, "paper"), (at("everyone") - .1, "whoosh", -12), (at("doorway effect", 31) + .1, "chime", -10)]
    tD = at("picture dan")
    c += [(tD - .2, "whoosh", -10), (at("scissors", tD) - .1, au.whoosh(.4), -14), (at("up", tD) - .05, "rustle", -12),
          (at("hall", tD) - .3, "rustle", -14), (at("door", tD) + .05, "pop", -4), (at("door", tD) + .1, "bend", -12),
          (at("nothing", tD) - .1, "tick", -8), (at("fridge", tD) + .1, au.rustle(.6, 30), -18)]
    tY = at("why your")
    c += [(tY - .2, "whoosh", -10)]
    for i, dt in enumerate([at("chunks", tY) - .2, at("chunks", tY) + .2]): c.append((dt, "pop", -10))
    c += [(at("boundary", tY) - .1, "tick", -6), (at("chunk begins", tY) - .1, "pop", -8), (at("harder", tY), "bend", -12)]
    tF = at("to be fair")
    c += [(tF - .2, "whoosh", -10)] + [(at("studies", tF) + i * .35, "tick", -10) for i in range(4)]
    c += [(at("strongest", tF), "chime", -14), (at("busy", tF) - .1, "pop", -10)]
    tA = at("so ask")
    c += [(tA - .2, "whoosh", -10), (at("change", tA), "chime", -12)]
    c += [(at("name", 65) + .05, "chime", -4), (at("that", 66) + .6, "pop", -12)]
    return c

def build(fmt="vertical"):
    narr = Narration(os.path.join(HERE, "words.json"), os.path.join(HERE, "narration.mp3"))
    sc = [
        Scene("cold open", 0, s_open, push_cam, tin="cut", tout="lift"),
        Scene("2006 study", "in 2006", s_study, push_cam, tin="rise", tout="fade", lead=.3),
        Scene("doorway result", "walking through a doorway", s_result, push_cam, tin="fade", tout="fade", lead=.3),
        Scene("2011 real rooms", "in 2011", s_real, push_cam, tin="rise", tout="lift", lead=.3),
        Scene("the name", "psychologists call", s_name, push_cam, tin="fade", tout="fade", lead=.3),
        Scene("dan's scissors", "picture dan", s_dan, cam_dan, tin="zoom", tout="fade", lead=.3),
        Scene("why: events", "why your brain", s_why, cam_why, tin="rise", tout="fade", lead=.3),
        Scene("to be fair", "to be fair", s_fair, push_cam, tin="fade", tout="fade", lead=.3),
        Scene("ask yourself", "so ask yourself", s_ask, push_cam, tin="fade", tout="lift", lead=.3),
        Scene("end card", "and there's a name", s_card, tin="rise", tout="fade", lead=.2),
    ]
    return Episode("The Doorway Effect", 7, narr, sc, fmt=fmt, tail=2.8, cues=cues, music=dict(music_db=-25, duck_db=-8, sfx_db=-13))
