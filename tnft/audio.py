"""Copyright-safe sound: every music note and sound effect is synthesised here from scratch,
so there is nothing to license and the same series sound is reproducible for every episode."""
import math, subprocess, wave, os
import numpy as np

SR = 48000
rng = np.random.default_rng(7)

def _env(n, a=0.005, r=0.2, sr=SR):
    t = np.arange(n) / sr
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / max(r, 1e-4))
    return e

def _lp(x, cutoff):
    """one-pole low-pass; cutoff may be an array (Hz)"""
    c = np.broadcast_to(np.asarray(cutoff, np.float64), x.shape)
    k = 1 - np.exp(-2 * np.pi * c / SR)
    y = np.empty_like(x); acc = 0.0
    for i in range(len(x)):
        acc += k[i] * (x[i] - acc); y[i] = acc
    return y

def _hp(x, cutoff): return x - _lp(x, cutoff)
def _noise(n): return rng.normal(0, 1, n)
def _norm(x, peak=1.0): m = np.abs(x).max(); return x / m * peak if m > 0 else x

# ---------------- sound effects ----------------
def pop(): n = int(.09 * SR); t = np.arange(n) / SR; f = 950 - 2500 * t; return _norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, .002, .03)) * .7
def tick(): n = int(.025 * SR); return _norm(_hp(_noise(n), 2500) * _env(n, .0005, .006)) * .5
def key(): n = int(.04 * SR); x = _hp(_noise(n), 1800) * _env(n, .0005, .01) + np.sin(2 * np.pi * 220 * np.arange(n) / SR) * _env(n, .001, .008) * .4; return _norm(x) * .45
def whoosh(d=.45, up=True):
    n = int(d * SR); t = np.linspace(0, 1, n)
    cut = 300 + 3500 * (t if up else 1 - t) ** 1.5
    x = _lp(_noise(n), cut) * np.sin(np.pi * t) ** 1.6
    return _norm(x) * .6
def thud():
    n = int(.45 * SR); t = np.arange(n) / SR
    body = np.sin(2 * np.pi * (75 - 35 * t / .45) * t) * _env(n, .002, .13)
    tr = _lp(_noise(n), 900) * _env(n, .001, .03)
    return _norm(body + .5 * tr) * .9
def stamp():
    n = int(.35 * SR); t = np.arange(n) / SR
    x = thud()[:n] + .6 * np.sin(2 * np.pi * 190 * t) * _env(n, .001, .05) + .5 * _hp(_noise(n), 1200) * _env(n, .0005, .02)
    return _norm(x) * .9
def rustle(d=1.0, density=60):
    n = int(d * SR); x = np.zeros(n)
    for _ in range(int(density * d)):
        i = rng.integers(0, max(1, n - 2000)); m = int(rng.uniform(.004, .02) * SR)
        x[i:i + m] += _hp(_noise(m), 2000) * _env(m, .0005, m / SR / 3) * rng.uniform(.2, 1)
    return _norm(x) * .45
def paper_slide(d=.3):
    n = int(d * SR); t = np.linspace(0, 1, n)
    return _norm(_hp(_lp(_noise(n), 5000), 700) * np.sin(np.pi * t) ** 2) * .4
def chime(f0=880):
    n = int(1.6 * SR); t = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f0 * m * t) * np.exp(-t * dec) for m, a, dec in ((1, 1, 2.2), (2.01, .35, 3.5), (3.02, .15, 5)))
    return _norm(x * _env(n, .003, 10)) * .45
def glitch(d=.6):
    n = int(d * SR); x = np.zeros(n); i = 0
    while i < n:
        m = int(rng.uniform(.015, .06) * SR)
        f = rng.choice([180, 240, 360, 520, 760]); tt = np.arange(min(m, n - i)) / SR
        seg = np.sign(np.sin(2 * np.pi * f * tt)) * .25 + _hp(_noise(len(tt)), 1500) * .5
        x[i:i + len(tt)] += seg * (rng.random() < .75); i += m
    return _norm(_lp(x, 6000) * np.sin(np.pi * np.linspace(0, 1, n)) ** .5) * .35
def murmur(d=2.5):
    n = int(d * SR); t = np.arange(n) / SR
    base = _lp(_noise(n), 700) - _lp(_noise(n), 180) * .5
    mod = 0
    for f in (2.7, 3.9, 5.3, 4.4): mod = mod + (0.5 + 0.5 * np.sin(2 * np.pi * f * t + rng.uniform(0, 6)))
    return _norm(base * mod * np.minimum(1, np.minimum(t / .3, (d - t) / .5))) * .5
def bend(d=.6):
    n = int(d * SR); t = np.linspace(0, 1, n)
    f = 300 + 500 * np.sin(np.pi * t)
    return _norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t) ** 2) * .25

def clang(f0=520, d=1.4):
    n = int(d * SR); t = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f0 * m * t + m) * np.exp(-t * k) for m, a, k in ((1, 1, 3.2), (2.59, .6, 4.5), (4.25, .4, 6), (6.0, .25, 8), (8.3, .15, 11)))
    x += _hp(_noise(n), 3000) * _env(n, .0005, .01) * .8
    return _norm(x) * .55
def bolt(): return clang(1400, .35) * .5

