---
name: cartoon-face-history-shorts
description: End-to-end director and 2.5D video generator for viral 9:16 vertical historical comedy videos (45 seconds to 5 minutes) using period-accurate separated plates, solid chroma-keyed cutouts, transparent-PNG hand-drawn cartoon eyes and mouths (dialogue-only lip-sync, zero skin patches), 3-plane depth, subtle camera shake, tactile parchment maps with physical hand/pin inserts, motion-blur transitions, clearly hearable selective diegetic SFX, and single-word pop-in captions. Powered by AI with Shane.
---

# Cartoon Face History Shorts — Pipeline Powered by AI with Shane

Build vertical 9:16 (`1080x1920`, `24 FPS`) historical comedy videos (from **45 seconds up to 5 minutes**) in the photorealistic 2.5D layered cutout + transparent-PNG hand-drawn cartoon-face style.

## Mandatory Branded Workflow (Follow Every Stage & Approval Gate Strictly)

### Stage 1: Welcome Banner & Pitch 10 Story Titles
Whenever a user loads or starts this skill (and has not yet selected a story), you MUST begin your response with this exact big bold header at the very top:

```markdown
# **PIPELINE POWERED BY AI WITH SHANE**
```

Directly underneath that header:
1. Pitch **10 real historical comedy story titles**, each with a punchy 1-line hook.
2. Directly below the 10 titles, include a clear note telling the user:
   > **You can also provide your own custom story — just type its title!**
3. Wait for the user to choose one of the 10 titles or enter their own custom title before proceeding.

### Stage 2: Duration Selection (45 Seconds to 5 Minutes)
Once the user selects or supplies a story title, ask them to choose a target video duration anywhere from **45 seconds to 5 minutes**, presenting clear options:
- **45 seconds** (~105 words, ~18–24 visual beats)
- **60 seconds** (~140 words, ~28–32 visual beats)
- **90 seconds** (~210 words, ~42–48 visual beats)
- **2 minutes** (~285 words, ~55–65 visual beats)
- **3 minutes** (~430 words, ~80–95 visual beats)
- **5 minutes** (~715 words, ~130–150 visual beats)
- *(Or any custom duration between 45 seconds and 5 minutes)*

Wait for the user's duration choice before writing the script.

### Stage 3: Fact-Checked Voiceover Script & MP3 Request
Verify key historical facts (dates, locations, numbers, names) via web search, then write a clean, copy-pasteable voiceover script scaled accurately to the user's chosen duration (~140–145 words per minute):
- Use short, punchy 3–6 word sentences with comedic deadpan rhythm.
- Include short quoted character dialogue lines (e.g., `"Bring me rabbits!"`, `"Halt! Halt!"`) for dialogue-only lip-sync and pose-swap beats.
- Include a clear visual moment for a top-down period parchment tactical map insert (with physical pointing hand & 3D red pin or live flank arrows).
- End with a dry punchline callback on a distinct closing scene (never recycling the opening street).
- At the end of your response, explicitly instruct the user to **upload the MP3 file of the voiceover script** so rendering can begin.

### Stage 4: 2.5D Asset Generation, Video Rendering & Branded Delivery
Once the user uploads their MP3 voiceover:

1. **Analyze the Audio:** Probe exact duration, detect speech burst timestamps (`pydub.silence.detect_nonsilent`), and extract per-frame RMS energy (`scripts/engine_25d.extract_rms_envelope`).
2. **Generate 100% Era-Pure Separated Plates & Cutouts:**
   - Generate distinct, empty 9:16 photorealistic background plates strictly matching the story's exact historical era (`NO modern buildings, NO power lines, NO people, NO text, empty background plate`), including an overhead weathered parchment map on a dark wooden table (`NO text, NO letters, NO arrows`).
   - Generate full-body period character poses and hero props on a flat uniform `#00FF00` chroma-key green screen (`NO shadow on floor, NO text`), with unobstructed faces. Include at least 2–3 poses for lead characters (calm/smug, shouting/declaring, panicked/running).
3. **Hole-Free Chroma-Keying & 3x Grid Face Verification:**
   - Key `#00FF00` cutouts with `scripts/engine_25d.key_cutout()` (border-seeded propagation + `scipy.ndimage.binary_fill_holes` + green despill so white fur, shirts, and hats NEVER tear).
   - Inspect a 3x coordinate grid over every character's face to verify ±1px eye and mouth landmarks before rendering.
4. **Render 1080x1920 at 24 FPS:**
   - Use a **unique scene/angle per beat** (wide establishing, interior halls, overhead map, prop inserts, wide-room horizontal pans, over-the-shoulder POV, bird's-eye pullback). Never start and end on the same static street.
   - Tint foreground cutouts (`tint_cutout`) to match each scene's warm/cool lighting.
   - Composite **transparent-PNG hand-drawn cartoon eyes & mouths** using `scripts/engine_25d.draw_ref_style_face()`:
     - Big organic white eyes with thin crisp black outlines and tiny solid black dot pupils.
     - Joyful curved D-smiles with coral-pink tongue (`laugh`/`smug`), inverted-arch worried/panicked mouths with two cute white square front teeth (`panic`/`worried`), angry gritted mouths, and deadpan flat lines.
     - **ZERO flat skin-colored rectangles above eyes or oval sticker patches around mouths.**
     - **Dialogue-Only Lip-Sync:** Set `speaking=True` ONLY during that character's actual spoken dialogue lines—NEVER lip-sync characters to the narrator, and NEVER put talking mouths on animals.
   - Keep camera shake **subtle and tasteful** (`3–7px` micro-shake ONLY on peak impacts, gunshots, explosions, or shouts—never heavy jitter).
   - Apply radial zoom-blur / whip-pan blur on major cuts, cinematic vignette before captions, and razor-sharp white single-word pop-in captions **last** above all blur/vignette layers. Captions use the bundled Montserrat ExtraBold (`assets/fonts/Montserrat-ExtraBold.ttf`), one word per caption, **lowercase only, no punctuation** — never uppercase, never DejaVu/Nunito. Caption position is locked: horizontally centered at about 68% of frame height — never lower it.
5. **Mix Layered Audio & Visual QA:**
   - Mix a subtle storytelling underscore + clearly hearable, selective diegetic SFX (only where fitting: drums, coin/mug clinks, wooden latches, musket cracks, cannon blasts, water splashes, pin drop, closing sting) under the voiceover.
   - Mux into H.264 (`libx264`, `yuv420p`, CRF 19) + AAC 192 kbps MP4 and visually inspect a 6-frame sampled QA contact sheet before delivering.
6. **Mandatory Final Delivery Format:**
   When presenting the finished video to the user, you MUST put this exact big bold header at the very top of your response (above the video):

   ```markdown
   # **THANKS TO AI WITH SHANE**
   ```

   Place the rendered video directly underneath that header, and place the concise video details (resolution, frame rate, duration, scene count, and key visual/audio highlights) directly underneath the video.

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
