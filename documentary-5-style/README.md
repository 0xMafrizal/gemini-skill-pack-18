# archivereel

Turns a documentary voiceover and a folder of licensed historical photos into a narrated evidence-board MP4. One continuous camera glides over a map/board surface, pinning photo cards, drawing red circles and strings, typing name tags, slamming stamps, and cutting to year and thesis slates — with the option to splice in vintage silent-film 2D animated scenes for dramatic beats that have no surviving photograph.

**Pair it with:** the `MASTER_PROMPT.md` in a fresh ChatGPT or Claude.ai chat. That prompt generates the script, a fact-check report, a licensed image list with exact save-as filenames, and a shot plan with vintage 2D injection markers.

## To use it

Install the plugin, then:

> "Use archivereel to make a documentary from this voiceover, these images, and this shot plan. Render at 1080p, 16:9."

Attach the voiceover MP3, the folder of named images, and the shot plan from the master prompt.

## What you provide

- A **voiceover** (MP3 or WAV) — generate with ElevenLabs or similar.
- A **folder of images** — real photos you downloaded, named per the filenames in the master prompt's output (e.g. `franz_ferdinand_portrait.jpg`). All images must be Public Domain, CC0, CC-BY, or PD-USGov. The master prompt vets every link.
- The **shot plan** text block from the master prompt.
- Optional: **vintage 2D injection markers** — the master prompt flags beats that work better as animated silent-film scenes. Tell archivereel to inject them.

## What it makes

- Evidence-board MP4, 1080p (or 4K / vertical on request), 30 fps.
- Audio: voiceover ducked under a synthesized score bed and SFX, mastered to **-14 LUFS** (YouTube standard).
- Vintage 2D inserts rendered separately with iris wipes in and out.
- Fact-check banner optionally overlaid on the first few seconds.

## Requirements

Standard in Claude's workspace:

- Python 3.9+ with `numpy`, `opencv-python`, `Pillow`.
- `ffmpeg` with `libx264` and `loudnorm`.
- Fonts: FreeMono Bold and Caladea Bold (fallback: Liberation Mono, Liberation Serif).
- Optional: `faster-whisper` for word-level timing. Falls back to silence-detection timing if unavailable.

Run `scripts/setup_gate.sh` once to verify everything is installed.