def applause(d=1.6, density=26):
    n = int(d * SR); x = np.zeros(n); t = np.arange(n) / SR
    for _ in range(int(density * d)):
        i = rng.integers(0, max(1, n - 3000)); m = int(rng.uniform(.006, .02) * SR)
        x[i:i + m] += _hp(_lp(_noise(m), 4000), 600) * _env(m, .0005, .006) * rng.uniform(.4, 1)
    return _norm(x * np.minimum(1, np.minimum(t / .15, (d - t) / .5))) * .5
def switch(): return _norm(np.concatenate([tick() * 1.2, np.zeros(int(.03 * SR))]) + 0) * .8
def shutter():
    a = tick(); b = tick(); x = np.zeros(int(.12 * SR)); x[:len(a)] += a; x[int(.06 * SR):int(.06 * SR) + len(b)] += b * .8
    return _norm(x) * .7

SFX = dict(applause=applause, switch=switch, shutter=shutter, clang=clang, bolt=bolt, pop=pop, tick=tick, key=key, whoosh=whoosh, thud=thud, stamp=stamp, rustle=rustle, paper=paper_slide,
           chime=chime, glitch=glitch, murmur=murmur, bend=bend, whoosh_down=lambda: whoosh(.5, False))

def typing(d, rate=11, hard=False):
    n = int(d * SR); x = np.zeros(n); tt = 0.0
    while tt < d - .05:
        k = key() * (1.4 if hard else 1) * rng.uniform(.6, 1); i = int(tt * SR)
        x[i:i + len(k)] += k[:n - i]; tt += rng.uniform(.6, 1.4) / rate
    return x

# ---------------- music ----------------
def _note(f, d, kind="pluck"):
    n = int(d * SR); t = np.arange(n) / SR
    if kind == "pluck":
        x = (np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * 2 * f * t) + .1 * np.sin(2 * np.pi * 3 * f * t)) * np.exp(-t * 3.2)
        return x * np.minimum(1, t / .004)
    if kind == "pad":
        x = sum(np.sin(2 * np.pi * f * dt * t + ph) for dt, ph in ((1, 0), (1.003, 1), (.997, 2))) / 3
        return x * np.minimum(1, t / 1.2) * np.minimum(1, (d - t) / 1.0)
    if kind == "bass":
        return np.sin(2 * np.pi * f * t) * np.minimum(1, t / .02) * np.exp(-t * 1.2)

def music_bed(dur, bpm=84, seed=0):
    """Warm, unobtrusive bed: soft pad, sparse plucked arpeggio, round sub. D major, I–vi–IV–V(sus)."""
    beat = 60 / bpm; bar = beat * 4
    chords = [[62, 66, 69, 73], [59, 62, 66, 69], [55, 59, 62, 66], [57, 62, 64, 69]]
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    n = int((dur + 3) * SR); x = np.zeros(n)
    r = np.random.default_rng(seed)
    b = 0; tt = 0.0
    while tt < dur + 1:
        ch = chords[b % 4]; i = int(tt * SR)
        if i >= n: break
        for m in ch[:3]:
            p = _note(hz(m - 12), bar + 1.0, "pad") * .10; x[i:i + len(p)] += p[:n - i]
        bs = _note(hz(ch[0] - 24), bar, "bass") * .22; x[i:i + len(bs)] += bs[:n - i]
        for k in range(8):
            if r.random() < .62:
                m = ch[(k * 2 + b) % 4] + (12 if r.random() < .3 else 0)
                j = int((tt + k * beat / 2) * SR); p = _note(hz(m), 1.4, "pluck") * .07 * r.uniform(.6, 1)
                if j < n: x[j:j + len(p)] += p[:n - j]
        tt += bar; b += 1
    x = _lp(x, 3200)
    return x[:int(dur * SR)]

# ---------------- mix ----------------
def read_audio(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)

def mix(narration_path, cues, dur, out_wav, music_db=-24, duck_db=-9, sfx_db=-12, music=True):
    vo = read_audio(narration_path); n = int(dur * SR)
    vo = np.pad(vo, (0, max(0, n - len(vo))))[:n]
    vo = _norm(vo, .89)
    fx = np.zeros(n)
    for c in cues:
        t, name = c[0], c[1]; g = c[2] if len(c) > 2 else 0
        s = name if isinstance(name, np.ndarray) else SFX[name]()
        i = int(t * SR)
        if i >= n: continue
        fx[i:i + len(s)] += s[:n - i] * 10 ** (g / 20)
    fx *= 10 ** (sfx_db / 20)
    total = vo + fx
    if music:
        m = music_bed(dur)
        # duck under the voice: smoothed voice envelope
        env = np.abs(vo); win = int(.25 * SR)
        env = np.convolve(env, np.ones(win) / win, mode="same")
        env = np.clip(env / (env.max() * .25 + 1e-9), 0, 1)
        gain = 10 ** ((music_db + duck_db * env) / 20)
        fade = np.minimum(1, np.minimum(np.arange(n) / (.4 * SR), (n - np.arange(n)) / (1.2 * SR)))
        total = total + m[:n] * gain * fade * 3.0
    st = np.stack([total, total], 1)
    st = st / max(1.0, np.abs(st).max() / .97)
    w = wave.open(out_wav, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes()); w.close()
    return out_wav
