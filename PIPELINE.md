# Topic → finished episode: the runbook

Input: an episode topic (e.g. "sunk cost fallacy"). Output: a verified 1080×1920 MP4, an X-ready copy,
a caption with hashtags, and (optionally) a Typefully draft for @KnowTheTerm. Claude runs every step;
the person is only asked for the final go-ahead to publish.

## 0. Setup check (seconds)
`python -m tnft.tools.eleven check` — if it says BLOCKED or AUTH, stop and point to SETUP.md.
If it's blocked and the person wants to keep going, fallback: they generate the read on elevenlabs.io from
`script_tagged.txt` and upload the mp3; then `python -m tnft.tools.align narration.mp3 words.json`.

## 1. Research and verify the origin
* At least 3 searches: the term's coinage (who, when, where published), the original anecdote or study,
  and a check of any claim in the script (dates, names, numbers). Prefer primary or scholarly sources
  (original paper/book, encyclopaedias, university pages) over listicles.
* If sources disagree, say the safer version ("popularised by…", "often credited to…").
* Record sources in `episodes/epNN_slug/research.md` (claim → source URL). Never put an unverified
  date or quote in the script.

## 2. Write the script (60–75 s ≈ 155–190 words at Roger's pace)
Series shape (every episode):
1. Cold-open question in second person, under ~4 s ("Have you ever…?")
2. Origin story — the person/era/anecdote, concrete and visual
3. "That's called X" / naming moment
4. One realistic, relatable everyday example (home, work, group chat, shopping, commute) — specific
   enough to animate with Sam, Dan and the crowd; no politics or real named living people
5. The mechanism, said plainly (why it happens)
6. A fair caveat where needed (don't paint ordinary behaviour as dishonest)
7. "Ask yourself…" reflection
8. Last line exactly: "And there's a name for that."
Rules: short sentences, spoken British-neutral English, numbers written as they should be read in
captions ("1980s" is fine), 6–14 ElevenLabs v4 audio tags total ([curious], [thoughtful], [short pause],
[slightly amused], [warmly]…), never inside a phrase you'll cue on. Save as `script_tagged.txt` and also a
tag-free `script.txt`. Run `python -m tnft.make lint EP` and fix every WARN.

## 3. Voice + timestamps
`python -m tnft.make voice EP` → narration.mp3, words.json (word starts from ElevenLabs' character
alignment — no local ASR needed), eleven_meta.json. It refuses to re-bill an unchanged script; use --force
only for a deliberate retake. ~1,100–1,300 characters per episode.
Listen check: confirm duration 60–78 s from the last word time; if a tag was read aloud or a word mangled,
edit the script and --force once.

## 4. Animate (reuse the framework)
`python -m tnft.make new N slug "Title"` scaffolds the folder (or create it first and add the script).
Write `episode.py` from the template and the closest previous episode:
* One literal physical metaphor for the concept, built and broken on screen (straw → straw man,
  steel → steel man, spotlight → virtue signalling, scarlet gown → Diderot). Put new reusable drawing code
  in `tnft/props.py` (or a new module), not in the episode.
* Reuse: kinetic type (`draw.words`), highlighter, dictionary card, series bumper, cast and poses
  (`rig.py`), props, transitions, end card — copy scenes from earlier episodes rather than reinventing.
* Every timing is `c.at("phrase")` taken from words.json. Run `python -m tnft.make cues EP` until it passes.
* Review stills at the busiest moments (`python -m tnft.render EP stills t1 t2 …` + `tnft.tools.contact`)
  and look at them: text inside the safe area (x 70–950, y 230–1480), nothing hidden behind characters,
  readable at phone size, colours only yellow/red/green by meaning. Fix, re-still, then render.

## 5. Render, X copy, verify
`JOBS=4 python -m tnft.make render EP` (≈8–10 min) → `python -m tnft.make xcopy EP` →
`python -m tnft.make verify EP`. Every check must PASS. Then open `build/vertical/review_sheet.jpg`
and look at it; also pull 3–4 frames at key sync words from the final file and confirm the visual matches
the word. Re-render only the scenes that need it (`python -m tnft.render EP scene i j` then `mux`).

## 6. Caption + hashtags → caption.txt
Format (≤280 weighted chars, `python -m tnft.make caption EP` must pass):
```
<the cold-open question, reworded for text>

<one-sentence plain definition, with the origin in a few words>

There's a name for that: <Term>.

#<Term> #Psychology #<one more specific tag>
```
2–4 hashtags, no emoji walls, no engagement bait. Alt text for the video: one sentence describing the
animation.

## 7. Deliver, then publish only with a yes
* Send the person the vertical MP4 (and the caption in the reply).
* Typefully (social set 379758, @KnowTheTerm): `create_media_upload` for the (X).mp4 → `curl -T` the file to
  the returned URL (no extra headers) → poll `get_media_status` until ready → `create_draft` with the caption,
  `media_ids`, `made_with_ai: true`. Leave it as a draft (or `plan_at`) unless the person explicitly says to
  schedule or publish; never set `publish_at: "now"` / `confirm_publish` on your own.
* Update `meta.json` status and add the episode to the production kit zip.

## Cost and limits
No paid services beyond the person's ElevenLabs plan. Rendering, music, SFX, QA are local and free.
Scene authoring is the only step that can't be templated away: each episode needs its own metaphor and
example, which is where Claude spends most of the time.
