"""Narration audio -> words.json ([[seconds, word], ...]) with an offline recogniser.
Model: https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8.tar.bz2
Usage: python -m tnft.tools.align narration.mp3 words.json [model_dir]"""
import sys, os, json, subprocess, numpy as np
import sherpa_onnx

def main(src, dst, model=os.environ.get("TNFT_ASR", "/home/claude/models/sherpa-onnx-nemo-parakeet-tdt-0.6b-v2-int8")):
    d = model.rstrip("/") + "/"
    r = sherpa_onnx.OfflineRecognizer.from_transducer(encoder=d + "encoder.int8.onnx", decoder=d + "decoder.int8.onnx",
        joiner=d + "joiner.int8.onnx", tokens=d + "tokens.txt", model_type="nemo_transducer", num_threads=2)
    sr = 16000
    a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", src, "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"],
                                     capture_output=True).stdout, np.float32)
    cuts = [0]; hop = int(.05 * sr)
    while len(a) - cuts[-1] > 25 * sr:   # split at the quietest moment between 15 and 25 s
        st, en = cuts[-1] + 15 * sr, cuts[-1] + 25 * sr
        e = [np.sqrt(np.mean(a[k:k + hop] ** 2)) for k in range(st, en, hop)]
        cuts.append(st + int(np.argmin(e)) * hop + hop // 2)
    cuts.append(len(a)); words = []
    for i0, i1 in zip(cuts, cuts[1:]):
        s = r.create_stream(); s.accept_waveform(sr, a[i0:i1]); r.decode_stream(s); cur = None
        for tok, t in zip(s.result.tokens, s.result.timestamps):
            if tok.startswith(" ") or cur is None:
                if cur: words.append(cur)
                cur = [round(t + i0 / sr, 3), tok.strip()]
            else: cur[1] += tok
        if cur: words.append(cur)
    json.dump(words, open(dst, "w"))
    print(" ".join(f"[{w[0]:.1f}]{w[1]}" for w in words))

if __name__ == "__main__":
    main(*sys.argv[1:])
