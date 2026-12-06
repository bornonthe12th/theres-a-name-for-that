"""Command line:
  python -m tnft.render EPISODE_DIR [--fmt vertical] stills 3.5 10 20     # review frames
  python -m tnft.render EPISODE_DIR [--fmt vertical] all                  # video + audio + mux
  python -m tnft.render EPISODE_DIR audio                                 # audio mix only
  python -m tnft.render EPISODE_DIR scene 3 12                            # re-render scenes, then: mux
"""
import sys, os, importlib.util, subprocess, json
from multiprocessing import Pool

def load(ep_dir, fmt):
    spec = importlib.util.spec_from_file_location("episode", os.path.join(ep_dir, "episode.py"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m.build(fmt)

_EP = None
def _init(ep_dir, fmt):
    global _EP; _EP = load(ep_dir, fmt)
def _scene(args):
    i, outdir = args; return _EP.render_scene(i, outdir)

def audio(ep, ep_dir, out):
    from . import audio as au
    wav = os.path.join(out, "mix.wav")
    au.mix(ep.narr.audio, ep.cues(ep), ep.end, wav, **ep.music)
    return wav

def main():
    a = sys.argv[1:]; ep_dir = a.pop(0); fmt = "vertical"
    if a and a[0] == "--fmt": fmt = a[1]; a = a[2:]
    cmd = a.pop(0)
    ep = load(ep_dir, fmt)
    out = os.path.join(ep_dir, "build", fmt); os.makedirs(out, exist_ok=True)
    if cmd == "stills":
        os.makedirs(os.path.join(out, "stills"), exist_ok=True)
        for t in a: ep.still(float(t), os.path.join(out, "stills", f"{float(t):06.2f}.png"))
        return
    if cmd == "scenes":
        for i, (s0, s1) in enumerate(ep.bounds): print(f"{i:2d} {ep.scenes[i].name:22s} {s0:6.2f} → {s1:6.2f}")
        return
    if cmd == "scene":
        for i in a: print(ep.render_scene(int(i), out))
        return
    if cmd in ("audio", "all"):
        wav = audio(ep, ep_dir, out); print("audio:", wav)
    if cmd in ("video", "all"):
        jobs = int(os.environ.get("JOBS", os.cpu_count() or 2))
        order = sorted(range(len(ep.scenes)), key=lambda i: -(ep.bounds[i][1] - ep.bounds[i][0]))
        with Pool(jobs, initializer=_init, initargs=(ep_dir, fmt)) as p:
            for r in p.imap_unordered(_scene, [(i, out) for i in order]): print("done", os.path.basename(r), flush=True)
    if cmd in ("all", "mux"):
        lst = os.path.join(out, "list.txt")
        with open(lst, "w") as f:
            for i in range(len(ep.scenes)): f.write(f"file '{os.path.abspath(os.path.join(out, f's{i:02d}.mp4'))}'\n")
        name = f"{ep.number:02d} {ep.title} ({fmt}).mp4"
        final = os.path.join(out, name)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", os.path.join(out, "mix.wav"),
                        "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", "24", "-pix_fmt", "yuv420p",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                        "-movflags", "+faststart", "-shortest", final], check=True)
        print("final:", final)

if __name__ == "__main__":
    main()
