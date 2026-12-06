"""Reusable set dressing in the series style (flat, warm, anti-aliased via cairo):
kitchen counter, sink + dirty dishes, washing machine + forgotten laundry, round mirror, pawn figures,
newsprint page, broadcast tower, spotlight. Draw into a PIL image with patch(img, box, fn)."""
import math, random, cairo, numpy as np
from PIL import Image, ImageDraw
from .brand import *

def rgb(c): return tuple(v / 255 for v in c)
WOOD = (196, 160, 118); WOOD_D = (160, 124, 88); CAB = (224, 214, 196); CAB_D = (196, 184, 162)
WHITE = (246, 243, 236); METAL = (170, 176, 182); METAL_D = (120, 126, 132); TILE = (228, 222, 208)

def patch(img, box, fn, a=1.0):
    """Run fn(ctx) on an anti-aliased cairo surface covering box (screen coords) and composite it."""
    if a <= .01: return
    x0, y0, x1, y1 = [int(v) for v in box]
    x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(img.width, x1), min(img.height, y1)
    if x1 <= x0 or y1 <= y0: return
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, x1 - x0, y1 - y0)
    c = cairo.Context(surf); c.translate(-x0, -y0)
    c.push_group(); fn(c); c.pop_group_to_source(); c.paint_with_alpha(a)
    surf.flush()
    buf = np.ndarray((y1 - y0, surf.get_stride() // 4, 4), np.uint8, surf.get_data())[:, :x1 - x0]
    al = buf[..., 3:4].astype(np.float32) / 255
    if al.max() <= 0: return
    reg = np.asarray(img.crop((x0, y0, x1, y1))).astype(np.float32)
    out = reg * (1 - al) + buf[..., [2, 1, 0]].astype(np.float32)
    img.paste(Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)), (x0, y0))

def rr(c, x0, y0, x1, y1, r):
    r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
    c.new_sub_path(); c.arc(x1 - r, y0 + r, r, -math.pi / 2, 0); c.arc(x1 - r, y1 - r, r, 0, math.pi / 2)
    c.arc(x0 + r, y1 - r, r, math.pi / 2, math.pi); c.arc(x0 + r, y0 + r, r, math.pi, 1.5 * math.pi); c.close_path()

def fill(c, col, a=1.0): c.set_source_rgba(*rgb(col), a); c.fill()
def stroke(c, col, w, a=1.0): c.set_source_rgba(*rgb(col), a); c.set_line_width(w); c.stroke()

# ---------------- kitchen ----------------
def wall_tiles(c, x0, y0, x1, y1, size=70):
    c.rectangle(x0, y0, x1 - x0, y1 - y0); fill(c, TILE)
    c.set_source_rgba(*rgb((210, 202, 186)), 1); c.set_line_width(2)
    y = y0
    while y <= y1: c.move_to(x0, y); c.line_to(x1, y); y += size
    x = x0
    while x <= x1: c.move_to(x, y0); c.line_to(x, y1); x += size
    c.stroke()

def counter(c, x0, x1, y, depth=26, cab_h=420, doors=3):
    c.rectangle(x0, y + depth, x1 - x0, cab_h); fill(c, CAB)
    w = (x1 - x0) / doors
    for i in range(doors):
        rr(c, x0 + i * w + 14, y + depth + 22, x0 + (i + 1) * w - 14, y + depth + cab_h - 10, 8); stroke(c, CAB_D, 3)
        c.move_to(x0 + (i + .5) * w - 26, y + depth + 70); c.line_to(x0 + (i + .5) * w + 26, y + depth + 70); stroke(c, METAL_D, 6)
    rr(c, x0 - 10, y, x1 + 10, y + depth, 6); fill(c, WOOD)
    c.move_to(x0 - 10, y + depth); c.line_to(x1 + 10, y + depth); stroke(c, WOOD_D, 3)

def sink(c, cx, y, w=300):
    # basin cut into the counter + tap
    rr(c, cx - w / 2, y + 4, cx + w / 2, y + 22, 6); fill(c, METAL_D)
    tx = cx + w * .52
    c.move_to(tx, y + 2); c.line_to(tx, y - 130); c.curve_to(tx, y - 180, tx - w * .26, y - 180, tx - w * .26, y - 138)
    stroke(c, METAL, 14)
    c.move_to(tx, y - 130); c.curve_to(tx, y - 180, tx - w * .26, y - 180, tx - w * .26, y - 138); stroke(c, (220, 224, 228), 4)
    c.arc(tx + 26, y - 14, 10, 0, 2 * math.pi); fill(c, METAL_D)

def dishes(c, cx, y, mess=1.0, seed=2, shake=0.0, t=0.0):
    """Stack of dirty plates, a mug, a pan; rises out of the sink. mess 0..1 controls how many."""
    r = random.Random(seed)
    n = int(2 + 6 * mess)
    for i in range(n):
        px = cx - 20 + r.uniform(-18, 18) + (math.sin(t * 40 + i) * shake * 3 if shake else 0)
        py = y - 4 - i * 15; rx = 112 - i * 4; ry = 20
        c.save(); c.translate(px, py); c.rotate(r.uniform(-.06, .06)); c.scale(1, ry / rx)
        c.arc(0, 0, rx, 0, 2 * math.pi); c.restore(); fill(c, (240, 236, 228))
        c.save(); c.translate(px, py); c.scale(1, ry / rx); c.arc(0, 0, rx, 0, 2 * math.pi); c.restore(); stroke(c, (176, 168, 152), 2.5)
        c.save(); c.translate(px, py); c.scale(1, ry / rx); c.arc(0, 0, rx * .62, 0, 2 * math.pi); c.restore(); stroke(c, (206, 198, 182), 2)
        for _ in range(3):  # food smears
            c.arc(px + r.uniform(-70, 70), py + r.uniform(-6, 6), r.uniform(3, 7), 0, 2 * math.pi); fill(c, (170, 120, 70), .55)
    top = y - 4 - n * 15
    if mess > .3:   # mug
        mx = cx + 70; rr(c, mx - 30, top - 52, mx + 30, top + 6, 8); fill(c, (164, 92, 72))
        c.arc(mx + 36, top - 24, 16, -1.3, 1.3); stroke(c, (164, 92, 72), 8)
    if mess > .6:   # pan handle sticking out
        c.save(); c.translate(cx - 120, top + 18); c.rotate(-.55)
        rr(c, -10, -14, 200, 14, 10); fill(c, (60, 60, 64)); c.restore()

