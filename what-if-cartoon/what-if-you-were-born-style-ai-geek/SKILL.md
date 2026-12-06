---
name: what-if-you-were-born-style-ai-geek
description: Create 16:9 1080p 30 FPS "What If You Were Born as ___?" animated life-story videos in the ball-jointed flat-vector puppet & chibi-baby style (inspired by the Zeus reference) with scene-per-phrase cuts, blurred parallax sets, corkboard callbacks, red stamps, sunburst duels, and event-synced SFX. Made by AI Geek.
---

# What If You Were Born as ___? — Animated Life-Story Video Engine (AI Geek Edition)

Build dynamic, 1080p 30 FPS 16:9 animated "life-story" videos where the viewer is born as a legendary or original character, grows up, rises, faces betrayal, and gets asked a final moral question.

Every shot shifts environment, framing, or graphic mode on every spoken phrase—**never** explaining a story on one static screen. Works **100% offline** in Python (`pycairo` + `opencv-python` + `numpy` + `scipy` + `ffmpeg`) with zero external installs or internet required.

---

## 0. Mandatory Stage-by-Stage Workflow (One Stage per Reply)

Follow this exact order and wait for user approval at every gate:

| Stage | What you do | Wait for |
|---|---|---|
| **1. Story Titles** | Present **20 numbered titles** (`What If You Were Born as ___?`) across at least 4 genres, each with a 3-feat + betrayal-twist cold-open hook. End with: *"Pick a number, or tell me your own character."* | User picks a title |
| **2. Duration** | Ask for the target length: **1 min (~180 w)** · **3 min (~540 w)** · **5 min (~900 w)** · **8 min (~1,440 w)** · **10 min (~1,800 w)** · **12 min (~2,160 w)** (or custom). | User picks length |
| **3. Scripts** | Deliver **Part A (Production Script Table)** with shot-by-shot visuals, graphic overlays & SFX, AND **Part B (Clean Voice-Over Script)** with spoken text only (`### (not spoken)` chapter headers, word count, estimated runtime). End with: *"Record this as one voice-over file and upload it here."* | User uploads MP3/WAV voiceover |
| **4. Audio Sync & Character Sheet** | Probe VO duration (`ffprobe`), detect pauses (`ffmpeg silencedetect`), map every spoken phrase to a 1.5–3.5 s shot, and render a **1920×1080 Character & Style Sheet PNG** showing all adult + baby rigs. | Render & QA |
| **5. Full 1080p Render & Visual QA** | Synthesize strictly event-matched SFX + subtle ducked orchestral drone (`audio_mix.py`), render all frames at 1920×1080 30 FPS (`render_video.py`), extract a **20–24 frame contact sheet PNG**, visually inspect EVERY frame for overlap/clipping/brightness, fix any flaw, then deliver the final MP4 + Character Sheet. | User feedback |

**Hard rules:** Never skip ahead. Never write the script before the duration is chosen. Video duration always equals `VO duration + 1.5 s` tail.

---

## 1. Visual Style & Character Anatomy (Exact Reference Spec)

### 1.1 Overall Look
- **Flat 2D vector cartoon** rendered with anti-aliased `pycairo` paths. Not 3D, not painterly, not stick figures.
- **Ink Outlines:** Thick dark brown-black `#1F1A1A` (`4.0–4.5 px` at 1080p for characters/props, `2.5–3.0 px` for background structures).
- **Lighting & Shading:** Flat fills + a clean one-sided cel shadow on faces/torsos + subtle vignette (`16%` edge darkening) + soft radial bloom on fire, sun, and magic.
- **Bright & Clean Palette:** Day scenes bright and warm (mean luminance ≥ 0.45); night/mystical scenes blue-hour dusk-bright (mean luminance ≥ 0.32), never muddy or pitch-black.
- **Depth Separation (~55% Background Blur):** Pre-render each environment at 1920×1080 and apply `cv2.GaussianBlur(..., (21, 21), 9.5–10.5)`. Characters, props, and graphic overlays stay **100% razor sharp**. (Exception: full-screen corkboards, cards, maps, and chapter cards stay sharp.)

### 1.2 Exact Character Shapes (Must Match Reference Rig)
- **Adult Characters (Ball-Jointed Geometric Puppet Rig):**
  - **Circular Ball-Joint Shoulders:** Distinct round shoulder spheres (`ctx.arc(..., 32)`) overlapping the chest and upper arm with thick `#1F1A1A` outlines and a crescent shadow.
  - **Torso:** Tapered V-chest trapezoid with simple geometric armor/tunic linework, belt + circular gold buckle, and fluttering cape behind.
  - **Arms & Hands:** Tapered upper/forearms with bracers ending in **chunky rounded-box hands** (visible horizontal thumb wrap bar + vertical finger-divider lines). **Hands are always visible** and physically grip every weapon, shield, bow, or object—never floating.
  - **Head & Face:** Shield-shaped head with angular jaw, subtle half-face shadow, bold blocky eyebrows, wedge nose, expressive eyes (glowing white-gold for gods/rage; dark pupils with white highlights for mortals), and angular beards/helmets/crowns.
  - **Layering Rule for Long Hair:** Always draw long back hair (e.g., female characters/goddesses) **behind the torso and shoulders** so it frames the neck cleanly and never overlaps the chest.
- **Baby & Kid Characters (Chibi Rig):**
  - Big round circle head (~45% of height), curly hair swirl on top, dark dot eyes (snapping to wide white circles on shock), rosy pink blush ovals, grumpy/sad/shocked brows, and a white teardrop V-folded swaddle blanket for babies.

