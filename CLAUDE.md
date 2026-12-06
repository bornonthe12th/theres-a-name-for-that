# There's a Name for That — repo instructions for Claude

This repo is the production framework for the animated explainer series "There's a Name for That" (@KnowTheTerm on X).

When the person gives an episode topic, follow **PIPELINE.md** end to end:
research → script → `python -m tnft.make voice` (ElevenLabs, Roger, eleven_v4, with timestamps) → episode.py →
`make cues` → stills review → `make render` → `make xcopy` → `make verify` → caption.txt → send the MP4 →
Typefully draft (social set 379758). Never schedule or publish without an explicit yes in the conversation.

- Setup per session: `pip install --break-system-packages numpy pillow pycairo requests` if imports fail; ffmpeg is required.
- First command each session: `python -m tnft.tools.eleven check`. The ElevenLabs key is a network secret on the cloud
  environment (header `xi-api-key` for api.elevenlabs.io). Never ask for the key, print it, or write it anywhere. See SETUP.md.
- Reuse tnft/ modules and copy from the closest past episode in episodes/. New reusable drawing code goes in tnft/props.py.
- Commit the finished episode folder (script, words.json, narration.mp3, episode.py, research.md, caption.txt, meta.json)
  to a branch named `episode/NN-slug` and push; build/ is ignored. Deliver the MP4 to the person as a file.
- Use a task list for the stages. Work without check-ins unless blocked.