def washer(c, x0, y0, w=300, h=330, laundry=1.0, door=0.0, stink=0.0, t=0.0):
    rr(c, x0, y0, x0 + w, y0 + h, 18); fill(c, WHITE); rr(c, x0, y0, x0 + w, y0 + h, 18); stroke(c, (196, 188, 172), 3)
    c.rectangle(x0 + 2, y0 + 2, w - 4, 52); fill(c, (232, 228, 220))
    c.arc(x0 + w - 44, y0 + 28, 14, 0, 2 * math.pi); fill(c, METAL)
    for i in range(3): rr(c, x0 + 22 + i * 34, y0 + 20, x0 + 46 + i * 34, y0 + 34, 4); fill(c, (200, 194, 182))
    cx, cy, R = x0 + w / 2, y0 + 54 + (h - 54) / 2, (h - 54) * .38
    c.arc(cx, cy, R + 14, 0, 2 * math.pi); fill(c, METAL)
    c.arc(cx, cy, R, 0, 2 * math.pi); fill(c, (78, 88, 98))
    if laundry > 0:
        c.save(); c.arc(cx, cy, R, 0, 2 * math.pi); c.clip()
        r = random.Random(5)
        for k in range(int(9 * laundry)):
            col = r.choice([(110, 140, 170), (190, 110, 90), (230, 220, 200), (120, 150, 110), (200, 170, 90)])
            a = r.uniform(0, 2 * math.pi); d = r.uniform(0, R * .6)
            c.save(); c.translate(cx + math.cos(a) * d, cy + R * .35 + math.sin(a) * d * .4); c.rotate(r.uniform(0, 3))
            c.scale(1, .55); c.arc(0, 0, r.uniform(26, 44), 0, 2 * math.pi); c.restore(); fill(c, col)
        c.restore()
    c.arc(cx, cy, R, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, .12); c.fill()
    c.arc(cx - R * .35, cy - R * .4, R * .25, 3.6, 5.2); stroke(c, (255, 255, 255), 5, .5)
    if stink > 0:   # wavy "two days" lines rising from the door
        for i in range(3):
            xx = cx - 50 + i * 50; ph = t * 3 + i
            c.move_to(xx, y0 - 10)
            for k in range(1, 9):
                c.line_to(xx + 9 * math.sin(ph + k * .9), y0 - 10 - k * 11 * stink)
            stroke(c, (130, 150, 110), 4, .7 * stink)

def window(c, x0, y0, w, h):
    rr(c, x0, y0, x0 + w, y0 + h, 8); fill(c, (200, 220, 226))
    rr(c, x0, y0, x0 + w, y0 + h, 8); stroke(c, WHITE, 14)
    c.move_to(x0 + w / 2, y0); c.line_to(x0 + w / 2, y0 + h); c.move_to(x0, y0 + h / 2); c.line_to(x0 + w, y0 + h / 2); stroke(c, WHITE, 10)

# ---------------- other props ----------------
def mirror(c, cx, cy, R):
    c.arc(cx + 6, cy + 10, R + 22, 0, 2 * math.pi); fill(c, (200, 190, 172))
    c.arc(cx, cy, R + 22, 0, 2 * math.pi); fill(c, (176, 140, 96))
    c.arc(cx, cy, R + 8, 0, 2 * math.pi); fill(c, (204, 170, 120))

def mirror_glint(c, cx, cy, R):
    c.arc(cx - R * .1, cy - R * .1, R * .78, 3.5, 4.4); stroke(c, (255, 255, 255), 8, .55)

def pawn(c, x, y, s, col, a=1.0):
    c.arc(x, y - 120 * s, 30 * s, 0, 2 * math.pi); fill(c, col, a)
    c.move_to(x - 48 * s, y); c.curve_to(x - 46 * s, y - 60 * s, x - 26 * s, y - 88 * s, x, y - 88 * s)
    c.curve_to(x + 26 * s, y - 88 * s, x + 46 * s, y - 60 * s, x + 48 * s, y); c.close_path(); fill(c, col, a)

def tower(c, x, y, h, t=0.0, waves=1.0, col=(60, 58, 56)):
    c.move_to(x - h * .18, y); c.line_to(x, y - h); c.line_to(x + h * .18, y); stroke(c, col, 6)
    for k in range(1, 6):
        yy = y - h * k / 6; ww = h * .18 * (1 - k / 6)
        c.move_to(x - ww, yy); c.line_to(x + ww, yy); stroke(c, col, 4)
    c.move_to(x - h * .12, y - h * .66); c.line_to(x + h * .09, y - h * .33); c.move_to(x + h * .12, y - h * .66); c.line_to(x - h * .09, y - h * .33)
    stroke(c, col, 3)
    c.arc(x, y - h - 10, 12, 0, 2 * math.pi); fill(c, RED)
    for i in range(4):
        ph = (t * .9 + i / 4) % 1.0
        rad = 40 + ph * h * .9
        c.arc(x, y - h - 10, rad, -2.6, -.55); stroke(c, RED, 5, (1 - ph) * .8 * waves)

def spotlight(img, apex, target, width, a=1.0, col=(255, 238, 176)):
    """Soft cone of light from apex to a target point (PIL, additive-looking blend)."""
    if a <= .01: return
    ax, ay = apex; tx, ty = target
    ang = math.atan2(ty - ay, tx - ax); L = math.hypot(tx - ax, ty - ay) + 60
    nx, ny = -math.sin(ang), math.cos(ang)
    pts = [(ax + nx * 18, ay + ny * 18), (ax - nx * 18, ay - ny * 18),
           (ax + math.cos(ang) * L - nx * width, ay + math.sin(ang) * L - ny * width),
           (ax + math.cos(ang) * L + nx * width, ay + math.sin(ang) * L + ny * width)]
    m = Image.new("L", img.size, 0); md = ImageDraw.Draw(m)
    md.polygon(pts, fill=int(120 * a))
    md.ellipse((tx - width * 1.1, ty - width * .45, tx + width * 1.1, ty + width * .45), fill=int(185 * a))
    from PIL import ImageFilter
    m = m.filter(ImageFilter.GaussianBlur(14))
    img.paste(Image.new("RGB", img.size, col), (0, 0), m)

