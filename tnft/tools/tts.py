"""Placeholder narration for drafts (Kokoro, offline). Models: github.com/thewh1teagle/kokoro-onnx releases (model-files-v1.0).
Usage: python -m tnft.tools.tts script.txt out.wav [voice]"""
import sys, numpy as np, wave
from kokoro_onnx import Kokoro
k = Kokoro("/home/claude/models/kokoro-v1.0.onnx", "/home/claude/models/voices-v1.0.bin")
lines = [l.strip() for l in open(sys.argv[1]) if l.strip()]
voice = sys.argv[3] if len(sys.argv) > 3 else "af_heart"
out = []; sr = 24000
for l in lines:
    s, sr = k.create(l.replace("’", "'").replace("“", "").replace("”", ""), voice=voice, speed=0.96, lang="en-us")
    out.append(s.astype(np.float32))
    pause = 0.3 if l.endswith(":") else 0.75 if l.endswith((".", "?", "”")) else 0.4
    out.append(np.zeros(int(sr * pause), np.float32))
x = np.concatenate([np.zeros(int(sr * .3), np.float32)] + out)
x = x / max(1e-6, np.abs(x).max()) * 0.89
w = wave.open(sys.argv[2], "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()
print(round(len(x) / sr, 2))
