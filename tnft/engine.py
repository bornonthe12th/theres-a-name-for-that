"""Scene engine: narration-cued scenes, layered compositing (paper / graphics / characters),
camera moves with parallax, a small vocabulary of transitions, and per-scene encoding."""
import math, os, subprocess
import numpy as np
from PIL import Image, ImageDraw
from .brand import *
from . import rig

class Scene:
    """cue: first words of the scene's narration (or a time in seconds).
    draw(ctx): draws the scene. cam(ctx) -> (zoom, pan_x, pan_y) optional camera.
    tin / tout: transition in / out: 'fade' | 'cut' | 'rise' | 'zoom' | 'lift' | 'push' """
    def __init__(self, name, cue, draw, cam=None, tin="fade", tout="fade", lead=0.3):
        self.name, self.cue, self.draw, self.cam, self.tin, self.tout, self.lead = name, cue, draw, cam, tin, tout, lead

class Ctx:
    def __init__(self, ep, sc, t, s0, s1, W, H):
        self.ep, self.sc, self.t, self.s0, self.s1, self.W, self.H = ep, sc, t, s0, s1, W, H
        self.img = Image.new("RGB", (W, H), PAPER); self.d = ImageDraw.Draw(self.img)
        self.fg = []; self.A = 1.0
        self.safe = FORMATS[ep.fmt]["safe"]
    # narration lookups scoped to this scene
    def at(self, phrase, after=None): return self.ep.narr.at(phrase, self.s0 - 0.6 if after is None else after)
    def times(self, phrase, after=None): return self.ep.narr.times(phrase, self.s0 - 0.6 if after is None else after)
    def end_of(self, phrase, after=None): return self.ep.narr.end_of(phrase, self.s0 - 0.6 if after is None else after)
    @property
    def p(self): return ramp(self.t, self.s0, self.s1)   # scene progress 0..1
    def chars(self, items, a=1.0):
        """Foreground characters (own parallax layer). items: [(who, state)]"""
        for who, st in items: self.fg.append((who, st, a * self.A))
    def chars_mid(self, items, a=1.0, clip=None, box=None):
        """Characters drawn into the graphics layer (e.g. portrait medallions)."""
        if a * self.A <= .01: return
        box = box or (0, 0, self.W, self.H)
        rig.composite(self.img, items, box, a * self.A, clip=clip)

class Episode:
    def __init__(self, title, number, narr, scenes, fmt="vertical", tail=2.6, cues=None, music=None):
        self.title, self.number, self.narr, self.scenes, self.fmt = title, number, narr, scenes, fmt
        self.cues = cues or (lambda ep: []); self.music = music or {}
        F_ = FORMATS[fmt]; self.W, self.H = F_["W"], F_["H"]
        self.end = narr.end + tail
        st = []
        for i, s in enumerate(scenes):
            if i == 0: st.append(0.0)
            elif isinstance(s.cue, (int, float)): st.append(float(s.cue))
            else: st.append(narr.at(s.cue, st[-1]) - s.lead)
        self.bounds = [(st[i], st[i + 1] if i + 1 < len(st) else self.end) for i in range(len(st))]

    def scene_at(self, t):
        for i, (a, b) in enumerate(self.bounds):
            if a <= t < b: return i
        return len(self.bounds) - 1

    # ---------------- one frame ----------------
    def frame(self, n):
        W, H = self.W, self.H
        t = n / FPS; i = self.scene_at(t); sc = self.scenes[i]; s0, s1 = self.bounds[i]
        ctx = Ctx(self, sc, t, s0, s1, W, H)
        # transitions -> alpha and extra camera
        A, dz, dy = 1.0, 0.0, 0.0
        if i > 0:
            k = ramp(t, s0, s0 + .4)
            if sc.tin == "fade": A *= ease(k)
            elif sc.tin == "rise": A *= ease(k); dy += 110 * (1 - eout(k))
            elif sc.tin == "zoom": A *= ease(k); dz -= 0.08 * (1 - eout(k))
            elif sc.tin == "push": A *= ease(ramp(t, s0, s0 + .25)); dz += 0.25 * (1 - eout(ramp(t, s0, s0 + .5)))
        last = i == len(self.scenes) - 1
        k = ramp(t, s1 - (.9 if last else .35), s1)
        if sc.tout == "fade": A *= 1 - ease(k)
        elif sc.tout == "lift": A *= 1 - ease(k); dy -= 110 * ease(k)
        elif sc.tout == "push": A *= 1 - ease(ramp(t, s1 - .25, s1)); dz += 0.6 * einout(ramp(t, s1 - .5, s1))
        ctx.A = A
        if A > .005: sc.draw(ctx)
        z, px, py = (sc.cam(ctx) if sc.cam else (1 + 0.035 * ease(ctx.p), 0, 0))
        z += dz; py += dy
        # ---- composite
        M = 140
        pp = paper(W, H, M)
        ox, oy = int(clamp(M - px * .3, 0, 2 * M)), int(clamp(M - py * .3, 0, 2 * M))
        out = pp[oy:oy + H, ox:ox + W].astype(np.float32)
        g = np.asarray(ctx.img).astype(np.float32)
        a = np.clip(np.abs(g - np.array(PAPER, np.float32)).max(axis=2, keepdims=True) / 9.0, 0, 1)
        if abs(z - 1) > 1e-4 or abs(px) > .01 or abs(py) > .01:
            rgba = Image.fromarray(np.concatenate([g, a * 255], 2).astype(np.uint8), "RGBA")
            rgba = rgba.transform((W, H), Image.AFFINE, self._aff(z, px, py), resample=Image.BILINEAR)
            ga = np.asarray(rgba).astype(np.float32); g, a = ga[..., :3], ga[..., 3:] / 255.0
        out = out * (1 - a) + g * a
        fg = rig.render_layer(W, H, ctx.fg)
        if fg is not None:
            zf, pxf, pyf = 1 + (z - 1) * 1.3, px * 1.3, py * 1.3
            if abs(zf - 1) > 1e-4 or abs(pxf) > .01 or abs(pyf) > .01:
                im = Image.fromarray(fg[..., [2, 1, 0, 3]], "RGBA").transform((W, H), Image.AFFINE, self._aff(zf, pxf, pyf), resample=Image.BILINEAR)
                f = np.asarray(im).astype(np.float32)
            else:
                f = fg[..., [2, 1, 0, 3]].astype(np.float32)
            fa = f[..., 3:] / 255.0
            out = out * (1 - fa) + f[..., :3]
        out = out + grain(W, H)[(n // 2) % 6][..., None]
        return np.clip(out, 0, 255).astype(np.uint8)

    def _aff(self, z, px, py):
        W, H = self.W, self.H
        return (1 / z, 0, W / 2 - (W / 2 + px) / z, 0, 1 / z, H / 2 - (H / 2 + py) / z)

    # ---------------- output ----------------
    def still(self, t, path):
        Image.fromarray(self.frame(int(round(t * FPS)))).save(path)

    def render_scene(self, i, outdir, crf=17):
        s0, s1 = self.bounds[i]
        n0, n1 = int(round(s0 * FPS)), int(round(s1 * FPS))
        tmp, out = f"{outdir}/s{i:02d}.tmp.mp4", f"{outdir}/s{i:02d}.mp4"
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{self.W}x{self.H}", "-r", str(FPS),
                              "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf), "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        for n in range(n0, n1): p.stdin.write(self.frame(n).tobytes())
        p.stdin.close()
        if p.wait() == 0: os.replace(tmp, out)
        return out