def newsprint(d, box, a, seed=4, cols=3, title_h=0):
    """Generic aged newspaper page: column rules and grey text lines (no real masthead)."""
    if a <= .01: return
    x0, y0, x1, y1 = box
    paper_ = (232, 222, 196)
    d.rectangle((x0 + 8, y0 + 12, x1 + 8, y1 + 12), fill=ink((196, 184, 160), a))
    d.rectangle(box, fill=ink(paper_, a))
    r = random.Random(seed)
    cw = (x1 - x0 - 60) / cols
    for ci in range(cols):
        cx0 = x0 + 30 + ci * cw; cx1 = cx0 + cw - 22
        y = y0 + 40 + title_h
        while y < y1 - 30:
            w = (cx1 - cx0) * (r.uniform(.6, 1) if r.random() < .15 else 1)
            d.rectangle((cx0, y, cx0 + w, y + 7), fill=ink((150, 140, 120), a * .75, ))
            y += 19
        if ci < cols - 1: d.line([(cx1 + 11, y0 + 30 + title_h), (cx1 + 11, y1 - 24)], fill=ink((170, 160, 140), a), width=2)

# ---------------- stage, beach, cameras (ep04) ----------------
SAND = (222, 204, 170); SAND_D = (204, 184, 146); SEA = (150, 176, 184); SEA_D = (126, 154, 164)

def beach(c, W, sea_top, sand_top, H, t=0.0):
    c.rectangle(0, sea_top, W, sand_top - sea_top + 40); fill(c, SEA)
    for i in range(4):   # gentle waves
        y = sea_top + 30 + i * 42; ph = t * .8 + i
        c.move_to(0, y)
        for x in range(0, W + 40, 40): c.line_to(x, y + 6 * math.sin(x / 70 + ph))
        stroke(c, SEA_D, 3, .6)
    c.move_to(0, sand_top)
    for x in range(0, W + 40, 40): c.line_to(x, sand_top + 10 * math.sin(x / 120 + t * .6))
    c.line_to(W, H); c.line_to(0, H); c.close_path(); fill(c, SAND)
    r = random.Random(3)
    for _ in range(140):
        c.arc(r.uniform(0, W), r.uniform(sand_top + 30, H), r.uniform(1.5, 3.5), 0, 2 * math.pi); fill(c, SAND_D, .7)

def bottle(c, x, y, s=1.0, rot=0.0, col=(150, 196, 210)):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    rr(c, -14, -50, 14, 20, 8); fill(c, col, .9); rr(c, -14, -50, 14, 20, 8); stroke(c, (110, 150, 170), 2)
    rr(c, -7, -66, 7, -48, 3); fill(c, col, .9); rr(c, -8, -74, 8, -64, 2); fill(c, (60, 110, 160))
    c.rectangle(-14, -26, 28, 18); fill(c, (240, 236, 228), .9)
    c.restore()

def can(c, x, y, s=1.0, rot=0.0, col=(178, 66, 52)):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    rr(c, -16, -22, 16, 22, 5); fill(c, col); c.rectangle(-16, -6, 32, 8); fill(c, (230, 226, 218)); c.restore()

def bin_bag(c, x, y, s=1.0, fullness=1.0):
    c.save(); c.translate(x, y); c.scale(s, s * (.6 + .4 * fullness))
    c.move_to(-12, -110); c.curve_to(-60, -80, -80, 20, -40, 40); c.curve_to(-10, 56, 30, 56, 50, 36)
    c.curve_to(84, 0, 60, -80, 12, -110); c.close_path(); fill(c, (62, 66, 72))
    c.move_to(-6, -110); c.line_to(-14, -132); c.move_to(6, -110); c.line_to(16, -130); stroke(c, (62, 66, 72), 6)
    c.move_to(-30, -50); c.curve_to(-40, -10, -30, 20, -20, 30); stroke(c, (100, 106, 112), 3, .6)
    c.restore()

def camera(c, x, y, s=1.0, face=1, rec=True, t=0.0):
    """Press camera on a tripod; face=1 points right, -1 left. (x, y) = tripod foot centre."""
    c.save(); c.translate(x, y); c.scale(s * face, s)
    for dx in (-60, 0, 60): c.move_to(0, -170); c.line_to(dx, 0)
    stroke(c, (60, 60, 64), 6)
    rr(c, -70, -250, 60, -165, 12); fill(c, (52, 54, 58))
    rr(c, 40, -235, 110, -180, 8); fill(c, (40, 42, 46))
    c.arc(110, -207, 26, 0, 2 * math.pi); fill(c, (70, 74, 80)); c.arc(110, -207, 15, 0, 2 * math.pi); fill(c, (120, 140, 160))
    rr(c, -40, -280, 20, -250, 6); fill(c, (70, 72, 76))
    if rec and (int(t * 2) % 2 == 0): c.arc(-48, -232, 8, 0, 2 * math.pi); fill(c, RED)
    c.restore()

def flash(c, x, y, p, s=1.0):
    """Camera flash burst, p = 0..1 through the flash."""
    if not 0 < p < 1: return
    a = (1 - p) ** 1.5; R = (30 + 140 * p) * s
    g = cairo.RadialGradient(x, y, 0, x, y, R)
    g.add_color_stop_rgba(0, 1, 1, 1, .95 * a); g.add_color_stop_rgba(1, 1, 1, 1, 0)
    c.set_source(g); c.arc(x, y, R, 0, 2 * math.pi); c.fill()
    for k in range(8):
        ang = k * math.pi / 4; c.move_to(x + math.cos(ang) * R * .4, y + math.sin(ang) * R * .4)
        c.line_to(x + math.cos(ang) * R * .9, y + math.sin(ang) * R * .9)
    stroke(c, (255, 250, 220), 4, a)

def stage_lamp(c, x, y, on=1.0, ang=0.0, s=1.0):
    """Theatre spotlight fixture hanging from a bar; on = 0..1 lens glow."""
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(-90, -40); c.line_to(90, -40); stroke(c, (60, 60, 64), 8)
    c.move_to(0, -40); c.line_to(0, -10); stroke(c, (60, 60, 64), 6)
    c.rotate(ang)
    rr(c, -34, -14, 34, 70, 10); fill(c, (46, 48, 52))
    c.save(); c.translate(0, 70); c.scale(1, .45); c.arc(0, 0, 34, 0, 2 * math.pi); c.restore()
    fill(c, mix((90, 90, 90), (255, 236, 170), on))
    c.restore()

def amphitheatre(c, cx, y, R, rows=6):
    for i in range(rows):
        r_ = R - i * R * .12
        c.arc(cx, y, r_, math.pi * 1.0, math.pi * 2.0); stroke(c, (196, 182, 156), 10 - i)
    c.rectangle(cx - R * .5, y - 8, R, 30); fill(c, (206, 192, 166))
    for k in (-1, 1):
        x = cx + k * R * .62
        c.rectangle(x - 16, y - R * .55, 32, R * .55); fill(c, (214, 202, 178))
        c.rectangle(x - 26, y - R * .58, 52, 14); fill(c, (200, 188, 162))

