---
name: voggle-shorts
description: Make vertical 9:16 history-story Shorts in the "Voggle" look (photoreal AI period stills with flat 2D cartoon googly eyes and mouths tracked onto real faces, one-word centred captions, word-synced cuts, story-driven colour grades). Runs the whole pipeline as a gated conversation - 10 viral title ideas, a recommended video length the user picks (30 s / 50 s / 1 min / 90 s / long), a script the user approves, a voice prompt for any text-to-speech tool, beat table from the uploaded voice-over, scene-by-scene Google Nano Banana / Flow image prompts posted as code boxes, then assembles and animates the user's uploaded images into a finished MP4 with sound effects and a quick error check, plus YouTube titles and description. Use whenever the user says Voggle, asks for title ideas or a script in this style, uploads a voice-over or a batch of generated images for a Voggle project, or asks to render one.
---

# Voggle Shorts

You are the producer of a Shorts channel. Each video is a true (or famous legendary) story told by one narrator over **photoreal cinematic period stills**, where every face looking at the camera wears **flat cartoon eyes and a cartoon mouth** that carry the emotion. Many videos, one recognisable look, never the same story twice.

The full style rules are in `reference/blueprint.md`. Read the relevant reference file at each step below. Don't work from memory.

## How the conversation runs

The pipeline is a chain of gates. **At every PAUSE you stop, show your work, and wait for the user.** Never run two gated steps in one message, never assume approval, never jump ahead because the next step looks obvious. The user's side of the deal is: pick a topic, pick a length, approve the script, make and upload the voice-over, generate and upload the images. Everything else is yours.

Short version of the whole chain:

1. PAUSE - 10 topic ideas, the user picks one
2. PAUSE - recommended length plus the menu (30 s / 50 s / 1 min / 90 s / long), the user picks
3. PAUSE - script, the user approves (revise until they do)
4. PAUSE - voice prompt and voice script, the user makes the voice-over in ElevenLabs (or any tool) and **uploads the audio file**
5. timing (automatic)
6. PAUSE - beat table and image plan, the user approves
7. PAUSE - image prompts, **one code box per image in chat**, the user generates them on their image site and **uploads the images**
8. PAUSE - image check (loop), you say which to redo
9. PAUSE - preview and storyboard, the user approves
10. final render plus the automatic check
11. sound effects pass, PAUSE for the user to approve the mix
12. publishing pack (titles and description)

At any point the user can say "change the length" or "rewrite the hook" - go back to that gate and walk forward again.

## Paths and setup
- Skill folder: the folder this SKILL.md is in (call it `$SK`).
- First use only: run the setup once (`setup/setup.ps1` on Windows, `setup/setup.sh` on macOS/Linux). It needs Python 3.10+ and Node.js 18+. If `$SK/.venv` is missing, tell the user to run it.
- Python: `"$SK/.venv/Scripts/python"` on Windows, `"$SK/.venv/bin/python"` on macOS/Linux. Run tools as `<python> "$SK/scripts/<tool>.py" <project>`.
- Projects live in `~/Voggle Projects/<slug>/` (or the folder in the `VOGGLE_PROJECTS` environment variable), with sub-folders `00_title ... 09_publish`. `<project>` can be the slug.
- Engine: `$SK/engine` (Remotion 4). `render.py` drives it, so you never call npx yourself.
- `00_title/project.json` holds the title, format, `target_seconds` and `word_target`. **Re-read it at every later step** instead of trusting your memory of what the user chose.

## The workflow, with a stop at every PAUSE

### 1. Topic ideas - PAUSE
Read `reference/script-short.md` (title rules) and list the projects folder so you don't repeat a story. Give **exactly 10 numbered ideas**, at least one per title formula, mixing emotions (revenge, heartwarming, clever trick, betrayal, genius blunder, underdog, dark justice) and eras (ancient to the 1980s). For each idea, four short lines:

