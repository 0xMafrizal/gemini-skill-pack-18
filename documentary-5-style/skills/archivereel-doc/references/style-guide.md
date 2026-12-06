# archivereel style guide

Distilled from the short-form documentary genre — evidence-board motion graphics, scrapbook dossiers, news-on-paper pieces, crime-case boards, and digital-codas. All run with the same grammar below. Vintage 2D silent-film inserts sit on top for action beats where no photo exists.

## 1. Grammar (always present)

- **One continuous camera** over one big world surface. Pushes, pulls, pans, slight tilts. No hard cuts. The camera is the editor.
- **Shallow 3D cards:** rotated ±2–8°, soft drop shadow, cream paper border around each photo.
- **One accent colour, red (RGB 208, 49, 45).** Red lives in: circles, underlines, strings, pins, stamps, key labels, the end title. Nothing else in the frame is red.
- **Marks sync to the voiceover.** A circle or underline draws on exactly when the spoken word lands, in 8–15 frames, with a hand-drawn wobble. Not after. Not before.
- **Two typefaces.** Typewriter mono (FreeMonoBold) for labels and documents. Bold serif (Caladea Bold) for years, names on slates, and the thesis.
- **Film texture.** Subtle grain, vignette, a hint of flicker. Grain σ around 7–9.
- **Rapid cuts.** Average image hold 4–5 seconds. Maximum 6 seconds. The hook can hold 2 seconds; the closing thesis can hold up to 6.

## 2. Beat recipes

| Recipe | What happens |
|---|---|
| **REVEAL** | Card slides in from off-screen, overshoots, settles with a back-out curve, then the camera slow-pushes for 1–2 seconds. |
| **DOC_FOCUS** | Whip-pan to a document card (news clipping, letter, telegram). Red brush circles the key phrase in 10 frames. |
| **YEAR_SLATE** | Scene dims 55%, warm flash flickers, serif year rolls between two horizontal rules. "28 JUNE / 1914." Holds 2 seconds. |
| **NAME_TAG** | Black-tape mono label types on at ~22 chars/sec, red leader line draws from the subject's face to the pin. Label holds 7 seconds then fades. |
| **CONNECT** | Red string draws from A to B with a slight parabolic sag. Small red dots at each end. |
| **STAMP_SLAM** | Red-bordered mono stamp (FAILED / DENIED / MISSING) overshoots onto the surface with a shake and a brief RGB-split jolt. Use 1–2 per video, no more. |
| **HIGHLIGHT** | Red brush swipes across words in a document. 10–15 frames. |
| **THESIS** | Scene dims 55%. Mono first line types on. Red strike-through. Serif second line fades up. Red full stop. Holds 3–4 seconds. |
| **NETWORK_REVEAL** | Camera pulls out to widest zoom. All name tags return simultaneously. All lines redraw. The whole board is visible. |
| **DIGITAL_CODA** | Black background. Counters tick. Particles drift. Used for "today" turn — modern-era conclusions. |
| **TITLE_GLITCH** | Red serif title. Horizontal slice-glitches for 15 frames. Fade to black. |

## 3. Surface types

| Surface | Palette | Use for |
|---|---|---|
| **Map Board** | Dark teal background (BGR 42, 40, 22) with a tinted sepia map inset. Pins and strings. | Events across geographies. Wars, routes, voyages. |
| **Paper Press** | Cream grid paper (BGR 228, 218, 196), highlighter, cut-out clippings, typewriter type. | News and politics, newspaper eras. |
| **Scrapbook Dossier** | Charcoal background (BGR 32, 28, 22), polaroid-style cards, masking tape, typed notes. | Biographies, personal stories. |
| **Chalk Case Board** | Green-black top-down (BGR 36, 54, 32), white tape, chalk-style handwriting. | Crime, conspiracies, investigations. |
| **Digital Coda** | Black (BGR 8, 8, 8), counters, particles, thin sans-serif numbers. | The modern turn at the end. |

Pick ONE primary surface per video. The digital coda sits on top of the primary surface for the last 5–10 seconds if used.