def magazine(c, x0, y0, w, h, col=(178, 66, 52)):
    """Generic weekly magazine cover — deliberately no real masthead."""
    rr(c, x0 + 10, y0 + 14, x0 + w + 10, y0 + h + 14, 6); fill(c, (196, 184, 160))
    rr(c, x0, y0, x0 + w, y0 + h, 6); fill(c, (244, 238, 226))
    c.rectangle(x0, y0, w, h * .16); fill(c, col)
    c.rectangle(x0 + w * .08, y0 + h * .05, w * .6, h * .06); fill(c, (244, 238, 226), .85)
    c.rectangle(x0 + w * .08, y0 + h * .24, w * .84, h * .40); fill(c, (214, 200, 176))
    c.arc(x0 + w * .5, y0 + h * .40, w * .14, 0, 2 * math.pi); fill(c, (190, 172, 146))
    for i in range(5):
        c.rectangle(x0 + w * .08, y0 + h * (.70 + i * .055), w * (.84 if i % 2 == 0 else .6), h * .022); fill(c, (150, 140, 120), .7)

def icon(c, kind, x, y, s=1.0, col=(60, 58, 56)):
    c.save(); c.translate(x, y); c.scale(s, s)
    if kind == "podium":
        c.move_to(-50, 60); c.line_to(-36, -30); c.line_to(36, -30); c.line_to(50, 60); c.close_path(); fill(c, col)
        c.rectangle(-60, -46, 120, 18); fill(c, col); c.move_to(20, -46); c.line_to(34, -86); stroke(c, col, 6)
        c.arc(36, -90, 8, 0, 2 * math.pi); fill(c, col)
    elif kind == "phone":
        rr(c, -38, -70, 38, 70, 12); stroke(c, col, 7); c.arc(0, 56, 5, 0, 2 * math.pi); fill(c, col)
        c.save(); c.translate(0, -6); c.scale(.9, .9)
        c.arc(-11, -6, 11, 0, 2 * math.pi); c.arc(11, -6, 11, 0, 2 * math.pi); fill(c, RED)
        c.move_to(-21, 0); c.line_to(21, 0); c.line_to(0, 24); c.close_path(); fill(c, RED); c.restore()
    elif kind == "desk":
        rr(c, -48, -50, 48, 14, 6); stroke(c, col, 7); c.move_to(-70, 30); c.line_to(70, 30); stroke(c, col, 8)
        c.move_to(-60, 30); c.line_to(-60, 70); c.move_to(60, 30); c.line_to(60, 70); stroke(c, col, 7)
    elif kind == "friends":
        for dx in (-30, 30):
            c.arc(dx, -30, 20, 0, 2 * math.pi); fill(c, col)
            c.move_to(dx - 36, 50); c.curve_to(dx - 34, 0, dx + 34, 0, dx + 36, 50); c.close_path(); fill(c, col)
    elif kind == "talk":
        rr(c, -64, -56, 26, 6, 14); fill(c, col); c.move_to(-44, 4); c.line_to(-54, 26); c.line_to(-24, 4); fill(c, col)
        rr(c, -10, -16, 70, 44, 14); stroke(c, col, 6)
    c.restore()

# ---------------- rooms, furniture that can go "shabby" (ep05) ----------------
SCARLET = (176, 38, 42); GOLD = (196, 160, 72)

def dull(col, k):
    """Desaturate & darken a colour by k (0..1): how 'shabby' it now looks."""
    l = .3 * col[0] + .59 * col[1] + .11 * col[2]
    g = (l * .92 + 8, l * .9 + 6, l * .86 + 4)
    return tuple(int(col[i] + (g[i] - col[i]) * k) for i in range(3))

def wear(c, x0, y0, x1, y1, k, seed=1):
    """Scuffs and a crack line when k > 0."""
    if k <= .05: return
    r = random.Random(seed)
    for _ in range(6):
        x, y = r.uniform(x0, x1), r.uniform(y0, y1)
        c.arc(x, y, r.uniform(5, 12), 0, 2 * math.pi); fill(c, (90, 80, 70), .25 * k)
    x, y = r.uniform(x0, (x0 + x1) / 2), y0 + 6
    c.move_to(x, y)
    for i in range(5): x += r.uniform(-14, 22); y += (y1 - y0) / 6; c.line_to(x, y)
    stroke(c, (80, 70, 60), 2.5, .6 * k)

def room(c, W, wall_top, floor_y, H, wall=(226, 214, 196), floor=(196, 164, 126)):
    c.rectangle(0, wall_top, W, floor_y - wall_top); fill(c, wall)
    c.rectangle(0, floor_y, W, H - floor_y); fill(c, floor)
    for i in range(9):
        c.move_to(0, floor_y + 18 + i * (H - floor_y) / 9 * 1.0); c.line_to(W, floor_y + 18 + i * (H - floor_y) / 9); stroke(c, dull(floor, .3), 2, .4)
    c.rectangle(0, floor_y - 14, W, 14); fill(c, (236, 228, 214))

def sofa(c, x0, y0, w, h, col, k=0.0, seed=2):
    col = dull(col, k)
    rr(c, x0, y0 + h * .2, x0 + w, y0 + h * .95, 26); fill(c, col)
    rr(c, x0 + w * .08, y0, x0 + w * .92, y0 + h * .55, 22); fill(c, dull(col, .15) if k < .5 else col)
    for i in range(3):
        rr(c, x0 + w * (.1 + i * .27), y0 + h * .45, x0 + w * (.1 + i * .27) + w * .26, y0 + h * .72, 14); fill(c, mix(col, (255, 255, 255), .08))
    for sx in (x0 - 8, x0 + w - 52):
        rr(c, sx, y0 + h * .28, sx + 60, y0 + h * .9, 22); fill(c, dull(col, .1))
    for lx in (x0 + 40, x0 + w - 56): c.rectangle(lx, y0 + h * .95, 16, h * .12); fill(c, (90, 70, 52))
    wear(c, x0 + 40, y0 + h * .3, x0 + w - 40, y0 + h * .8, k, seed)

