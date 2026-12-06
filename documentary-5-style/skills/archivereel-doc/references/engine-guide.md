# engine guide — archivereel

Both engines share the same philosophy — data blocks at the top of the file, machinery below. For a new video, you copy the engine, edit the data blocks, and leave the machinery alone.

## reel_engine.py — the board renderer

### Coordinate system

- World space is `WORLD_W × WORLD_H` (default 4800 × 3600). You place all cards, tags, lines and circles in world coordinates.
- The camera maps world → screen through `world_to_screen_M(cam)` with centre, zoom in log space, and small rotation.
- Card source pixels are stored at `CARD_SCALE = 2.5` pixels per world unit. A photo card with `world_width=900` lives as a 2250-px-wide PIL image internally; the renderer resamples down to screen size each frame.

### Data blocks to edit per video

Six blocks sit at the top of `reel_engine.py`. Only these change per video:

1. **`ASSETS`** — a dict mapping shot IDs to image file paths.
   ```python
   ASSETS = {
     "ff":    "assets/franz_ferdinand_portrait.jpg",
     "sophie": "assets/sophie_duchess.jpg",
     ...
   }
   ```

2. **`MAP_PLACEMENT`** (optional) — if the primary surface is a tinted map, this dict tells the engine where to place the source map image in world space:
   ```python
   MAP_PLACEMENT = {
     "path": "assets/europe_1914_map.jpg",
     "src_w": 684, "src_h": 528,         # source image dimensions
     "world_x": 1400, "world_y": 900,    # top-left of map in world units
     "scale": 3.0,                       # 1 src px → scale world units
   }
   ```
   The function `MAP(x, y)` (defined at module scope after MAP_PLACEMENT is loaded) converts map-image pixel coordinates to world coordinates. Use it to place pins on the map: `MAP(349, 414)` returns the world-space position of Sarajevo on a 684×528 Europe map.

3. **`CAMERA_KEYS`** — a list of `(t, cx, cy, zoom, rotation_deg)` tuples. Use pairs: one short move key, one longer slow drift key, so the camera is never at rest.
   ```python
   CAMERA_KEYS = [
     (0.0,  900, 720, 1.05, -1.5),
     (4.9,  900, 720, 1.28, -1.0),   # slow push on the opener
     (5.6,  900, 1650, 1.00, 0.0),   # whip down to a document
     ...
   ]
   ```
   Interpolation between keys is eased smoothstep, with zoom interpolated in log space.

4. **`CARDS`** — a list of card descriptors. Each card is placed with `pin(image, cx, cy, rot_deg, appear_t, card_world_width)`.

5. **`TAGS`** — typed labels. `(world_anchor_point, text, start_t, (screen_offset_x, screen_offset_y))`. Tags type on at 22 chars/sec, fade out at `start_t + 7`, and all return for the final NETWORK_REVEAL.

6. **`LINES`**, **`CIRCLES`**, **`ROUTE_PATH`** — red marks.
   - `LINES`: `(A, B, start_t, duration, "string")` draws a parabolic-sagged red string from A to B.
   - `CIRCLES`: `(centre, rx, ry, start_t, duration)` draws a hand-drawn wobbly ellipse.
   - `ROUTE_PATH`: a list of waypoints `[(x, y), ...]` drawn as a dashed red line, timed from `ROUTE_START_T`.

Above those lives **`SLATES`** — year slate and thesis slate times:
```python
SLATES = {
  "year":   {"t_in": 5.2, "t_out": 7.8, "label": "28 JUNE", "year": "1914"},
  "thesis": {"t_in": 20.1, "t_out": 28.7, "mono_line": "NOT JUST A MURDER.", "serif_line": "A SPARK."},
  "title":  {"t_in": 89.6, "serif": "SARAJEVO, 1914", "mono": "THE SPARK"},
}
```

### Modes

- `python3 reel_engine.py stills t1,t2,t3,...` — writes `stills.mp4` with one frame per timestamp.
- `python3 reel_engine.py full <start_frame> <end_frame> <out.mp4>` — renders that frame range.
- `python3 reel_engine.py probe` — prints world bounds and camera coverage so you can see which regions are in frame when.

Frames are BGR. When you set a background colour or draw with OpenCV, specify BGR. When you draw with PIL on top of a converted RGB image, specify RGB. The engine handles the conversions between the two layers.

### Performance

At 1080p, board frames take 0.15 to 0.30 seconds each on a single core. For a 2-minute video (3600 frames) that's ~10–18 minutes single-threaded. Split across cores:

```bash
python3 board.py full 0    900  part1.mp4 &
python3 board.py full 900  1800 part2.mp4 &
python3 board.py full 1800 2700 part3.mp4 &
python3 board.py full 2700 3600 part4.mp4 &
wait
# concat with ffmpeg concat demuxer
```

Master encodes at CRF 18, delivery at CRF 24 (about 90 MB per 90 seconds).

## vintage_reel.py — the silent-film insert

### Parameters to set

At the top of the file:

```python
INSERT_T0 = 63.2            # start time of insert (seconds)
INSERT_T1 = 71.6            # end time of insert (seconds)
SCENE2_T  = INSERT_T0 + 2.0 # when the side-view scene begins

MAP_SCENE_CONFIG  = { ... }  # roads, blocks, path, labels, target circle
STREET_SCENE_CONFIG = { ... } # buildings, crowd, car, subject figure, impact time
INTERTITLE_LINES = ["Two shots.", "The Archduke and Sophie", "are fatally wounded."]
```

### Scene functions

- `draw_map_scene(t)` — top-down schematic. Edit roads, labels, `path` (the vehicle's route), the reveal labels, the red target circle.
- `draw_street_scene(t)` — side view. Uses `draw_car(d, x, y, t, spin, stopped)` and `draw_figure(d, x, y, t, k, col, arm, scale)` where `arm` goes from 0 (down) to 1 (pointing forward). Time the subject's step and arm raise to land before the impact time.
- `draw_intertitle(t)` — the text card at the end. Edit `INTERTITLE_LINES`.
- `render_frame(fi)` — assembles one frame: picks the scene, applies twos jitter, `apply_film_treatment()`, the impact flash, and iris wipes.

Run:
- `python3 vintage_reel.py stills 64.0,66.0,68.0,70.0` — writes `v_<t>.jpg` for each.
- `python3 vintage_reel.py full` — writes `vintage.mp4` for frames `INSERT_T0 * FPS` through `INSERT_T1 * FPS`.

## Lint before render

Always run `python3 scripts/lint_shots.py shots.json` before committing to a full render. Hard-block rules:

- `BLOCK_SHOT_TOO_LONG` — any single image held for more than 6 seconds.
- `BLOCK_BACK_TO_BACK_SAME` — the same image on two consecutive shots.
- `BLOCK_MISSING_IMAGE` — an image referenced in the shot list is not present on disk.
- `BLOCK_CAPTION_FACT_MISMATCH` — a caption number that doesn't appear anywhere in the script (prevents the HUD-vs-caption drift problem).
- `BLOCK_MIN_SHOT_RATE` — fewer than 1 shot per 6 seconds of narration.
- `BLOCK_NO_HOOK_IMAGE` — the first shot (t=0) has no image or is labeled vintage with no fallback.

A lint failure exits non-zero and prints the exact fix. The renderer wrapper should refuse to proceed past a block.

## Handing off

When a video is done, write a one-line summary: how many photo shots, how many vintage inserts, where the user should look in the delivered MP4 to verify key marks and the fact-check banner. That's the hand-off.