## 4. Vintage 2D silent-film inserts

Use for action beats where no photograph exists — an attack, a chase, a turning point, a specific movement. Also use when the narration demands motion a static photo cannot carry.

- **Palette:** sepia paper (RGB 226, 208, 172), ink (RGB 52, 38, 26), mid (RGB 150, 124, 92), dark (RGB 88, 66, 46), red (RGB 178, 40, 32). Red ONLY for the route, the target circle, the subject label, and the intertitle corner dots.
- **Animate on twos.** Redraw frames at 12 fps steps (every 2 real frames at 30 fps gets a new "animation frame"). Line jitter reseeds each step — called "boiling lines." Switch to full 30 fps only for the single impact frame.
- **Film treatment.** Sepia grade over the whole frame (except red). Grain σ ≈ 13. Flicker ±7% brightness. Zero to two vertical scratches per frame. Dust specks. Gate-weave jitter (frame-position shift ~±2 px). Heavy vignette.
- **Structure of a typical 8-second insert:**
  1. **Iris in** (0 to 0.6 sec) — classic silent-film circular reveal.
  2. **Schematic map scene** (0.6 to 2 sec) — top-down map with a red dashed route and a target circle at the event location.
  3. **Iris between scenes** (2 to 2.3 sec) — close to a black iris, open to the next scene.
  4. **Side-view street or event scene** (2.3 to 6.8 sec) — flat silhouette figures, a vehicle or set-piece, the subject stepping forward, a white flash + frame-jump on impact, smoke lingers.
  5. **Intertitle card** (6.8 to 7.7 sec) — black background, double border in muted sepia, red corner dots, serif narration ("Two shots. The Archduke is fatally wounded.").
  6. **Iris out** (7.7 to 8 sec) — iris closes back into the board.
- **Sound.** Projector clatter at ~24 clicks/sec, light tape hiss, an engine putter if a vehicle is on screen, board SFX softened by 50% under the insert.
- **Keep it non-graphic.** Flash, smoke, intertitle — never blood or visible wounds.

## 5. Tokens (BGR for cv2, RGB for PIL)

```
Primary surface (map board):
  BG_TEAL_BGR        = (42, 40, 22)
  MAP_DARK_BGR       = (40, 38, 20)
  MAP_LIGHT_BGR      = (150, 150, 112)
  CREAM_PAPER_BGR    = (210, 227, 234)   # cv2 reads cream as (210,227,234) if the source is RGB (234,227,210)
  CREAM_PAPER_RGB    = (234, 227, 210)
  RED_ACCENT_RGB     = (208, 49, 45)
  INK_LABEL_RGB      = (235, 235, 228)

Vintage 2D insert:
  SEPIA_PAPER_RGB    = (226, 208, 172)
  SEPIA_INK_RGB      = (52, 38, 26)
  SEPIA_MID_RGB      = (150, 124, 92)
  SEPIA_DARK_RGB     = (88, 66, 46)
  SEPIA_RED_RGB      = (178, 40, 32)

Fonts (full paths on Debian/Ubuntu):
  MONO_BOLD   = /usr/share/fonts/truetype/freefont/FreeMonoBold.ttf
  SERIF_BOLD  = /usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf

Fallbacks when above are missing:
  MONO_BOLD   → /usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf
  SERIF_BOLD  → /usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf
```

**Note on BGR vs RGB.** The board engine works in BGR (OpenCV). The vintage engine works in RGB (PIL). Specify the colour in the right space for the engine you're editing. Don't paste RGB values into BGR slots — reds come out as blues.

## 6. Pacing cues

- Opening 5 seconds: slow push on the first card. Camera speed around 0.05 world units / frame.
- Climax beats: camera zoom accelerates, image holds shorten to 3 seconds, stamps slam, lines fire.
- Final 10 seconds: pull out to widest zoom for the NETWORK_REVEAL. Hold wide. Dim. Transition to THESIS or TITLE_GLITCH.
- Total shot count rule of thumb: `duration_seconds / 5` photo shots + 1 or 2 vintage inserts.