def coffee_table(c, x0, y0, w, col, k=0.0, modern=False):
    col = dull(col, k)
    if modern:
        c.save(); c.translate(x0 + w / 2, y0 + 22); c.scale(1, .28); c.arc(0, 0, w / 2, 0, 2 * math.pi); c.restore(); fill(c, col)
        for lx in (x0 + w * .3, x0 + w * .7): c.rectangle(lx - 5, y0 + 30, 10, 70); fill(c, GOLD)
    else:
        c.rectangle(x0, y0, w, 26); fill(c, col)
        for lx in (x0 + 14, x0 + w - 30): c.rectangle(lx, y0 + 26, 16, 70); fill(c, dull(col, .2))
        wear(c, x0, y0, x0 + w, y0 + 26, k, 5)

def curtains_win(c, x0, y0, w, h, col, k=0.0):
    rr(c, x0 + 30, y0 + 20, x0 + w - 30, y0 + h - 10, 6); fill(c, (200, 220, 226))
    col = dull(col, k)
    c.move_to(x0 - 10, y0); c.line_to(x0 + w + 10, y0); stroke(c, (100, 84, 64), 8)
    for side in (0, 1):
        xa = x0 if side == 0 else x0 + w - 90
        c.move_to(xa, y0); c.curve_to(xa + 70, y0 + h * .4, xa + 30, y0 + h * .8, xa + 10, y0 + h + 40)
        c.line_to(xa + 90, y0 + h + 40); c.curve_to(xa + 80, y0 + h * .6, xa + 100, y0 + h * .2, xa + 90, y0); c.close_path(); fill(c, col)

def rug(c, cx, cy, w, h, col, k=0.0):
    col = dull(col, k)
    c.save(); c.translate(cx, cy); c.scale(1, h / w); c.arc(0, 0, w / 2, 0, 2 * math.pi); c.restore(); fill(c, col)
    c.save(); c.translate(cx, cy); c.scale(1, h / w); c.arc(0, 0, w / 2 - 22, 0, 2 * math.pi); c.restore(); stroke(c, mix(col, (255, 255, 255), .25), 6)
    wear(c, cx - w * .3, cy - h * .2, cx + w * .3, cy + h * .2, k, 7)

def tv(c, x0, y0, w, k=0.0, modern=False):
    h = w * (.56 if modern else .75)
    if modern:
        rr(c, x0, y0, x0 + w, y0 + h, 6); fill(c, (30, 32, 36))
        rr(c, x0 + 8, y0 + 8, x0 + w - 8, y0 + h - 8, 4); fill(c, (70, 110, 140))
    else:
        rr(c, x0, y0, x0 + w, y0 + h, 18); fill(c, dull((120, 96, 76), k))
        rr(c, x0 + 18, y0 + 18, x0 + w * .74, y0 + h - 18, 22); fill(c, dull((90, 110, 110), k))
        for i in range(2): c.arc(x0 + w * .87, y0 + h * (.3 + i * .25), 10, 0, 2 * math.pi); fill(c, (60, 56, 52))
    rr(c, x0 - 20, y0 + h + 6, x0 + w + 20, y0 + h + 90, 8); fill(c, dull((150, 118, 86), k * .6))

def floor_lamp(c, x, y, col=(230, 200, 140)):
    c.move_to(x, y); c.line_to(x, y - 380); stroke(c, (70, 66, 60), 6)
    c.move_to(x - 50, y); c.line_to(x + 50, y); stroke(c, (70, 66, 60), 8)
    c.move_to(x - 60, y - 380); c.line_to(x + 60, y - 380); c.line_to(x + 40, y - 470); c.line_to(x - 40, y - 470); c.close_path(); fill(c, col)

# --- 18th-century study ---
def bookshelf(c, x0, y0, w, h, k=0.0, elegant=False):
    wood = (120, 78, 48) if elegant else dull((130, 98, 70), k)
    c.rectangle(x0, y0, w, h); fill(c, wood)
    r = random.Random(11)
    for s in range(4):
        sy = y0 + 20 + s * (h - 30) / 4; c.rectangle(x0 + 12, sy, w - 24, (h - 30) / 4 - 16); fill(c, dull(wood, .3) if not elegant else (90, 56, 34))
        x = x0 + 18
        while x < x0 + w - 36:
            bw = r.uniform(14, 26); bh = r.uniform(.6, .95) * ((h - 30) / 4 - 20)
            col = r.choice([(140, 50, 44), (60, 80, 70), (150, 120, 70), (70, 70, 100)])
            c.rectangle(x, sy + (h - 30) / 4 - 16 - bh, bw, bh); fill(c, col if elegant else dull(col, k)); x += bw + 2
    if elegant:
        c.rectangle(x0, y0, w, h); stroke(c, GOLD, 6)
    wear(c, x0, y0, x0 + w, y0 + h, k, 13)

def armchair(c, x0, y0, w, h, k=0.0, elegant=False):
    col = (150, 34, 40) if elegant else dull((140, 120, 92), k)
    rr(c, x0 + w * .12, y0, x0 + w * .88, y0 + h * .7, 30); fill(c, col)
    rr(c, x0, y0 + h * .4, x0 + w, y0 + h * .8, 20); fill(c, dull(col, .1))
    for lx in (x0 + 20, x0 + w - 36): c.rectangle(lx, y0 + h * .8, 16, h * .2); fill(c, GOLD if elegant else (90, 70, 52))
    if elegant:
        rr(c, x0 + w * .12, y0, x0 + w * .88, y0 + h * .7, 30); stroke(c, GOLD, 5)
    wear(c, x0 + 20, y0 + 20, x0 + w - 20, y0 + h * .7, k, 17)

def desk(c, x0, y0, w, k=0.0, elegant=False):
    col = (110, 64, 40) if elegant else dull((150, 116, 84), k)
    c.rectangle(x0, y0, w, 30); fill(c, col)
    c.rectangle(x0 + 20, y0 + 30, w - 40, 70); fill(c, dull(col, .15))
    for lx in (x0 + 20, x0 + w - 40): c.rectangle(lx, y0 + 100, 20, 120); fill(c, dull(col, .2))
    if elegant:
        c.rectangle(x0, y0, w, 30); stroke(c, GOLD, 4); c.arc(x0 + w / 2, y0 + 65, 10, 0, 2 * math.pi); fill(c, GOLD)
    # inkpot + quill
    rr(c, x0 + w * .7, y0 - 34, x0 + w * .7 + 34, y0, 6); fill(c, (40, 40, 44))
    c.move_to(x0 + w * .7 + 17, y0 - 30); c.curve_to(x0 + w * .7 + 30, y0 - 90, x0 + w * .7 + 70, y0 - 140, x0 + w * .7 + 80, y0 - 150)
    stroke(c, (236, 230, 218), 7)
    wear(c, x0, y0, x0 + w, y0 + 100, k, 19)

