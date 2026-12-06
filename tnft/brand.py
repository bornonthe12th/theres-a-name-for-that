"""Series identity for "There's a Name for That": palette, type, paper, grain, safe areas, easing.
Change the look of every episode here, in one place."""
import math, os, random
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw, ImageFont

SERIES = "There's a Name for That"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "assets", "fonts")
FPS = 30

# ---------- palette ----------
PAPER = (236, 230, 217)   # page
CARD = (248, 245, 238)    # cards / posts
INK = (31, 29, 26)        # type
GREY = (120, 114, 104)    # secondary type
LINE = (205, 196, 180)    # rules, skeleton UI
YEL = (239, 200, 82)      # highlighter (the "this matters" colour)
RED = (178, 66, 52)       # distortion / error (used sparingly)
GREEN = (72, 104, 96)     # confirmation
OX = (104, 50, 42)        # archival book cloth
STRAW = [(206, 168, 88), (180, 140, 62), (222, 194, 128), (192, 154, 74)]

# ---------- formats & safe areas ----------
FORMATS = {
    # safe = region guaranteed clear of TikTok / Reels / Shorts UI (x0, y0, x1, y1)
    "vertical": dict(W=1080, H=1920, safe=(70, 230, 950, 1480)),
    "landscape": dict(W=1920, H=1080, safe=(100, 70, 1820, 1010)),
}

# ---------- type ----------
_FONT_FILES = {
    "serif": "CrimsonText-Regular.ttf", "serifb": "CrimsonText-SemiBold.ttf", "serifbb": "CrimsonText-Bold.ttf",
    "serifi": "CrimsonText-Italic.ttf", "serifbi": "CrimsonText-SemiBoldItalic.ttf",
    "sans": "Inter-Regular.otf", "sansm": "Inter-Medium.otf", "sansb": "Inter-SemiBold.otf", "sansbb": "Inter-Bold.otf",
    "mono": "IBMPlexMono-Regular.ttf", "monom": "IBMPlexMono-Medium.ttf",
}
@lru_cache(None)
def F(kind, size):
    return ImageFont.truetype(os.path.join(FONTS, _FONT_FILES[kind]), int(size))

# ---------- maths ----------
def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def ramp(t, a, b): return clamp((t - a) / (b - a)) if b > a else float(t >= a)
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def eout(x): x = clamp(x); return 1 - (1 - x) ** 3
def einout(x): x = clamp(x); return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2
def eback(x, s=1.4):
    x = clamp(x); x -= 1; return 1 + x * x * ((s + 1) * x + s)
def E(t, a, d=0.45): return eout(ramp(t, a, a + d))
def EB(t, a, d=0.5): return eback(ramp(t, a, a + d))
def mix(c1, c2, a):
    a = clamp(a); return tuple(int(round(c1[i] + (c2[i] - c1[i]) * a)) for i in range(3))
def ink(c, a, bg=PAPER): return mix(bg, c, a)

# ---------- paper & grain ----------
@lru_cache(None)
def paper(W, H, margin=140, seed=3):
    """Textured page, larger than the frame by `margin` so it can drift for parallax."""
    W2, H2 = W + 2 * margin, H + 2 * margin
    rng = np.random.default_rng(seed)
    low = np.array(Image.fromarray(rng.normal(0, 1, (H2 // 60 + 2, W2 // 60 + 2)).astype(np.float32)).resize((W2, H2), Image.BICUBIC))
    mid = np.array(Image.fromarray(rng.normal(0, 1, (H2 // 6, W2 // 6)).astype(np.float32)).resize((W2, H2), Image.BICUBIC))
    base = np.array(PAPER, np.float32)[None, None, :] + (low * 1.7 + mid * 1.2)[..., None]
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(im); r = random.Random(seed)
    for _ in range(int(900 * W2 * H2 / (1920 * 1080))):
        x, y = r.uniform(0, W2), r.uniform(0, H2); a = r.uniform(0, math.pi); l = r.uniform(6, 30)
        c = mix(PAPER, (200, 190, 170), r.uniform(0.15, 0.4)) if r.random() < .7 else mix(PAPER, (255, 252, 244), .6)
        d.line([(x, y), (x + l * math.cos(a), y + l * math.sin(a))], fill=c, width=1)
    arr = np.asarray(im).astype(np.float32)
    yy, xx = np.mgrid[0:H2, 0:W2]
    v = ((xx - W2 / 2) / (W2 / 2)) ** 2 + ((yy - H2 / 2) / (H2 / 2)) ** 2
    arr *= (1 - 0.07 * v)[..., None]
    return np.clip(arr, 0, 255).astype(np.uint8)

@lru_cache(None)
def grain(W, H, n=6, sigma=3.4):
    rng = np.random.default_rng(9)
    return [rng.normal(0, sigma, (H, W)).astype(np.int16) for _ in range(n)]
