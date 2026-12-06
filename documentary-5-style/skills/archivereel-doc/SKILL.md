---
name: archivereel-doc
description: Use this skill when the user asks to "make an archivereel documentary", "make a documentary video from this voiceover and these photos", "turn this script into an archive-reel doc", "add a vintage 2D silent-film scene to my documentary", or wants a narrated historical explainer with pinned archival photos, red annotations, typed labels, stamps, and one continuous camera rendered to MP4. The plugin pairs with the archivereel MASTER_PROMPT.md (used upstream in ChatGPT or Claude.ai) which produces the script, fact-check report, licensed image list, and shot plan.
---

# archivereel Documentary

Build narrated evidence-board documentaries in code — pinned photo cards on a dark teal surface over a tinted map, with red circles, strings, typed name tags, red-bordered stamps, year and thesis slates, and a glitch end title. Cut in vintage silent-film 2D animated inserts for beats where no photograph exists. Render to MP4 with voiceover ducked under a synthesized score bed, mastered to -14 LUFS.

## Bundled scripts

All in `${CLAUDE_PLUGIN_ROOT}/skills/archivereel-doc/scripts/`:

| Script | Role |
|---|---|
| `setup_gate.sh` | Env validator — runs before anything else to confirm Python, ffmpeg, Pillow, cv2, numpy, fonts. Fails loud on missing pieces. |
| `reel_engine.py` | Evidence-board renderer. One world surface, camera keyframes, pinned photo cards, red marks, typed tags, stamps, year/thesis/title slates, grain and vignette. Modes: `stills <t1,t2,...>` and `full <start_frame> <end_frame> <out.mp4>`. |
| `vintage_reel.py` | Sepia silent-film 2D insert renderer. Schematic map scene, side-view street scene with figures and vehicle, intertitle card, boiling lines on twos, flicker, scratches, iris wipes. |
| `time_fit.py` | Timing alignment — tries faster-whisper for word timestamps; falls back to silence detection + syllable budget. |
| `score_bed.py` | Synthesized score bed — drone, pulse, whoosh, type-click, thud, shot, scratch, film-clatter, engine-putter. No downloads. |
| `mix_final.sh` | Sidechain-duck the bed under the voice, loudnorm to -14 LUFS, H.264 CRF 24 shareable MP4. |
| `splice_insert.sh` | Replaces a frame range of the board MP4 with a vintage insert MP4 (same resolution and fps). |
| `lint_shots.py` | **Hard-block** linter — rejects stale shots (one image > 6s), back-to-back same card, caption-vs-fact mismatch, min-rate-of-change below 1 shot per 6 seconds, missing images. Prints block list, exits non-zero on any block. The renderer wrapper is expected to run this before full render. |

Reference reading before you touch anything:
- `references/style-guide.md` — the visual grammar (beat recipes, surfaces, palette, vintage-insert rules).
- `references/engine-guide.md` — how the engine's data blocks are laid out and how to edit them per video.

## Workflow

1. **Setup gate.** First turn, run `bash scripts/setup_gate.sh`. If anything's missing, tell the user and stop. Don't guess around missing dependencies.

2. **Intake.** The user hands you (a) a voiceover MP3/WAV, (b) a folder of named images, (c) a shot plan from the master prompt. Confirm:
   - Aspect ratio (default 16:9).
   - Resolution (default 1080p).
   - Length (read from voiceover duration).
   - Which beats are marked `💡 VINTAGE 2D` in the shot plan.
   - Whether the fact-check banner should overlay the first 4 seconds (default: yes if the master prompt produced one).

3. **Assets check.** Walk the images folder. Confirm every filename in the shot plan is present. Flag missing images. Suggest substituting vintage 2D for any missing image at a beat where a vintage scene could replace the photo.

4. **Timing.** Try `python3 scripts/time_fit.py whisper <voice.mp3> <script.txt>` first. If faster-whisper isn't installed or fails, fall back to `python3 scripts/time_fit.py silence <voice.mp3> <script.txt>` and warn the user that timing is estimated.

