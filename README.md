# There's a Name for That — production framework

Animated explainer shorts (9:16 first, 16:9 optional) in a consistent editorial style:
textured paper, Crimson Text + Inter + IBM Plex Mono, ink/yellow-highlighter/red palette,
a small rigged cast, and narration-locked motion graphics. Everything is code, so it costs nothing
per episode and renders the same way every time.

## Folder layout

```
tnft/                  the reusable series kit
  brand.py             palette, fonts, paper texture, grain, safe areas, easing  ← series identity lives here
  draw.py              kinetic type, highlighter, strike, posts, speech bubbles, stamps, tallies, text-scramble morph, wordmark
  straw.py             the straw-man figure (assemble from flying straws, knock down, wobble, placard)
  props.py             set dressing: kitchen counter, sink + dirty dishes, washing machine, window, mirror, pawns,
                       newsprint page, broadcast tower, spotlight (attention), beach + litter, bin bag,
                       press camera + flash, theatre lamp, amphitheatre, magazine, icons — drawn anti-aliased with cairo
  steel.py             the steel-man figure (same silhouette, riveted plates that bolt on part by part, glint, sparks)
  rig.py               cast + character rig: poses, keyframe Tracks with overshoot, blinks, breathing, saccades, weight shift
  timing.py            Narration: word timestamps → at("phrase") / times("phrase")
  engine.py            Scene / Episode: narration-cued scenes, layered compositing, camera + parallax, transitions
  audio.py             synthesised music bed + SFX library (no licences needed), ducking, mix
  render.py            CLI
  make.py              one-topic pipeline driver: new / lint / voice / cues / render / xcopy / verify / caption / all
  voice.json           series voice: Roger (CwhRBWXzGAHq8TQ4Fs17), eleven_v4, output format, optional fixed settings
  tools/eleven.py      ElevenLabs text-to-speech *with timestamps* → narration.mp3 + words.json (key never stored; see SETUP.md)
  tools/verify.py      automated QA: codec/size/duration, loudness + true peak, silences, X limits, scene review sheet
  tools/align.py       fallback: narration audio → words.json (offline speech recogniser) for hand-made reads
  tools/tts.py         optional offline placeholder voice for drafts (Kokoro)
  tools/contact.py     contact sheet of review stills with the TikTok/Reels/Shorts safe area drawn on
assets/fonts/          OFL fonts used by the series
episodes/ep01_straw_man/   ep02_steelmanning/   ep03_whataboutism/   ep04_virtue_signalling/ (same structure)
  script.txt           narration script (plain); script_tagged.txt = version with ElevenLabs audio tags
  narration.mp3        ElevenLabs read (Roger, Eleven v4)
  words.json           word timestamps produced by tools/align.py
  episode.py           this episode's scenes, camera moves and sound cues
templates/episode_template.py   starting point for a new episode
```

## Making an episode

Automated path: see **PIPELINE.md** (topic → research → script → ElevenLabs → animate → render → verify → caption → Typefully draft) and **SETUP.md** (secure key + network). The manual steps below still work.

1. Write `script.txt`; generate narration in ElevenLabs (keep one series voice) and save it as `narration.mp3`.
2. Timestamps: `python -m tnft.tools.align episodes/epNN_x/narration.mp3 episodes/epNN_x/words.json`
3. Copy `templates/episode_template.py` to `episodes/epNN_x/episode.py`. Each scene is
   `Scene(name, cue_phrase, draw_fn, cam_fn, tin, tout)`; the scene starts when the narrator says `cue_phrase`,
   and inside a scene every event uses `c.at("word")`, never a raw second — so a re-recorded read re-times itself.
4. Review: `python -m tnft.render episodes/epNN_x stills 1.5 10 20 …` then
   `python -m tnft.tools.contact sheet.jpg episodes/epNN_x/build/vertical/stills/*.png`
5. Final: `JOBS=2 python -m tnft.render episodes/epNN_x all` → `build/vertical/NN Title (vertical).mp4`
   (`--fmt landscape` for 16:9 once the scenes have landscape layouts).

## Series rules (keep episodes recognisable)

- Cold open in frame 0: a character mid-situation, never a title card. The narrator's question is on screen as kinetic type.
- Series bumper on the line "There's a name for that", then the term itself as a dictionary card.
- One literal, physical metaphor per episode, built and broken on screen (straw man → straw figure).
- A realistic everyday example with the cast (Sam, Dan, crowd c1–c5), followed by a visual demonstration of the mechanism.
- Definition card → "why it happens" → "ask yourself" → payoff line → end card wordmark.
- Yellow highlighter = what matters; red = the distortion/error; green = the real thing. Nothing else gets colour.
- Essential text inside the safe area (x 70–950, y 230–1480 at 1080×1920). Characters may run into the lower UI zone.
- Camera: slow pushes (≤4%), purposeful moves only (zoom into the phone, impact shakes). Characters sit on a parallax layer.
- Transitions: cut / fade / rise / lift / zoom-through — vary them, never the same one twice in a row.
- Sound: synthesised bed 15–20 dB under the voice and ducked further while the narrator speaks; SFX only on real events.

## Cost
No paid services. Narration comes from your ElevenLabs plan; everything else (rig, graphics, music, SFX, render) is local.
A 90-second episode renders in roughly 8–10 minutes on 2 CPU cores.

## Requirements
Python 3.11+, `pip install numpy pillow pycairo sherpa-onnx`, ffmpeg.
Alignment model: sherpa-onnx `nemo-parakeet-tdt-0.6b-v2-int8` (download link in tools/align.py).
