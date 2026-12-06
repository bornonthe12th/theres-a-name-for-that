# One-time setup: ElevenLabs key + network access (no key in any file)

The pipeline runs in a Claude cloud workspace whose outbound traffic goes through Anthropic's agent proxy.
By default that proxy blocks `api.elevenlabs.io` and Typefully's upload bucket. Both are fixed in the
**cloud environment settings**, not in code.

## 1. Store the ElevenLabs key as a network secret (recommended)

A network secret is held by Anthropic's agent proxy. The proxy adds it to requests for the host you name
*after* they leave the session's VM, so the key never appears in the workspace, environment variables,
files, logs or the chat. It also makes the host reachable even on the default (Limited) network setting.

1. In ElevenLabs → Developers → API keys, create a **new restricted key** just for this pipeline:
   Text to Speech = Access, Voices = Read, Models = Read, User = Read (optional, for the credit check).
   Set a monthly character limit on the key if you want a hard spending cap.
2. Open https://claude.ai/code → the environment selector under the message box → hover your
   environment (usually **Default**) → settings icon → **Network secrets** → **Add secret**.
   (Inside a running session: the caret after the session title → **Edit cloud environment**.)
3. Fill in:
   * Secret type: **Bearer** (Team/Enterprise short form: **Token**)
   * Allowed websites / Host: `api.elevenlabs.io`
   * Custom header: Header name `xi-api-key`, **clear the Prefix** (`Bearer`), Value = your key
4. Select **Add**. The value can't be viewed again; to rotate, delete and add a new one.

Never paste the key into the chat, a script, `voice.json` or an environment variable on the cloud
environment (environment variables are readable by anyone using that environment).

## 2. Allow Typefully's video upload host

Posting goes through the Typefully connector (already connected to @KnowTheTerm). The connector itself
needs no network change, but the video bytes are PUT straight to Typefully's S3 bucket from the workspace.
In the same environment dialog → **Network access** → **Limited** → keep **Allow package managers** ticked →
add to **Allowed domains**:

```
typefully-user-uploads.s3.amazonaws.com
```

Network changes reach running sessions within about a minute; a new secret may need a new chat.

## 3. Check

```
python -m tnft.tools.eleven check
```
Expected: `reachable + authenticated: yes`, model `eleven_v4 -> OK`, voice `Roger - Laid-Back, Casual, Resonant`.
These calls are free (no characters used).

## Running on your own machine instead
`export ELEVENLABS_API_KEY=…` in your shell (or load it from your keychain) before running; the tool reads
it from the environment only, sends it only to api.elevenlabs.io and redacts it from any error text.
