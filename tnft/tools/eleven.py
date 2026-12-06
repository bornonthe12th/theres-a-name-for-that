"""ElevenLabs narration with word timestamps, for "There's a Name for That".

Key handling (never put the key in this repo, a script, a log or the chat):
  * Preferred: a *network secret* on the Claude cloud environment for host api.elevenlabs.io,
    header `xi-api-key`, no prefix. Anthropic's agent proxy adds the header after the request
    leaves the VM, so this process never sees the key and nothing needs to be set here.
  * Local use (your own machine): export ELEVENLABS_API_KEY in your shell or keychain wrapper.
    It is read from the environment only, sent only to api.elevenlabs.io, and never printed.

Usage:
  python -m tnft.tools.eleven check                 # reachability, auth, model + voice check (free calls)
  python -m tnft.tools.eleven say EPISODE_DIR       # script_tagged.txt (or script.txt) -> narration.mp3,
                                                    #   alignment.json, words.json, eleven_meta.json
  python -m tnft.tools.eleven say EPISODE_DIR --force   # regenerate even if text + settings are unchanged
Voice settings come from tnft/voice.json, overridden per episode by EPISODE_DIR/voice.json.
"""
import sys, os, json, re, base64, hashlib, time
import requests

API = "https://api.elevenlabs.io"
HERE = os.path.dirname(os.path.abspath(__file__))
VOICE_FILE = os.path.join(HERE, "..", "voice.json")


def _headers():
    h = {"Accept": "application/json", "User-Agent": "tnft-pipeline"}
    k = os.environ.get("ELEVENLABS_API_KEY")
    if k:                      # local fallback; in the cloud the proxy injects the header instead
        h["xi-api-key"] = k
    return h


def _redact(s):
    k = os.environ.get("ELEVENLABS_API_KEY")
    s = str(s)
    return s.replace(k, "<redacted>") if k else s


def _req(method, path, **kw):
    try:
        r = requests.request(method, API + path, headers=_headers(), timeout=kw.pop("timeout", 60), **kw)
    except requests.exceptions.ProxyError as e:
        raise SystemExit("BLOCKED: api.elevenlabs.io is not reachable from this workspace (proxy 403).\n"
                         "Add a network secret for api.elevenlabs.io to the cloud environment (see SETUP.md).")
    except requests.RequestException as e:
        raise SystemExit("network error: " + _redact(e))
    if r.status_code == 401:
        raise SystemExit("AUTH: ElevenLabs answered 401. The key is missing, wrong, or lacks the "
                         "text_to_speech / models_read / voices_read permissions.")
    if r.status_code >= 400:
        raise SystemExit(f"ElevenLabs {r.status_code}: {_redact(r.text[:400])}")
    return r


def load_voice(ep_dir=None):
    v = json.load(open(VOICE_FILE))
    if ep_dir and os.path.exists(os.path.join(ep_dir, "voice.json")):
        v.update(json.load(open(os.path.join(ep_dir, "voice.json"))))
    return v


def check():
    v = load_voice()
    models = _req("GET", "/v1/models").json()
    m = next((x for x in models if x.get("model_id") == v["model_id"]), None)
    print("reachable + authenticated: yes")
    print("model", v["model_id"], "->", "OK" if m and m.get("can_do_text_to_speech") else "NOT AVAILABLE on this account")
    voice = _req("GET", f"/v1/voices/{v['voice_id']}").json()
    print("voice", voice.get("name"), voice.get("voice_id"))
    print("voice default settings:", json.dumps(voice.get("settings")))
    try:
        sub = _req("GET", "/v1/user/subscription").json()
        print(f"characters used {sub.get('character_count')} / {sub.get('character_limit')} (tier {sub.get('tier')})")
    except SystemExit as e:
        print("subscription info not readable with this key (fine):", str(e)[:120])


def script_text(ep_dir):
    for name in ("script_tagged.txt", "script.txt"):
        p = os.path.join(ep_dir, name)
        if os.path.exists(p):
            # one paragraph per line in the file; blank lines are ignored
            return "\n".join(l.strip() for l in open(p, encoding="utf-8") if l.strip()), name
    raise SystemExit("no script_tagged.txt or script.txt in " + ep_dir)


TAG = re.compile(r"\[[^\]]*\]")


def words_from_alignment(al):
    """ElevenLabs character alignment -> [[start_seconds, word], ...] in the format tnft.timing expects.
    Audio tags like [pause] are dropped whether or not the model echoes them in the alignment."""
    chars, starts = al["characters"], al["character_start_times_seconds"]
    text = "".join(chars)
    mask = [False] * len(chars)
    for m in TAG.finditer(text):
        for i in range(m.start(), m.end()): mask[i] = True
    words, cur, t0 = [], "", None
    for i, ch in enumerate(chars):
        if mask[i] or ch.isspace():
            if cur.strip(): words.append([round(t0, 3), cur])
            cur, t0 = "", None
            continue
        if t0 is None: t0 = starts[i]
        cur += ch
    if cur.strip(): words.append([round(t0, 3), cur])
    # drop pure punctuation tokens (e.g. a lone em dash) — they would never be cued
    return [w for w in words if re.search(r"[A-Za-z0-9]", w[1])]


def say(ep_dir, force=False):
    text, src = script_text(ep_dir)
    v = load_voice(ep_dir)
    body = {"text": text, "model_id": v["model_id"]}
    if v.get("voice_settings"): body["voice_settings"] = v["voice_settings"]
    if v.get("language_code"): body["language_code"] = v["language_code"]
    if v.get("seed") is not None: body["seed"] = v["seed"]
    digest = hashlib.sha256(json.dumps([v["voice_id"], body, v.get("output_format")], sort_keys=True).encode()).hexdigest()[:16]
    meta_p = os.path.join(ep_dir, "eleven_meta.json")
    mp3 = os.path.join(ep_dir, "narration.mp3")
    if not force and os.path.exists(meta_p) and os.path.exists(mp3) and json.load(open(meta_p)).get("digest") == digest:
        print("narration already matches script + settings; not re-billing. Use --force to regenerate.")
        return
    print(f"generating {len(text)} characters from {src} with {v['voice_name']} / {v['model_id']} …", flush=True)
    t = time.time()
    r = _req("POST", f"/v1/text-to-speech/{v['voice_id']}/with-timestamps",
             params={"output_format": v.get("output_format", "mp3_44100_192")}, json=body, timeout=300)
    j = r.json()
    open(mp3, "wb").write(base64.b64decode(j["audio_base64"]))
    al = j.get("alignment") or j.get("normalized_alignment")
    json.dump({"alignment": j.get("alignment"), "normalized_alignment": j.get("normalized_alignment")},
              open(os.path.join(ep_dir, "alignment.json"), "w"))
    words = words_from_alignment(al)
    json.dump(words, open(os.path.join(ep_dir, "words.json"), "w"))
    json.dump({"digest": digest, "source": src, "voice_id": v["voice_id"], "voice_name": v["voice_name"],
               "model_id": v["model_id"], "voice_settings": v.get("voice_settings"), "characters": len(text),
               "request_id": r.headers.get("request-id"), "generated": time.strftime("%Y-%m-%d %H:%M:%S")},
              open(meta_p, "w"), indent=1)
    print(f"narration.mp3 + words.json ({len(words)} words, ends {words[-1][0]:.1f}s) in {time.time() - t:.0f}s")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("check", "say"): print(__doc__); sys.exit(1)
    if a[0] == "check": check()
    else: say(a[1], force="--force" in a)