5. **Shot list.** Produce the shot list as a JSON file (`shots.json`) with one entry per beat: time range, image filename, beat recipe (style-guide §2), camera move, red-marks list, vintage-flag. Mark vintage beats with `"vintage": true`.

6. **Lint.** `python3 scripts/lint_shots.py shots.json`. Any hard block → fix the shot list and re-lint. Do NOT render past a lint failure.

7. **Board stills.** Copy `reel_engine.py` into the project folder as `board.py`, edit its data blocks to point at the user's assets and the shot list. Render one still per shot (`python3 board.py stills 2,6,11,18,...`), tile them into a contact sheet, and look at it. Fix layout, colour (BGR!), font glyphs, and camera targets before the full render.

8. **Board full render.** Split frame range across CPU cores — `python3 board.py full 0 900 part1.mp4`, `python3 board.py full 900 1800 part2.mp4`, concat with ffmpeg `concat demuxer`.

9. **Vintage inserts.** For each `💡 VINTAGE 2D` beat, copy `vintage_reel.py` into the project as `vintage_N.py`, set the frame range and redraw the scene for this story (map + street + intertitle, or just two of the three for shorter inserts). Keep the twos, iris wipes, and red-only accent. Check stills (`python3 vintage_N.py stills 63.2,65.0,67.0`), then full render.

10. **Splice.** For each insert, `bash scripts/splice_insert.sh board.mp4 vintage_N.mp4 <start_frame> <end_frame> board_with_inserts.mp4`. Chain if multiple.

11. **Sound.** Write a cue JSON (whooshes on camera moves, typing on tags, thuds on stamps, shots on impacts, scratches on circles, `film_range` over vintage inserts, `engine_range` on car scenes). `python3 scripts/score_bed.py cues.json bed.wav`.

12. **Mix and master.** `bash scripts/mix_final.sh board_with_inserts.mp4 voice.mp3 bed.wav final.mp4`. Ducks bed under voice, loudnorms to -14 LUFS, outputs shareable H.264.

13. **QC.** Pull 5 frames around each insert boundary and key mark. Confirm marks land on their words, no text is cut off, no missing-glyph boxes. If timing is off by more than 5 seconds vs voiceover, re-run time_fit.py.

14. **Deliver.** Send `final.mp4` with a one-line description of what happens. If timing was estimated (no Whisper), mention it.

## Rules

- **Fresh code, our own.** This is archivereel. Do not copy from any other documentary plugin's source files, even though the style is similar. The visual grammar is shared across many YouTube documentary channels; the implementation here is our own.
- **One continuous camera.** No hard cuts except planned iris wipes into and out of vintage inserts, and the glitch into the end title.
- **Red is meaning.** Use RED_ACCENT only for circles, strings, stamps, key labels, and the end title. Nothing else in the frame is red.
- **No fabricated faces.** Real people's portraits come from the user's licensed-image folder. Never generate a photorealistic image of a real historical person. Vintage 2D figures are flat silhouettes — fine.
- **Non-graphic violence.** For attacks, assassinations, impacts: muzzle flash, smoke, intertitle. Never blood, wounds, or gore.
- **Rapid cuts.** The linter blocks any single image held longer than 6 seconds. Keep average hold around 4–5 seconds.
- **Shareable encodes.** Master at CRF 18, deliver at CRF 24. Grain inflates bitrate — keep it modest.
- **-14 LUFS.** Non-negotiable. YouTube's loudness normalization will crush anything louder.
- **No piracy risk.** Never download photos of real people from the open web. Every image comes from the user's folder, which the master prompt sourced from licensed archives.

## Default parameters

If the user doesn't specify, use these and say so:

- Resolution: 1920×1080 (16:9).
- FPS: 30.
- Font mono: FreeMono Bold → Liberation Mono Bold fallback.
- Font serif: Caladea Bold → Liberation Serif Bold fallback.
- Palette tokens: see `references/style-guide.md §5`.
- World dims: 4800×3600 (default surface size).
- Card scale factor: 2.5 (pixels per world unit).
- Max image hold: 6 seconds.
- Min image hold: 2 seconds (for emphasis beats like the hook).