def hanging(c, x0, y0, w, h, k=0.0, elegant=False):
    col = (120, 40, 44) if elegant else dull((150, 140, 110), k)
    c.move_to(x0 - 20, y0); c.line_to(x0 + w + 20, y0); stroke(c, GOLD if elegant else (100, 84, 64), 8)
    c.rectangle(x0, y0, w, h); fill(c, col)
    c.rectangle(x0 + 20, y0 + 20, w - 40, h - 40); stroke(c, GOLD if elegant else dull((200, 190, 160), k), 4)
    c.save(); c.translate(x0 + w / 2, y0 + h / 2); c.scale(1, .7); c.arc(0, 0, min(w, h) * .25, 0, 2 * math.pi); c.restore()
    stroke(c, GOLD if elegant else dull((200, 190, 160), k), 4)
    for i in range(int(w / 24)): c.move_to(x0 + 8 + i * 24, y0 + h); c.line_to(x0 + 8 + i * 24, y0 + h + 22)
    stroke(c, GOLD if elegant else (120, 108, 86), 3)

def gown(c, cx, y0, s=1.0, glow=0.0):
    """Scarlet dressing gown on a wooden stand. (cx, y0) = top of the stand."""
    c.save(); c.translate(cx, y0); c.scale(s, s)
    c.move_to(0, 0); c.line_to(0, 620); stroke(c, (100, 72, 48), 10)
    c.move_to(-90, 620); c.line_to(90, 620); stroke(c, (100, 72, 48), 12)
    c.move_to(-110, 40); c.line_to(110, 40); stroke(c, (100, 72, 48), 8)
    if glow > 0:
        g = cairo.RadialGradient(0, 260, 20, 0, 260, 330); g.add_color_stop_rgba(0, 1, .9, .6, .45 * glow); g.add_color_stop_rgba(1, 1, .9, .6, 0)
        c.set_source(g); c.arc(0, 260, 330, 0, 2 * math.pi); c.fill()
    c.move_to(-60, 36); c.curve_to(-150, 70, -170, 140, -170, 200); c.line_to(-130, 210); c.line_to(-120, 140)
    c.curve_to(-130, 300, -150, 440, -160, 540); c.line_to(160, 540); c.curve_to(150, 440, 130, 300, 120, 140)
    c.line_to(130, 210); c.line_to(170, 200); c.curve_to(170, 140, 150, 70, 60, 36); c.close_path(); fill(c, SCARLET)
    c.move_to(-60, 36); c.line_to(0, 200); c.line_to(60, 36); stroke(c, GOLD, 8)
    c.move_to(0, 200); c.line_to(-30, 540); stroke(c, (140, 24, 30), 4)
    c.move_to(-120, 300); c.line_to(120, 300); stroke(c, GOLD, 10)
    c.move_to(-20, 300); c.curve_to(-40, 360, -30, 400, -44, 430); stroke(c, GOLD, 6)
    c.restore()

def domino(c, x, y, h, rot=0.0, col=(244, 240, 232), dots=3):
    """Domino standing on (x, y) bottom-left pivot point; rot > 0 topples right."""
    w = h * .42
    c.save(); c.translate(x + w, y); c.rotate(rot); c.translate(-w, 0)
    rr(c, 0, -h, w, 0, 10); fill(c, col); rr(c, 0, -h, w, 0, 10); stroke(c, (60, 56, 52), 4)
    c.move_to(8, -h / 2); c.line_to(w - 8, -h / 2); stroke(c, (60, 56, 52), 3)
    for i in range(dots):
        c.arc(w / 2, -h * (.15 + .1 * i), 6, 0, 2 * math.pi); fill(c, (60, 56, 52) if col[0] > 200 else (244, 240, 232))
    c.restore()

def parcel(c, x, y, w, h):
    rr(c, x, y - h, x + w, y, 4); fill(c, (196, 160, 112)); rr(c, x, y - h, x + w, y, 4); stroke(c, (160, 124, 80), 3)
    c.rectangle(x + w * .42, y - h, w * .16, h); fill(c, (220, 200, 160))
    c.rectangle(x + 10, y - h + 12, w * .3, 18); fill(c, (240, 236, 228))

# ---------------- sunk cost (ep06): water tank, coins, Concorde, ticket, umbrella, rain ----------------
WATER = (150, 176, 184); WATER_D = (108, 136, 150); BRASS = (204, 168, 84); BRASS_D = (160, 126, 56)

def coin(c, x, y, r=34, rot=0.0, col=BRASS, a=1.0):
    """A coin seen face-on; rot squashes it horizontally (0 = round, 1 = edge-on) for a tumbling look."""
    sx = max(.12, abs(math.cos(rot * math.pi / 2)))
    c.save(); c.translate(x, y); c.scale(sx, 1)
    c.arc(0, 0, r, 0, 2 * math.pi); fill(c, col, a)
    c.arc(0, 0, r * .74, 0, 2 * math.pi); stroke(c, BRASS_D, max(2, r * .1), a)
    c.arc(0, 0, r, 0, 2 * math.pi); stroke(c, BRASS_D, max(2, r * .08), a)
    c.restore()

def tank(c, x0, y0, x1, y1, water_top, t=0.0, glass=(240, 238, 232)):
    """Glass tank in cross-section: water from water_top down to y1, a gently moving surface line."""
    c.rectangle(x0, y0, x1 - x0, y1 - y0); fill(c, glass, .35)
    c.move_to(x0, water_top)
    n = 24
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n; c.line_to(x, water_top + 6 * math.sin(i * .9 + t * 2.2))
    c.line_to(x1, y1); c.line_to(x0, y1); c.close_path()
    g = cairo.LinearGradient(0, water_top, 0, y1)
    g.add_color_stop_rgba(0, *rgb(WATER), .85); g.add_color_stop_rgba(1, *rgb(WATER_D), .95)
    c.set_source(g); c.fill()
    for i in range(3):   # light ripples
        yy = water_top + 40 + i * 36
        c.move_to(x0 + 40 + i * 50, yy); c.line_to(x0 + 140 + i * 50, yy); stroke(c, (230, 240, 242), 3, .35)
    c.move_to(x0, y0 - 10); c.line_to(x0, y1); c.line_to(x1, y1); c.line_to(x1, y0 - 10); stroke(c, (90, 96, 100), 6)

