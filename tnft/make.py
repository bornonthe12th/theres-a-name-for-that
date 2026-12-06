"""One-topic pipeline driver for "There's a Name for That".

  python -m tnft.make new 6 sunk_cost "The Sunk Cost Fallacy"   # scaffold episodes/ep06_sunk_cost/
  python -m tnft.make lint   episodes/ep06_sunk_cost            # script length / pace / series rules
  python -m tnft.make voice  episodes/ep06_sunk_cost [--force]  # ElevenLabs Roger -> narration.mp3 + words.json
  python -m tnft.make cues   episodes/ep06_sunk_cost            # check every cue phrase in episode.py is in the read
  python -m tnft.make render episodes/ep06_sunk_cost            # full render (JOBS env = parallel scenes)
  python -m tnft.make xcopy  episodes/ep06_sunk_cost            # X-ready upload copy (bitrate-capped)
  python -m tnft.make verify episodes/ep06_sunk_cost            # automated QA + review sheet
  python -m tnft.make caption episodes/ep06_sunk_cost           # check caption.txt fits X (280 weighted chars)
  python -m tnft.make all    episodes/ep06_sunk_cost            # voice → cues → render → xcopy → verify

Script writing, scene authoring, the visual review and posting are done by Claude following
PIPELINE.md; this file runs the mechanical steps the same way every time."""
import sys, os, re, json, glob, shutil, subprocess, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WPS = 2.55          # Roger's measured pace on eps 1–5 (words per second incl. pauses)
SIGNOFF = "there's a name for that"

def run(*a, **kw):
    print("$", " ".join(a), flush=True); subprocess.run(a, check=True, cwd=ROOT, **kw)

def new(num, slug, title):
    d = os.path.join(ROOT, "episodes", f"ep{int(num):02d}_{slug}")
    os.makedirs(d, exist_ok=False)
    src = open(os.path.join(ROOT, "templates", "episode_template.py")).read()
    src = src.replace("Episode NN: <Concept>", f"Episode {int(num):02d}: {title}") \
             .replace('Episode("<Concept>", 0,', f'Episode({title!r}, {int(num)},') \
             .replace("episode NN · <concept>", f"episode {int(num):02d} · {title.lower()}")
    open(os.path.join(d, "episode.py"), "w").write(src)
    json.dump(dict(number=int(num), slug=slug, title=title, status="scaffolded"), open(os.path.join(d, "meta.json"), "w"), indent=1)
    open(os.path.join(d, "script_tagged.txt"), "w").write("")
    print(d)

def plain(text): return re.sub(r"\[[^\]]*\]", "", text)

def lint(ep):
    p = os.path.join(ep, "script_tagged.txt")
    if not os.path.exists(p) or not open(p).read().strip(): p = os.path.join(ep, "script.txt")
    raw = open(p, encoding="utf-8").read(); txt = plain(raw)
    words = re.findall(r"[A-Za-z0-9'’-]+", txt); n = len(words); est = n / WPS
    first = re.split(r"(?<=[.?!])\s", txt.strip(), maxsplit=1)[0]; fw = len(first.split())
    tags = re.findall(r"\[[^\]]*\]", raw)
    issues = []
    if not 60 <= est <= 75: issues.append(f"estimated {est:.0f}s — aim for {int(60*WPS)}–{int(75*WPS)} words")
    if fw / WPS > 4.5: issues.append(f"hook sentence is {fw} words (~{fw/WPS:.1f}s); keep the question under ~4 s")
    if SIGNOFF not in txt.lower().replace("’", "'"): issues.append("missing the series line \"There's a name for that.\"")
    if len(tags) > 14: issues.append(f"{len(tags)} audio tags — keep it light (≤14) so Roger stays natural")
    print(f"{n} words · ~{est:.0f}s at Roger's pace · {len(tags)} tags · hook: {first!r}")
    for i in issues: print("WARN", i)
    return not issues

def cues(ep):
    sys.path.insert(0, ROOT)
    from tnft.render import load
    try:
        e = load(ep, "vertical")
        for i, (s0, s1) in enumerate(e.bounds): print(f"{i:2d} {e.scenes[i].name:22s} {s0:6.2f} → {s1:6.2f}")
        for f in range(0, int(e.end * 30), 30): e.frame(f) if hasattr(e, "frame") else None
        e.cues(e); print("all cue phrases found; every frame drew without error")
        return True
    except ValueError as x:
        print("CUE ERROR:", x); return False

def xcopy(ep):
    out = os.path.join(ep, "build", "vertical")
    master = [m for m in glob.glob(os.path.join(out, "*(vertical).mp4"))][-1]
    dst = master.replace("(vertical).mp4", "(X).mp4")
    run("ffmpeg", "-v", "error", "-y", "-i", master, "-c:v", "libx264", "-preset", "medium", "-crf", "21",
        "-maxrate", "9M", "-bufsize", "18M", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "copy",
        "-movflags", "+faststart", dst)
    print(f"X copy: {dst} ({os.path.getsize(dst)/1e6:.1f} MB)")
    return dst

def x_weight(s):
    """X's weighted length: most Latin chars count 1, CJK/emoji count 2, URLs count 23."""
    s = re.sub(r"https?://\S+", "x" * 23, s); n = 0
    for ch in s:
        o = ord(ch)
        n += 1 if (o <= 0x10FF or 0x2000 <= o <= 0x200D or 0x2010 <= o <= 0x201F or 0x2032 <= o <= 0x2037) else 2
    return n

def caption(ep):
    t = open(os.path.join(ep, "caption.txt"), encoding="utf-8").read().strip()
    w = x_weight(t); tags = re.findall(r"#\w+", t)
    print(t); print(f"--- {w}/280 weighted chars · {len(tags)} hashtags")
    ok = w <= 280 and 1 <= len(tags) <= 4
    if not ok: print("WARN caption must be ≤280 and carry 1–4 hashtags")
    return ok

def main():
    a = sys.argv[1:]
    if not a: print(__doc__); return
    cmd = a.pop(0)
    if cmd == "new": return new(*a[:3])
    ep = a[0].rstrip("/")
    if cmd == "lint": sys.exit(0 if lint(ep) else 1)
    if cmd == "voice": return run(sys.executable, "-m", "tnft.tools.eleven", "say", ep, *a[1:])
    if cmd == "cues": sys.exit(0 if cues(ep) else 1)
    if cmd == "render": return run(sys.executable, "-m", "tnft.render", ep, "all")
    if cmd == "xcopy": return xcopy(ep)
    if cmd == "verify": return run(sys.executable, "-m", "tnft.tools.verify", ep)
    if cmd == "caption": sys.exit(0 if caption(ep) else 1)
    if cmd == "all":
        run(sys.executable, "-m", "tnft.tools.eleven", "say", ep)
        if not cues(ep): sys.exit(1)
        run(sys.executable, "-m", "tnft.render", ep, "all"); xcopy(ep)
        run(sys.executable, "-m", "tnft.tools.verify", ep); return
    print(__doc__)

if __name__ == "__main__":
    main()