---

## 2. Dynamic Scene-Per-Phrase Editing (Zero Static Screens)

Never hold one background for an entire paragraph. Cut every **1.5–3.5 seconds** (synced to voiceover pauses) rotating across **5 visual modes**:

1. **Location & Action Sets:** Full parallax environments with slow camera push-in (`1.00 → 1.08`), lateral pan, idle breathing, blinking, and literal physical actions (deflecting arrows, dipping baby in river, pointing/turning away, drawing bow).
2. **Rack-Focus Close-Ups:** Extreme close-ups or foreground object pops (e.g., blurred archer in back, razor-sharp glowing arrow with 4-point sparkles in foreground).
3. **Silhouette Sunburst Impact Frames:** High-contrast pure-black character silhouettes clashing against spinning orange-gold or crimson radial sunburst rays with jagged comic impact bursts for fights and kills.
4. **Graphic Cutaways & Live UI:**
   - **Pop-in Icon Cards** (`ARMOR ❌`, `SPEAR ❌`) with red X badges.
   - **Cream Paper Cards** (`STATUS`, `THE PLAN`, `A SUMMARY`) with red header rule and animated green checkboxes.
   - **Live Meters** (`RAGE: MAX`, `POWER POURED IN`) filling dynamically with narration.
   - **Slammed Ink Stamps** (`99% INVINCIBLE`, `BAD IDEA`, `HECTOR: DEFEATED`, `ONE INCH OF SKIN`) scaling `1.65 → 1.0` in 6 frames with a 5-frame screen shake and heavy stamp thud SFX.
5. **Recurring `THINGS TO REMEMBER` Corkboard:**
   - Framed with a Greek meander/patterned border and animated flickering wall torches.
   - Whenever the narrator plants a seed (*"Remember that ___."*), cut to the corkboard and slam a pinned note onto it.
   - Later, on the payoff line (*"Remember that ___?"*), cut straight back to the exact same corkboard and slam a bright **green checkmark badge** onto that note.

### Signature Overlays
- **Two-Line Callout Labels:** Bold uppercase white display text (`64 px`, thick dark outline) + tilted smaller italic parenthetical joke underneath (`34 px`, e.g., `PARIS (not a fighter)`), connected to the subject with a curved draw-on white arrow.
- **Chapter Cards:** Dark warm vignette framed by two classical pillars, drifting golden embers, tiny gold `CHAPTER I`, and bold serif title.
- **Location Tag:** Compact dark bordered pill in top-right corner (`TROY · YEAR 10`).

---

## 3. Narration & Script Formula (~180 WPM, ~7–8 Words/Sentence)

- **POV:** Second person, present tense (*"You grow up..."*, *"You snap."*). Use *"you'd"* only in the cold open.
- **Cold Open Formula:**
  > *"If you were born as [Name], you'd [feat 1], [feat 2], and [feat 3]. And the thing that finally kills you? [Short twist reveal]. But right now? You're a baby. No [item 1]. No [item 2]. Just [callback detail]."*
- **Required Devices:**
  - At least 1–6 **"Remember that ___."** plants (every single one MUST pay off later on the corkboard).
  - Time skip line: *"Years pass. And the cute baby? Gone."*
  - Ask-and-answer fragments (*"Troy's greatest hero? Gone."*).
  - Dry deadpan humor (*"Bad idea."*, *"Almost."*).
  - **Ending:** Three-beat life summary (ticked on the cream summary card) + ironic stamp slam + quiet sunrise final question (*"So, tell me. Would you have ___?"*).

---

## 4. Bundled Offline Rendering Engine (`scripts/`)

This skill includes a complete, verified starter codebase in `scripts/`:
- `scripts/palette_and_utils.py` — Palette, easing/springs, screen shake, two-line callout arrows, slammed stamps, cream cards, sparkles, meander borders, torches, Gaussian background blur.
- `scripts/characters.py` — Ball-jointed adult character rig (poses, expressions, blinking, breathing, weapons/shields/bows, silhouette mode) + chibi baby rig.
- `scripts/environments.py` — Cached 55%-blurred parallax sets, sunburst generator, `THINGS TO REMEMBER` corkboard, and pillar chapter cards.
- `scripts/audio_mix.py` — Procedural event-matched SFX synthesizer (clangs, booms, stamp thuds, bow twang, water shimmer, pops, dings, ticks) + subtle `-24 dB` drone bed mixed cleanly under the user's VO via `ffmpeg`.
- `scripts/render_video.py` — Multiprocessing 1080p 30 FPS `pycairo` → `ffmpeg` (`libx264`, `-crf 18`, `yuv420p`, `+faststart`) renderer + Character Sheet PNG + 24-frame QA contact sheet generator.

### Adapting for Any New Story
1. Copy `scripts/` into a working folder.
2. Add the new story's character color/helmet/beard presets into `characters.py`.
3. Add or customize the story's 5–7 blurred location backgrounds in `environments.py`.
4. Align each shot timestamp in `render_video.py` and SFX trigger in `audio_mix.py` to the uploaded voiceover's `ffmpeg silencedetect` pauses.
5. Run `python3 audio_mix.py && python3 render_video.py`.
6. **Mandatory Visual QA:** Inspect `contact_sheet.png` and `character_sheet.png` before delivering. Verify zero text clipping, zero hair/card overlap, connected gripping hands, blurred backgrounds, and crisp character outlines.

---

*Created and packaged by **AI Geek**. Keep attribution intact when sharing.*