def sinking_coin(c, x, t, t0, top, floor, r=30, seed=0, drift=1.0, drop=150):
    """Coin dropped at t0 from above `top`; slows when it hits the water and settles on `floor`."""
    if t < t0: return
    rnd = random.Random(seed); dt = t - t0
    ta = .35                                   # fall through the air
    if dt < ta: y = top - drop + drop * (dt / ta) ** 2; rot = dt * 6
    else:
        k = 1 - math.exp(-(dt - ta) * 1.6)     # slow drift down through water
        y = top + (floor - r - top) * k; rot = (dt - ta) * 2.5 * (1 - k) + ta * 6
    xx = x + drift * 18 * math.sin((dt + rnd.random() * 3) * 3) * (1 - min(1, dt / 2.5))
    coin(c, xx, y, r, rot % 2)

def concorde(c, x, y, s=1.0, col=(246, 243, 236), edge=(60, 58, 56)):
    """Delta-wing supersonic airliner in side/plan silhouette, nose to the right. (x, y) = centre."""
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(-260, -6); c.line_to(210, -14); c.curve_to(250, -12, 285, -2, 300, 4)   # fuselage top + drooped nose
    c.curve_to(280, 10, 240, 14, 200, 14); c.line_to(-250, 14); c.close_path()
    c.set_source_rgba(*rgb(col), 1); c.fill_preserve(); c.set_source_rgba(*rgb(edge), 1); c.set_line_width(4); c.stroke()
    c.move_to(-30, 8); c.curve_to(-110, 40, -200, 70, -250, 80); c.line_to(-240, 14); c.close_path()   # delta wing
    c.set_source_rgba(*rgb(col), 1); c.fill_preserve(); c.set_source_rgba(*rgb(edge), 1); c.stroke()
    c.move_to(-200, -6); c.line_to(-250, -80); c.line_to(-230, -80); c.line_to(-150, -8); c.close_path()   # tail fin
    c.set_source_rgba(*rgb(col), 1); c.fill_preserve(); c.set_source_rgba(*rgb(edge), 1); c.stroke()
    for i in range(9): c.arc(160 - i * 34, -2, 3.5, 0, 2 * math.pi); fill(c, edge)
    c.restore()

def ticket(c, x0, y0, w, h, col=(250, 236, 200), edge=(170, 140, 90)):
    """Admission ticket with notched ends and a perforated stub."""
    r = h * .14
    c.new_sub_path(); c.move_to(x0, y0); c.line_to(x0 + w, y0)
    c.arc_negative(x0 + w, y0 + h / 2, r, -math.pi / 2, math.pi / 2); c.line_to(x0 + w, y0 + h)
    c.line_to(x0, y0 + h); c.arc_negative(x0, y0 + h / 2, r, math.pi / 2, -math.pi / 2); c.close_path()
    c.set_source_rgba(*rgb(col), 1); c.fill_preserve(); c.set_source_rgba(*rgb(edge), 1); c.set_line_width(3); c.stroke()
    c.set_dash([8, 7]); c.move_to(x0 + w * .74, y0 + 8); c.line_to(x0 + w * .74, y0 + h - 8); stroke(c, edge, 3); c.set_dash([])

def umbrella(c, x, y, s=1.0, col=(60, 70, 84), open_=1.0):
    """Umbrella; (x, y) = tip of the handle at the bottom. open_ 0 closed .. 1 open."""
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(0, 0); c.line_to(0, -300); stroke(c, (60, 56, 52), 7)
    c.arc_negative(-18, 0, 18, 0, math.pi); stroke(c, (60, 56, 52), 7)
    w = 40 + 200 * open_
    c.move_to(-w, -270 + 40 * (1 - open_)); c.curve_to(-w * .8, -390, w * .8, -390, w, -270 + 40 * (1 - open_))
    for i in range(4):
        xa = w - (i + 1) * 2 * w / 4; c.curve_to(xa + w / 4 + 10, -290, xa + w / 4 - 10, -290, xa, -270 + 40 * (1 - open_))
    c.close_path(); fill(c, col)
    c.restore()

def rain(c, x0, y0, x1, y1, t, density=60, k=1.0, seed=5, col=(150, 170, 186), slant=.18):
    """Falling rain streaks inside a box; k scales how hard it pours."""
    if k <= .01: return
    r = random.Random(seed)
    H = y1 - y0
    for i in range(int(density * k)):
        x = r.uniform(x0, x1); sp = r.uniform(1100, 1500); ph = r.random()
        y = y0 + ((ph * H + t * sp) % H); L = r.uniform(30, 60)
        c.move_to(x - slant * (y - y0) * .1, y); c.line_to(x - slant * (y - y0) * .1 - slant * L, y + L)
        stroke(c, col, 3, .7 * k)

# ---------------- doorway effect (ep07): doorways, tethered thought balloons, fridge, floor plans ----------------
DOOR = (184, 150, 112); DOOR_D = (140, 108, 76); FRIDGE = (234, 236, 234); FRIDGE_D = (176, 182, 184)

def partition(c, x0, x1, top, lintel, floor, wall=(214, 200, 180), trim=(246, 243, 236), door_open=1.0, leaf_side=1):
    """Cut-away interior wall between two rooms (dollhouse view): solid header from `top` down to `lintel`,
    an open doorway below it to `floor`, white door trim, and the door leaf swung open toward leaf_side."""
    c.rectangle(x0, top, x1 - x0, lintel - top); fill(c, wall)
    c.move_to(x0, top); c.line_to(x0, lintel); c.move_to(x1, top); c.line_to(x1, lintel); stroke(c, dull(wall, .3), 3)
    rr(c, x0 - 14, lintel - 16, x1 + 14, lintel + 6, 4); fill(c, trim)            # lintel trim
    for px in (x0 - 14, x1 + 2):                                                     # jambs (thin posts)
        c.rectangle(px, lintel, 12, floor - lintel); fill(c, trim, .9)
    if door_open > 0:                                                                # open leaf, seen edge-on-ish
        hx = x1 + 2 if leaf_side > 0 else x0 - 14
        w = 26 + 120 * door_open
        xa = hx + 12 if leaf_side > 0 else hx - w
        c.move_to(xa, lintel + 6); c.line_to(xa + w, lintel + 26 if leaf_side > 0 else lintel + 6)
        c.line_to(xa + w, floor - 10 if leaf_side > 0 else floor - 30); c.line_to(xa, floor - 30 if leaf_side < 0 else floor - 10)
        if leaf_side > 0: c.line_to(xa, floor - 10)
        c.close_path(); fill(c, DOOR); c.arc(xa + (w - 22 if leaf_side > 0 else 22), (lintel + floor) / 2, 7, 0, 2 * math.pi); fill(c, DOOR_D)