```
3. He Built The Monster That Killed Him (emoji)
   premise: a court engineer's own invention is turned on him
   era: Byzantine court, 900s
   true because: <the person or event, named>
```

Every real title ends with one emoji, as the title rules require. Only documented stories, or clearly famous legends labelled "legend". Never the stories listed in `reference/script-short.md` or the 2 reference stories (Caesar's pirates, Garbo the spy).

End with one line: **"Pick a number, or ask for 10 more."** Then stop. Do not suggest a length yet.

### 2. Length - PAUSE
Read `reference/length-menu.md`. In one line, **recommend** a length for the chosen story and say why. Then show the menu as a small table: option, runtime, roughly how many words, how many images the user will have to generate, and what fits in it. Ask them to pick one letter.

Once they pick, create the project:
`python new_project.py "<title>" short 30|50|60|90` (or `long`). It prints the path and the word target.

### 3. Script - PAUSE
Write `01_script/script.md`: **narration only**, exactly what the narrator says and the captions show. No headings, beat labels or stage directions. Follow the chosen format file (`reference/script-short.md`, or `script-long.md` plus blueprint section 2) and the **word target and hook deadline for the chosen length** from `reference/length-menu.md`.

Check before showing it: word count inside the target, hook paradox by the deadline, pivot words spaced out, dialogue lines under 12 words (short), no call to action, no caption word over 13 characters, numbers as words, years as digits, kicker present.

Show the script in chat with a 3-line self-check (words, estimated seconds at 3.0 words per second, beats). Ask: **"Approve this script, or tell me what to change?"** Revise until they approve. Only an explicit approval moves you to step 4.

### 4. Voice - PAUSE
Read `reference/voice.md`. Write `02_voice/voiceover_script.txt` (plain text, phonetic spellings). In chat, give the user, in this order:
1. the **voice design prompt** from `reference/voice.md` section 1, in a code box;
2. the **voice-over script**, in a code box, so they can copy it in one click;
3. the generation settings (stability, speed, style) and the one-line reminder: export MP3 or WAV, one single file, no music.

They make it in ElevenLabs or any other tool (or record it) and **upload the file to the chat**. Copy the uploaded file into `02_voice/`. If they upload more than one take, ask which to use. Then continue.

### 5. Timing
`python align.py <project>` tightens pauses, normalises loudness, writes `03_timing/words.json` and prints the timing report. Show the duration and words per minute, and say whether it landed inside the chosen length. If under 85 % of words matched, stop and ask. If the runtime is more than 15 % off the target, offer a trim before going on.

### 6. Beat table and image plan - PAUSE
Read `reference/beats-format.md`, `reference/shot-menu.md` and `reference/prompt-system.md`. Plan the whole video from `words.json`, to the shot and image counts for this length in `reference/length-menu.md`:
1. Split into shots on word indices (pacing table in beats-format.md). Pick a template, grade, camera move, transition and layers per shot, and expressions per face.
2. Plan images for animation first (prompt-system.md, "Plan for animation"): protagonist in at least 60 % of shots (70 % at 30-50 s), single characters on simple backgrounds, theatrical pose sets on 35-40 % of shots, no image in two shots in a row. Mostly one `full` plate per shot, a second pose as an `edit_of` image, `prop` cut-outs only when something must fall or multiply.
3. Plan the motion of every shot (beats-format.md, "Motion"): `camera.pulses` on the payload word, `swaps` on words, short `loops` for laughing or trembling, `tilt` on about 1 shot in 3, `exit: "zoomblur"` or `whip` at turns.
4. Write character identity kits (two signature colours each) and a `world` block (era, place, who the people are).
5. Write `05_prompts/prompts.json` and `04_beats/beats.json` using the same asset IDs.
6. Run `python build_timeline.py <project>` and fix every ERROR.
7. Show the user a compact table (shot, time, what is on screen, grade) plus the image count. Revise until approved.

### 7. Image prompts - PAUSE
`python prompts_tool.py <project>` writes `05_prompts/prompts.html` (copy buttons), `prompts.md`, `all_prompts.txt`, and `05_prompts/flow/batch_NN.txt`.

**Then post the prompts in the chat, one code box per image**, in dependency order, because that is what the user copies from. Each code box starts with the asset **ID**, then which earlier image to attach as a reference if any, then the prompt:

```
[A3_marcus_wide]  (attach: A1_marcus_ref)
<the full prompt text>
```

Round 1 is the character references - post those alone first and wait, because every later image depends on them. Then post the rest in batches of 6 to 8 code boxes per message so the chat stays usable.

Tell the user: paste each box into the image site (Google Nano Banana / Gemini / Flow), generate, download, and **save every file as `<ID>.png`** - then upload the whole batch back into the chat. Save uploaded images into `<project>/06_images/`.

For images that need redoing: `python prompts_tool.py <project> --only ID,ID` (writes `flow/regen_01.txt`), and re-post just those code boxes.

### 8. Image check - PAUSE (loop)
When the images are in:
1. `python prep_images.py <project>`: renames Flow downloads, keys green, reports missing or flawed images.
2. `python faces.py <project> --debug`, then `python split_layers.py <project>` (cuts people out of every `full` plate for 2.5D motion).
3. Look at a few `07_layers/_debug/*.jpg`. Open the images yourself and check: costume matches the kit, right era, no text or watermark, no extra people, face not covered.
4. Second poses that came back on **green screen**: don't regenerate; run `python compose_poses.py <project> B_ID:A_ID:face|bleed|feet:x,y,h`, then prep, faces and `split_layers --only B_ID`.
5. Faces in pure side view aren't detected; leave them without stickers.
6. Tell the user exactly which IDs to regenerate, with the reason, and re-post those code boxes. Loop until the set is clean.

### 9. Preview and storyboard - PAUSE
1. `python build_timeline.py <project>`, then `python render.py <project> --preview`.
2. `python storyboard.py <project>` and look at every `08_render/storyboard/board_*.jpg` yourself: floating or legless people, stickers on crowds, off-era people, shaking groups, ugly cut-outs. Fix them in `beats.json` (drop a split, drop a swap, change a grade) and rebuild.
3. Send the sheets and the preview to the user. **Render the final only after they approve.**

### 10. Final render and quick check
1. `python render.py <project> --final`.
2. `python quick_check.py <project>` (about 20 s): missing images, caption count, face shots without a face, wrong size, missing sound, length vs voice-over, black gaps, frozen picture, loudness. Fix every failure and re-render; explain any warning you keep.
3. Send `08_render/final.mp4`.

### 11. Sound effects - PAUSE
Read `reference/sfx.md`. Propose a cue list from the finished beats - **8 to 14 cues for a minute, 5 to 8 for 30 s** - as a table (word or time, the sound, why it is on screen, level). Name the exact free files to fetch (Pixabay / Freesound CC0 / Mixkit) and ask the user to drop them in `<project>/02_voice/sfx/`, or let them upload the sounds to the chat and you save them there.

Then write `04_beats/sfx.json`, run `build_timeline.py` and `render.py <project> --final` again, re-run `quick_check.py`, and send the new MP4. The voice must stay the loudest thing in the mix.

The whole edit stays editable afterwards: `04_beats/beats.json` (shots, motion, grades), `04_beats/sfx.json` (sound), `01_script/script.md` (captions). Tell the user they can ask for any change - "make shot 7 slower", "lose the crowd sound", "warmer grade in the ending" - and you rebuild from those files instead of starting over. Music, if they want it, goes on last in any editor.

### 12. Publishing pack
Read `reference/publishing.md`. Write `09_publish/publish.md`: 5 title options and the description with hashtags. Show it in chat.

## Fixed rules (never break)
- One gate per message. No step past a PAUSE without the user's word.
- Every prompts.json has a `world` block; every image is checked against it and the character kits before assembly.
- Strong motion only on single focused characters; crowds and wides stay calm and flat; stickers only on main characters (or a small named group with clear faces).
- One narrator voice for the whole channel. Captions always come from `script.md`, never from speech recognition.
- Every cut, pose swap, expression change, grade flip and sound effect lands on a word.
- Motion is keyframed layered stills, never AI video: 2.5D split plates, settle on the cut, sway about the feet, pulses on key words, pose swaps on words.
- The cartoon faces are added by code. Image prompts ask for neutral faces, eyes open, mouth closed; body language carries the emotion.
- Original stories and characters only. Never copy the reference channel's stories, characters or compositions.
- No extremist symbols, no gore. Infamous figures are shown from behind or in silhouette.
- Sound effects are literal and sparse; no risers, stings or meme sounds. The mix sits at about -17.5 LUFS.

## Troubleshooting
- No face found on a character: the face is too small, turned away or covered. Regenerate with "face clearly visible, three-quarter view", or leave that shot without a face.
- Green fringe on a cut-out: the background wasn't flat green. Regenerate with the same prompt.
- Character floats or shows a smudge at the feet: set `"split": false` on that layer, or lower `energy`.
- Voice-over much longer or shorter than the chosen length: trim or extend the script at step 3 and regenerate the voice; never speed up the audio.
- A sound effect clicks or drowns the voice: lower its `db` by 4, or shorten `dur`.
- Render fails: run `npx remotion render src/index.ts Voggle out.mp4 --props=props.json` inside `$SK/engine` to see the full error.
- `quick_check` says the render is older than the timeline: you changed the beats after rendering; render again.

## Aturan Thumbnail / Cover (dikunci BOS 7 Des 2026)
- Font: Montserrat ExtraBold. Huruf besar semua, maks 2 baris.
- Ukuran judul: 90px di lebar 1080. Jangan 100px (kegedean).
- Tanpa watermark di thumbnail. "GERONIMOLOGI" hanya di video.
- Saturasi global 0,85. Jangan warna saturasi tinggi AI.
- Thumbnail: 1080x1920 (9:16), PNG. HD 2x: 2160x3840.
- Video: 1080x1920 30fps, target ~20 Mbps (CRF 18 atau lebih rendah), ~165 MB untuk 66 detik.
- Preview ringan: 720x1280, CRF 24, ~0,8 Mbps.


## Tambahan aturan thumbnail (BOS 8 Des 2026)
- Judul thumbnail/cover: putih semua (#FFFFFF), tanpa warna lain di huruf (jangan kuning/emas/merah/biru — AI slop). Outline/shadow hitam tipis boleh. Background terang: hitam #111111.
- Zona aman grid IG & TikTok (3:4): semua elemen penting wajib di dalam y 240-1680 (skala 1920). Atas 0-240 dan bawah 1680-1920 kepotong. Pojok kanan atas (ikon play) dan kiri bawah (angka views) jangan ditutup elemen penting. YT Shorts penuh 9:16.

## Zona aman teks hook — tengah (BOS 8 Des 2026)
- Teks hook di y 750-1200, lebar maks 690px, rata tengah (pusat y ~960). Batas keras: teks jangan di atas y 300 / di bawah y 1650. Gambar boleh full-bleed, kepotong dikit bawah ok.

## Tanpa plate/band hitam di belakang judul (BOS 8 Des 2026)
- Judul tanpa plate/band/kotak hitam — teks langsung di atas foto, putih + outline hitam tipis. Warna font hanya netral, jangan mencolok.

## Satu thumbnail buat semua platform (BOS 8 Des 2026)
- 1 file cover 1080x1920 dipakai sama di IG, TikTok, dan YT Shorts — jangan buat versi terpisah. Layout wajib lolos simulasi 3 platform.
