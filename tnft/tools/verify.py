"""Automated QA for a finished episode. Writes build/<fmt>/verify.json + review_sheet.jpg and exits 1 on any FAIL.
Usage: python -m tnft.tools.verify EPISODE_DIR [--fmt vertical]
Checks: container/codec/size, duration window, audio present + loudness + true peak, no long silences,
narration fully inside the video, no blank frames at scene starts, and a contact sheet of every scene
(taken just after its cue word) for a human/Claude look at readability and the safe area."""
import sys, os, json, re, glob, subprocess
import numpy as np
from PIL import Image, ImageDraw

def sh(*a): return subprocess.run(a, capture_output=True, text=True)

def main(ep_dir, fmt="vertical"):
    from tnft.render import load
    from tnft.brand import FORMATS
    out = os.path.join(ep_dir, "build", fmt)
    mp4s = sorted(glob.glob(os.path.join(out, "*(%s).mp4" % fmt)))
    if not mp4s: raise SystemExit("no final mp4 in " + out)
    mp4 = mp4s[-1]; ep = load(ep_dir, fmt); R = []
    def chk(name, ok, detail): R.append(dict(check=name, ok=bool(ok), detail=detail))

    p = json.loads(sh("ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", mp4).stdout)
    v = next(s for s in p["streams"] if s["codec_type"] == "video")
    a = [s for s in p["streams"] if s["codec_type"] == "audio"]
    dur = float(p["format"]["duration"]); W, H = FORMATS[fmt]["W"], FORMATS[fmt]["H"]
    chk("video h264 yuv420p at size", v["codec_name"] == "h264" and v["pix_fmt"] == "yuv420p" and (v["width"], v["height"]) == (W, H),
        f'{v["codec_name"]} {v["pix_fmt"]} {v["width"]}x{v["height"]} {v.get("r_frame_rate")}')
    chk("audio track present (aac)", a and a[0]["codec_name"] == "aac",
        f'{a[0]["codec_name"]} {a[0]["sample_rate"]} Hz {a[0]["channels"]} ch' if a else "none")
    chk("duration 55–95 s", 55 <= dur <= 95, f"{dur:.2f} s (target 60–75)")
    chk("narration ends before video ends", ep.narr.words[-1][0] + .3 < dur, f"last word {ep.narr.words[-1][0]:.2f} s")
    xc = mp4.replace("(%s).mp4" % fmt, "(X).mp4")
    if os.path.exists(xc):
        xp = json.loads(sh("ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", xc).stdout)
        xd = float(xp["format"]["duration"]); xs = os.path.getsize(xc)
        chk("X copy: ≤512 MB, ≤140 s, ≤40 fps, same length", xs < 512e6 and xd <= 140 and abs(xd - dur) < .2
            and eval(next(s for s in xp["streams"] if s["codec_type"] == "video")["r_frame_rate"]) <= 40,
            f"{xs/1e6:.1f} MB, {xd:.1f} s")
    else:
        chk("X copy exists", False, "run: python -m tnft.make xcopy " + ep_dir)

    e = sh("ffmpeg", "-nostats", "-i", mp4, "-filter_complex", "ebur128=peak=true", "-f", "null", "-").stderr
    I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1]); TP = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", e)[-1])
    chk("loudness −16…−12 LUFS", -16 <= I <= -12, f"{I} LUFS"); chk("true peak ≤ −1 dBTP", TP <= -1.0, f"{TP} dBTP")
    s = sh("ffmpeg", "-nostats", "-i", mp4, "-af", "silencedetect=n=-45dB:d=2.0", "-f", "null", "-").stderr
    sil = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", s)]
    sil = [x for x in sil if x < dur - 4]
    chk("no silence > 2 s before the end card", not sil, f"silences at {sil}" if sil else "none")

    # one frame per scene, 0.6 s after its cue, from the FINAL file (tests sync of the encoded output)
    shots, blank = [], []
    for i, (s0, s1) in enumerate(ep.bounds):
        t = min(s1 - .05, s0 + .6)
        f = os.path.join(out, f"verify_{i:02d}.jpg")
        sh("ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", mp4, "-frames:v", "1", "-q:v", "3", f)
        im = Image.open(f).convert("L"); arr = np.asarray(im, np.float32)
        if arr.std() < 4: blank.append(ep.scenes[i].name)
        shots.append((f, f"{i:02d} {ep.scenes[i].name} @{t:.1f}s"))
    chk("no blank frames at scene starts", not blank, f"blank: {blank}" if blank else f"{len(shots)} scenes")

    sc = .3; tw, th = int(W * sc), int(H * sc); cols = 5; rows = (len(shots) + cols - 1) // cols
    g = Image.new("RGB", (tw * cols, th * rows + 0), "white"); safe = FORMATS[fmt]["safe"]
    for k, (f, lab) in enumerate(shots):
        im = Image.open(f).convert("RGB").resize((tw, th)); d = ImageDraw.Draw(im)
        d.rectangle([x * sc for x in safe], outline=(0, 160, 255)); d.rectangle([0, 0, tw, 16], fill="white")
        d.text((4, 2), lab[:44], fill=(200, 0, 0)); g.paste(im, ((k % cols) * tw, (k // cols) * th))
        os.remove(f)
    sheet = os.path.join(out, "review_sheet.jpg"); g.save(sheet, quality=85)

    ok = all(r["ok"] for r in R)
    json.dump(dict(file=mp4, passed=ok, duration=dur, loudness=I, true_peak=TP, checks=R, sheet=sheet),
              open(os.path.join(out, "verify.json"), "w"), indent=1)
    for r in R: print(("PASS " if r["ok"] else "FAIL ") + r["check"] + " — " + r["detail"])
    print("sheet:", sheet); print("RESULT:", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    a = sys.argv[1:]; fmt = "vertical"
    if "--fmt" in a: i = a.index("--fmt"); fmt = a[i + 1]; del a[i:i + 2]
    main(a[0], fmt)