def door_front(c, cx, floor, w=220, h=470, col=DOOR, open_=0.0, frame=(246, 243, 236), dark=(70, 66, 62)):
    """A doorway seen from the front: frame, dark opening, door leaf that swings open (0 closed .. 1 open)."""
    x0, y0 = cx - w / 2, floor - h
    c.rectangle(x0 - 18, y0 - 18, w + 36, h + 18); fill(c, frame)
    c.rectangle(x0, y0, w, h); fill(c, dark)
    lw = w * (1 - .78 * open_)
    c.rectangle(x0, y0, lw, h); fill(c, col)
    if open_ < .9:
        for i in range(2): rr(c, x0 + lw * .14, y0 + 30 + i * h * .48, x0 + lw * .86, y0 + h * .44 + i * h * .48, 4); stroke(c, dull(col, .3), 3)
    c.arc(x0 + lw - 22, y0 + h * .52, 9, 0, 2 * math.pi); fill(c, (204, 168, 84))

def scissors(c, x, y, s=1.0, col=(60, 58, 56), open_=.35):
    """Scissors icon pointing up, centred at (x, y)."""
    c.save(); c.translate(x, y); c.scale(s, s)
    for sgn in (-1, 1):
        c.save(); c.rotate(sgn * open_ * .5)
        c.move_to(0, 0); c.line_to(sgn * 8, -70); c.line_to(sgn * -4, -6); c.close_path(); fill(c, (150, 156, 162))
        c.move_to(0, 0); c.line_to(sgn * 8, -70); stroke(c, col, 3)
        c.restore()
        c.save(); c.rotate(-sgn * open_ * .5)
        c.translate(sgn * 18, 30); c.scale(1, 1.25); c.arc(0, 0, 15, 0, 2 * math.pi); c.restore(); stroke(c, col, 7)
    c.arc(0, 0, 5, 0, 2 * math.pi); fill(c, col)
    c.restore()

def question(c, x, y, s=1.0, col=(60, 58, 56)):
    """Hand-drawn question mark centred at (x, y)."""
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(-22, -24); c.curve_to(-22, -58, 26, -60, 26, -28); c.curve_to(26, -6, 2, -4, 2, 16); stroke(c, col, 10)
    c.arc(2, 38, 7, 0, 2 * math.pi); fill(c, col)
    c.restore()

def thought_balloon(c, x, y, r, anchor=None, col=YEL, a=1.0, snap=0.0, icon=None, sway=0.0):
    """A thought as a balloon on a string. (x, y) balloon centre; anchor = (x, y) the string is tied to.
    snap 0..1: string broken (dangling, fading). icon(c, x, y, s) draws the thought inside."""
    if a <= .01: return
    c.save(); c.push_group()
    ky = y + r * 1.16
    if anchor is not None:
        ax, ay = anchor
        if snap <= 0:
            c.move_to(x, ky + 8); c.curve_to(x + 30 * math.sin(sway), (ky + ay) / 2, ax - 20, (ky + ay) / 2 + 40, ax, ay); stroke(c, (90, 84, 76), 3)
        else:   # broken string dangles from the knot
            L = 160 * (1 - .4 * snap)
            c.move_to(x, ky + 8); c.curve_to(x + 22, ky + L * .4, x - 22, ky + L * .7, x + 6 * math.sin(sway * 3), ky + L); stroke(c, (90, 84, 76), 3)
    c.save(); c.translate(x, y); c.scale(1, 1.16); c.arc(0, 0, r, 0, 2 * math.pi); c.restore(); fill(c, col)
    c.save(); c.translate(x - r * .38, y - r * .45); c.scale(.6, 1); c.arc(0, 0, r * .2, 0, 2 * math.pi); c.restore(); fill(c, (255, 252, 240), .55)
    c.move_to(x - 10, ky + 10); c.line_to(x + 10, ky + 10); c.line_to(x, ky - 4); c.close_path(); fill(c, dull(col, .25))
    if icon: icon(c, x, y, r / 80)
    c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()

def fridge(c, x0, y0, w, h, open_=0.0, t=0.0):
    rr(c, x0, y0, x0 + w, y0 + h, 18); fill(c, FRIDGE); rr(c, x0, y0, x0 + w, y0 + h, 18); stroke(c, FRIDGE_D, 4)
    c.move_to(x0 + 6, y0 + h * .36); c.line_to(x0 + w - 6, y0 + h * .36); stroke(c, FRIDGE_D, 4)
    for yy in (y0 + h * .12, y0 + h * .46):
        rr(c, x0 + 18, yy, x0 + 30, yy + h * .16, 5); fill(c, FRIDGE_D)
    for i, (dx, dy, col) in enumerate([(.55, .1, RED), (.75, .2, GREEN), (.6, .55, YEL)]):   # magnets / a note
        rr(c, x0 + w * dx, y0 + h * dy, x0 + w * dx + 34, y0 + h * dy + 40, 4); fill(c, col, .85)

def mini_person(c, x, y, s=1.0, col=(60, 58, 56)):
    """Tiny pictogram person, feet at (x, y)."""
    c.save(); c.translate(x, y); c.scale(s, s)
    c.arc(0, -98, 18, 0, 2 * math.pi); fill(c, col)
    c.move_to(-26, 0); c.curve_to(-30, -70, 30, -70, 26, 0); c.close_path(); fill(c, col)
    c.restore()

def floor_plan(c, x0, y0, x1, y1, rooms=3, door=70, col=(60, 58, 56), floor=(226, 220, 206), table=None):
    """Top-down plan of rooms in a row joined by doorways in the dividing walls."""
    c.rectangle(x0, y0, x1 - x0, y1 - y0); fill(c, floor)
    w = (x1 - x0) / rooms; cy = (y0 + y1) / 2
    c.rectangle(x0, y0, x1 - x0, y1 - y0); stroke(c, col, 10)
    for i in range(1, rooms):
        xx = x0 + i * w
        c.move_to(xx, y0); c.line_to(xx, cy - door / 2); c.move_to(xx, cy + door / 2); c.line_to(xx, y1); stroke(c, col, 8)
        c.move_to(xx, cy - door / 2); c.arc(xx, cy - door / 2, door, math.pi / 2, math.pi / 2 + .9); stroke(c, col, 2, .5)
    for i in range(rooms):
        rx = x0 + (i + .5) * w
        rr(c, rx - 34, y0 + 26, rx + 34, y0 + 62, 6); fill(c, WOOD)
