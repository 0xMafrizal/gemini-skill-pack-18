# GeoStory Studio Pack (v2) - START HERE

**What it is:** a ready-made video factory for one YouTube niche: *Geopolitics (border disputes, international relations, power struggles)* + *World History & Nation-Building (empires, colonisation, revolutions, independence)*. You give choices, a topic pick and a voiceover; the AI does research, script, maps, 3D environments, characters, animation, effects, sound, final video, thumbnails, titles, description, hashtags and tags. Formats: 9:16 and 16:9.

## How to use (3 steps)
1. Open an AI coding assistant that can run shell commands (Claude Code recommended) in an empty folder and put `GeoStory-Studio-Pack.zip` there.
2. Paste the whole text of `MASTER-PROMPT.md` (also inside the zip) as your first message.
3. Answer its questions: format -> topic number -> video length -> (approve/edit script) -> send your voiceover. It returns the finished video, 3 thumbnails and the SEO text.

## What the videos look like
Real-geography satellite-style maps with 3D camera swoops, ocean shimmer and cloud shadows; animated ships, submarines, jets, missiles, explosions, wakes; role-based 2D-with-3D-feel characters that walk, plant flags, react; 3D-rendered rooms; dot-matrix numbers; premium slim text chips (glass pill + dotted outline). No captions, no music bed, quiet natural SFX, -14 LUFS.

## Requirements
Linux or macOS (Windows: use WSL2 Ubuntu). Internet for the one-time install and for real elevation data (the maps still work with procedural relief inside real coastlines if it is blocked). No GPU. ~3 GB disk. Speed: about 0.2-0.4 s per frame on 4 cores (a 1.5-minute 9:16 video renders in ~15 min; a 10-minute 16:9 video takes a few hours and resumes if interrupted).

## What is inside
`setup/` installer + self-test | `engine/` renderer, map builder, 3D environment toolkit, character builder, tools | `docs/` all production rules (STYLE-BIBLE, DIRECTION, SPEC, MAPS, ENVIRONMENTS, CHARACTERS, SCRIPT-RULES, SEO-RULES, TOPIC-RULES) | `examples/falklands-war/` a complete reference project | `templates/` | `workspace/` one folder per video.

## Honest limits
* Maps are real coastlines/borders with generated shading - not photographic satellite imagery.
* Indoor 3D environments look best; outdoor 3D is stylised (maps are used for outdoor action).
* Sound effects are synthesised (not recorded) and deliberately quiet; you supply the voiceover.
* Characters are role-based stylised figures, never likenesses of real people.
