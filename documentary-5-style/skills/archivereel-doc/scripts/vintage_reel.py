"""
archivereel vintage_reel.py — sepia silent-film 2D insert renderer.

Drops a schematic map scene, a side-view street scene with a vehicle and
silhouette figures, and an intertitle card into the main board MP4 via
splice_insert.sh. Fresh code — same visual grammar as the genre but no
shared source with any other plugin.

Palette: sepia paper + ink + mid + dark + red-accent-only.
Animation: twos (12 fps steps) with boiling lines (outline jitter reseeds
each step). Full 30 fps only for the single impact frame.
Treatment: sepia grade, grain, flicker, scratches, dust, gate weave,
iris wipes in and out of the insert.

Modes:
    python3 vintage_reel.py stills t1,t2,...  -> v_<t>.jpg
    python3 vintage_reel.py full              -> vintage.mp4 for the insert range
"""
from __future__ import annotations
import sys, os, math, json, subprocess
from typing import Optional

import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont


# ═══════════════════════════════════════════════════════════════════════════
# DATA — edit per insert
# ═══════════════════════════════════════════════════════════════════════════

CONFIG = dict(
    out_w=1920, out_h=1080, fps=30,
    insert_t0=63.2,                  # insert start (seconds, absolute to board time)
    insert_t1=71.6,                  # insert end (seconds)
    scene2_offset=2.0,               # when the second scene starts (relative to insert_t0)
    intertitle_offset=6.8,           # when the intertitle card starts (relative to insert_t0)
    impact_t=None,                   # absolute time of impact flash (optional)
    mono_font="/usr/share/fonts/truetype/freefont/FreeMonoBold.ttf",
    serif_font="/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf",
    crf=18,
)

PALETTE = dict(
    paper=(226, 208, 172),           # sepia paper (RGB)
    ink=(52, 38, 26),                # dark ink
    mid=(150, 124, 92),              # mid sepia (for river / road fill)
    dark=(88, 66, 46),               # dark sepia (outlines, buildings)
    accent=(178, 40, 32),            # red only
)

# Scene 1 — schematic map (edit per story)
MAP_SCENE = dict(
    title_text="SARAJEVO · 28 JUNE 1914",
    quay_y=640,                       # horizontal road y
    perp_x=930,                       # perpendicular road x
    path=[(1650, 640), (960, 640), (930, 600), (930, 470)],  # vehicle route
    labels=[
        {"xy": (1300, 670), "text": "APPEL QUAY", "font": "mono", "size": 26},
        {"xy": (990, 800), "text": "LATIN BRIDGE", "font": "mono", "size": 26},
        {"xy": (965, 120), "text": "FRANZ JOSEPH ST.", "font": "mono",
         "size": 26, "rotate": 90},
    ],
    target=dict(cx=1010, cy=585, label="PRINCIP", label_xy=(1040, 545)),
    wrong_turn_text="WRONG TURN — CAR STALLS",
    circle=dict(cx=960, cy=540, rx=120, ry=95, start_rel=1.4, duration=0.3),
)

# Scene 2 — side-view street (edit per story)
STREET_SCENE = dict(
    buildings=[-40, 380, 760, 1240, 1640],  # left edges in screen space
    deli=dict(x0=380, x1=780, label="DELIKATESSEN"),
    car_enter_from=2400,
    car_stop_x=1250,
    subject_start_x=600,
    subject_end_x=770,
    subject_label="G. PRINCIP",
    subject_arm_start_rel=3.5,        # relative seconds into scene 2
    subject_arm_duration=0.45,
)

# Intertitle card lines
INTERTITLE_LINES = [
    ("Two shots.", 96, "serif"),
    ("The Archduke and Sophie", 72, "serif"),
    ("are fatally wounded.", 72, "serif"),
]


# ═══════════════════════════════════════════════════════════════════════════
# MACHINERY — do not edit per insert
# ═══════════════════════════════════════════════════════════════════════════

W = CONFIG["out_w"]
H = CONFIG["out_h"]
FPS = CONFIG["fps"]
T0 = CONFIG["insert_t0"]
T1 = CONFIG["insert_t1"]
S2 = T0 + CONFIG["scene2_offset"]
TI = T0 + CONFIG["intertitle_offset"]

_FONT_FALLBACKS = {
    "/usr/share/fonts/truetype/freefont/FreeMonoBold.ttf":
        "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf",
    "/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf":
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
}


def _font(name: str, size: int) -> ImageFont.FreeTypeFont:
    path = CONFIG[name + "_font"]
    if not os.path.exists(path):
        path = _FONT_FALLBACKS.get(path, path)
    return ImageFont.truetype(path, int(size))


def _clip01(x: float) -> float:
    return max(0.0, min(1.0, x))


def _smoothstep(x: float) -> float:
    x = _clip01(x)
    return x * x * (3 - 2 * x)


def _jitter(t: float, key: int, amp: float = 2.0) -> float:
    """Boiling-line jitter — reseeds every twos step (12 fps)."""
    bucket = int(t * 12)
    rng = np.random.default_rng(bucket * 97 + key)
    return float(rng.uniform(-amp, amp))


def _wline(d: ImageDraw.ImageDraw, pts, t: float, k: int,
           fill=None, width: int = 5):
    if fill is None:
        fill = PALETTE["ink"]
    pts = [(x + _jitter(t, k + i), y + _jitter(t, k + i + 50))
           for i, (x, y) in enumerate(pts)]
    d.line(pts, fill=fill, width=width, joint="curve")


def _wpoly(d: ImageDraw.ImageDraw, pts, t: float, k: int,
           fill, outline=None, width: int = 4):
    if outline is None:
        outline = PALETTE["ink"]
    pts = [(x + _jitter(t, k + i, 1.5), y + _jitter(t, k + i + 50, 1.5))
           for i, (x, y) in enumerate(pts)]
    d.polygon(pts, fill=fill)
    d.line(pts + [pts[0]], fill=outline, width=width)


# ---- scene 1: schematic map ------------------------------------------------

def draw_map_scene(t: float) -> Image.Image:
    cfg = MAP_SCENE
    im = Image.new("RGB", (W, H), PALETTE["paper"])
    d = ImageDraw.Draw(im)
    # grid lines
    for y in range(0, H, 60):
        d.line([(0, y), (W, y)], fill=(214, 195, 158), width=1)
    # river
    river_pts = [(x, 760 + 18 * math.sin(x / 140)) for x in range(-20, W + 40, 40)]
    d.line(river_pts, fill=PALETTE["mid"], width=70)
    _wline(d, [(x, y - 36) for x, y in river_pts], t, 1,
           PALETTE["dark"], 3)
    _wline(d, [(x, y + 36) for x, y in river_pts], t, 2,
           PALETTE["dark"], 3)
    # city blocks around the roads
    perp_x = cfg["perp_x"]
    for x0 in range(80, W, 300):
        for y0 in (180, 380):
            if perp_x - 70 < x0 + 130 < perp_x + 80:
                continue
            _wpoly(d,
                   [(x0, y0), (x0 + 220, y0),
                    (x0 + 220, y0 + 150), (x0, y0 + 150)],
                   t, x0 + y0, (205, 184, 146), PALETTE["dark"], 3)
    # main roads (ink outline + lighter fill)
    qy = cfg["quay_y"]
    _wline(d, [(0, qy), (W, qy)], t, 10, PALETTE["ink"], 34)
    d.line([(0, qy), (W, qy)], fill=PALETTE["paper"], width=24)
    _wline(d, [(perp_x, qy), (perp_x, 120)], t, 20, PALETTE["ink"], 30)
    d.line([(perp_x, qy - 14), (perp_x, 120)], fill=PALETTE["paper"], width=20)
    # bridge where perpendicular meets river
    _wpoly(d, [(perp_x - 35, 700), (perp_x + 35, 700),
               (perp_x + 35, 830), (perp_x - 35, 830)],
           t, 30, (210, 190, 150), PALETTE["ink"], 4)
    # labels
    for lab in cfg["labels"]:
        f = _font(lab["font"], lab["size"])
        if lab.get("rotate"):
            tx = Image.new("RGBA", (420, 40), (0, 0, 0, 0))
            ImageDraw.Draw(tx).text((0, 0), lab["text"], font=f, fill=PALETTE["ink"])
            tx = tx.rotate(lab["rotate"], expand=True)
            im.paste(tx, lab["xy"], tx)
        else:
            d.text(lab["xy"], lab["text"], font=f, fill=PALETTE["ink"])
    # title
    d.text((70, 60), cfg["title_text"],
           font=_font("serif", 54), fill=PALETTE["ink"])
    # vehicle progress along path
    rel = t - T0
    u = _smoothstep((rel - 0.3) / 1.2)
    path = cfg["path"]
    seg_lens = [math.dist(path[i], path[i + 1]) for i in range(len(path) - 1)]
    L = u * sum(seg_lens)
    trail = [path[0]]
    pos = path[0]
    for i, seg_len in enumerate(seg_lens):
        if L <= seg_len:
            a, b = path[i], path[i + 1]
            pos = (a[0] + (b[0] - a[0]) * L / seg_len,
                   a[1] + (b[1] - a[1]) * L / seg_len)
            trail.append(pos)
            break
        L -= seg_len
        trail.append(path[i + 1])
        pos = path[i + 1]
    # dashed red trail
    for i in range(len(trail) - 1):
        a, b = trail[i], trail[i + 1]
        n = int(math.dist(a, b) // 22)
        for k in range(0, n, 2):
            p, q = k / max(n, 1), (k + 1) / max(n, 1)
            d.line(
                [(a[0] + (b[0] - a[0]) * p, a[1] + (b[1] - a[1]) * p),
                 (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q)],
                fill=PALETTE["accent"], width=7)
    # vehicle body
    d.rounded_rectangle([pos[0] - 26, pos[1] - 17, pos[0] + 26, pos[1] + 17],
                        8, fill=PALETTE["ink"])
    # target mark (Princip) and label
    tgt = cfg["target"]
    if rel > 1.1:
        d.ellipse([tgt["cx"] - 14, tgt["cy"] - 14,
                   tgt["cx"] + 14, tgt["cy"] + 14], fill=PALETTE["ink"])
        n_chars = int((rel - 1.1) * 20)
        d.text(tgt["label_xy"], tgt["label"][:n_chars],
               font=_font("mono", 26), fill=PALETTE["ink"])
    # red target circle (wobbly)
    circ = cfg["circle"]
    if rel > circ["start_rel"]:
        u2 = _clip01((rel - circ["start_rel"]) / circ["duration"])
        pts = []
        for i in range(int(60 * u2) + 2):
            th = -1.6 + 2 * math.pi * 1.05 * i / 60
            px = circ["cx"] + circ["rx"] * math.cos(th) + _jitter(t, i, 2)
            py = circ["cy"] + circ["ry"] * math.sin(th) + _jitter(t, i + 9, 2)
            pts.append((px, py))
        d.line(pts, fill=PALETTE["accent"], width=7)
        d.text((560, 470),
               cfg["wrong_turn_text"][:int((rel - circ["start_rel"] - 0.05) * 30)],
               font=_font("mono", 30), fill=PALETTE["accent"])
    return im


# ---- scene 2: side-view street --------------------------------------------

def _draw_car(d: ImageDraw.ImageDraw, x: float, y: float,
              t: float, spin: float):
    """Open-top touring car in flat silhouette."""
    # body (chassis)
    _wpoly(d,
           [(x - 300, y - 40), (x + 260, y - 40),
            (x + 300, y - 110), (x + 330, y - 110),
            (x + 330, y + 20), (x - 310, y + 20)],
           t, 300, PALETTE["dark"])
    # hood
    _wpoly(d,
           [(x + 220, y - 40), (x + 330, y - 40),
            (x + 330, y + 20), (x + 220, y + 20)],
           t, 310, (70, 52, 36))
    # headlight
    _wline(d, [(x + 330, y - 30), (x + 350, y - 30)], t, 320,
           PALETTE["ink"], 10)
    # folded canvas top support
    _wline(d, [(x - 60, y - 40), (x - 140, y - 210)], t, 330,
           PALETTE["ink"], 8)
    _wpoly(d,
           [(x - 320, y - 60), (x - 240, y - 200),
            (x - 200, y - 200), (x - 260, y - 40)],
           t, 335, (110, 88, 64))
    # passengers: left (big-hat), centre (plumed helmet), right (driver)
    for pxoff, k in ((-150, 0), (-60, 1), (120, 2)):
        px = x + pxoff
        body_col = (205, 196, 176) if k == 1 else (60, 46, 34)
        _wpoly(d,
               [(px - 30, y - 40), (px + 30, y - 40),
                (px + 26, y - 130), (px - 26, y - 130)],
               t, 340 + k * 10, body_col)
        # head
        d.ellipse([px - 22 + _jitter(t, k), y - 178,
                   px + 22 + _jitter(t, k), y - 132],
                  fill=(196, 170, 136), outline=PALETTE["ink"], width=3)
        if k == 0:
            # sun hat
            d.ellipse([px - 55, y - 200, px + 55, y - 168],
                      fill=(60, 46, 34), outline=PALETTE["ink"], width=3)
            d.ellipse([px - 25, y - 225, px + 25, y - 180], fill=(60, 46, 34))
        if k == 1:
            # plumed helmet
            d.rectangle([px - 22, y - 200, px + 22, y - 172], fill=(60, 46, 34))
            for f in range(7):
                _wline(d, [(px, y - 200),
                           (px + 30 - f * 10, y - 245 + abs(f - 3) * 6)],
                       t, 360 + f, (110, 120, 80), 5)
        if k == 2:
            # cap
            d.rectangle([px - 24, y - 192, px + 24, y - 172], fill=PALETTE["ink"])
    # wheels + spokes
    for wx in (x - 200, x + 200):
        d.ellipse([wx - 75, y - 35, wx + 75, y + 115], fill=(40, 30, 22))
        d.ellipse([wx - 55, y - 15, wx + 55, y + 95], fill=(120, 96, 70))
        for s in range(8):
            a = spin + s * math.pi / 4
            d.line([(wx, y + 40),
                    (wx + 52 * math.cos(a), y + 40 + 52 * math.sin(a))],
                   fill=PALETTE["ink"], width=5)
        d.ellipse([wx - 12, y + 28, wx + 12, y + 52], fill=PALETTE["ink"])


def _draw_figure(d: ImageDraw.ImageDraw, x: float, y: float,
                 t: float, k: int, col=None, arm: float = 0.0,
                 scale: float = 1.0):
    """Flat silhouette figure. arm=0 down, arm=1 raised to point forward."""
    if col is None:
        col = PALETTE["ink"]
    s = scale
    # body
    _wpoly(d,
           [(x - 34 * s, y), (x + 34 * s, y),
            (x + 40 * s, y - 170 * s), (x - 40 * s, y - 170 * s)],
           t, k, col, PALETTE["ink"], 3)
    # head
    d.ellipse([x - 26 * s, y - 230 * s, x + 26 * s, y - 172 * s], fill=col)
    # hat
    d.rectangle([x - 30 * s, y - 238 * s, x + 30 * s, y - 222 * s], fill=col)
    # legs
    for lx in (-18, 18):
        _wline(d, [(x + lx * s, y), (x + lx * s, y + 120 * s)],
               t, k + 5 + lx, col, int(18 * s))
    # pointing arm
    sx, sy = x + 30 * s, y - 150 * s
    _wline(d,
           [(sx, sy),
            (sx + 120 * s * math.sin(arm * math.pi / 2),
             sy + 120 * s * math.cos(arm * math.pi / 2))],
           t, k + 9, col, int(16 * s))


def draw_street_scene(t: float) -> Image.Image:
    cfg = STREET_SCENE
    im = Image.new("RGB", (W, H), PALETTE["paper"])
    d = ImageDraw.Draw(im)
    lt = t - S2
    # sky gradient
    for i in range(0, 520, 8):
        row = tuple(int(c * (0.92 + 0.08 * i / 520)) for c in PALETTE["paper"])
        d.rectangle([0, i, W, i + 8], fill=row)
    # buildings
    for i, x0 in enumerate(cfg["buildings"]):
        top = 150 + (i % 2) * 70
        fill = (196, 174, 138) if i % 2 else (182, 158, 122)
        _wpoly(d,
               [(x0, top), (x0 + 400, top),
                (x0 + 400, 760), (x0, 760)],
               t, 400 + i * 20, fill, PALETTE["ink"], 4)
        # windows
        for r in range(3):
            for c in range(3):
                wx, wy = x0 + 50 + c * 120, top + 50 + r * 150
                if wy + 90 < 640:
                    _wpoly(d,
                           [(wx, wy), (wx + 70, wy),
                            (wx + 70, wy + 100), (wx, wy + 100)],
                           t, 500 + i * 30 + r * 3 + c,
                           (98, 76, 54), PALETTE["ink"], 3)
    # deli shop front with striped awning
    deli = cfg["deli"]
    _wpoly(d,
           [(deli["x0"], 560), (deli["x1"], 560),
            (deli["x1"] - 20, 620), (deli["x0"] + 20, 620)],
           t, 600, (140, 112, 80))
    for k in range(8):
        d.line([(deli["x0"] + 20 + k * 48, 562),
                (deli["x0"] + 30 + k * 48, 618)],
               fill=PALETTE["paper"], width=10)
    d.text((deli["x0"] + 60, 640), deli["label"],
           font=_font("serif", 40), fill=PALETTE["ink"])
    # sidewalk + road
    d.rectangle([0, 760, W, 820], fill=(170, 146, 110))
    d.line([(0, 820), (W, 820)], fill=PALETTE["ink"], width=5)
    d.rectangle([0, 820, W, H], fill=(196, 176, 140))
    for k in range(0, W, 140):
        d.line([(k, 960), (k + 70, 960)], fill=(170, 150, 116), width=6)
    # crowd silhouettes along back edge of road
    for i, cx in enumerate(range(80, W, 115)):
        if deli["x0"] - 20 < cx < deli["x1"] - 20:
            continue
        bob = math.sin(t * 3 + i) * 3
        col = (118, 94, 68) if i % 2 else (100, 80, 58)
        _draw_figure(d, cx, 790 + bob, t, 700 + i * 11,
                     col=col, arm=0, scale=0.8)
    # vehicle: enters from right, slows, stalls, small jolt
    if lt < 1.6:
        cx = cfg["car_enter_from"] - (cfg["car_enter_from"] - cfg["car_stop_x"] - 30) * _smoothstep(lt / 1.6)
    elif lt < 2.0:
        cx = cfg["car_stop_x"] - 30 + 30 * _smoothstep((lt - 1.6) / 0.4)
    else:
        cx = cfg["car_stop_x"]
    spin = -cx / 75
    jolt = math.sin(lt * 60) * 3 if 1.6 < lt < 2.0 else 0
    _draw_car(d, cx, 870 + jolt, t, spin)
    # subject stepping forward from crowd
    sx_start = cfg["subject_start_x"]
    sx_end = cfg["subject_end_x"]
    sx = sx_start + (sx_end - sx_start) * _smoothstep((lt - 2.5) / 0.7)
    arm_rel_t = lt - cfg["subject_arm_start_rel"]
    arm = _smoothstep(arm_rel_t / cfg["subject_arm_duration"])
    _draw_figure(d, sx, 930, t, 900, col=(24, 18, 12), arm=arm, scale=1.25)
    # subject label with leader line
    if 2.6 < lt < 4.0:
        n = int((lt - 2.6) * 18)
        d.text((sx - 90, 560), cfg["subject_label"][:n],
               font=_font("mono", 32), fill=PALETTE["accent"])
        d.line([(sx, 600), (sx, 660)], fill=PALETTE["accent"], width=4)
    # smoke after impact
    impact = CONFIG["impact_t"]
    if impact is not None:
        st = t - impact
        if st > 0:
            for k in range(6):
                r = 20 + st * 60 + k * 8
                ox = sx + 200 + k * 25 + st * 40
                oy = 700 - k * 10 - st * 30
                if _clip01(1 - st / 1.6) * 160 > 0:
                    d.ellipse([ox - r, oy - r, ox + r, oy + r],
                              fill=(236, 226, 206))
    return im


# ---- scene 3: intertitle card ----------------------------------------------

def draw_intertitle(t: float) -> Image.Image:
    im = Image.new("RGB", (W, H), (18, 14, 10))
    d = ImageDraw.Draw(im)
    # double border
    d.rectangle([180, 140, W - 180, H - 140],
                outline=(200, 180, 140), width=4)
    d.rectangle([200, 160, W - 200, H - 160],
                outline=(200, 180, 140), width=1)
    # red corner dots
    for (x, y) in ((200, 160), (W - 200, 160),
                   (200, H - 160), (W - 200, H - 160)):
        d.ellipse([x - 12, y - 12, x + 12, y + 12],
                  fill=PALETTE["accent"])
    # lines
    y = 330
    for text, size, font_name in INTERTITLE_LINES:
        f = _font(font_name, size)
        tw = f.getbbox(text)[2]
        d.text(((W - tw) / 2, y), text, font=f, fill=(232, 218, 190))
        y += int(size * 1.6)
    # red divider line between lines
    d.line([(W / 2 - 160, 460), (W / 2 + 160, 460)],
           fill=PALETTE["accent"], width=4)
    return im


# ---- film treatment --------------------------------------------------------

_yy, _xx = np.ogrid[:H, :W]
_VIG = (1 - 0.62 * np.clip(
    ((_xx - W / 2) / (W * 0.58)) ** 2
    + ((_yy - H / 2) / (H * 0.58)) ** 2, 0, 1))[..., None].astype(np.float32)


def apply_film_treatment(img: Image.Image, t: float, fi: int) -> np.ndarray:
    a = np.asarray(img).astype(np.float32)
    # sepia grade, preserving red
    g = a.mean(axis=2, keepdims=True)
    sep = np.concatenate([g * 1.07, g * 0.95, g * 0.78], 2)
    red_mask = ((a[..., 0] > a[..., 1] * 1.6) & (a[..., 0] > 120))[..., None]
    a = np.where(red_mask, a, sep * 0.85 + a * 0.15)
    rng = np.random.default_rng(fi)
    # flicker
    a *= 0.93 + 0.07 * rng.random()
    # vignette + grain
    a = a * _VIG + rng.normal(0, 13, (H, W, 1))
    out = np.clip(a, 0, 255).astype(np.uint8)
    # scratches (0 to 2 per frame)
    for _ in range(rng.integers(0, 3)):
        x = int(rng.integers(0, W))
        colr = (235, 225, 200) if rng.random() < 0.6 else (40, 30, 20)
        cv2.line(out, (x, 0), (x + int(rng.integers(-20, 20)), H), colr, 1)
    # dust specks
    for _ in range(rng.integers(2, 8)):
        cx, cy = int(rng.integers(0, W)), int(rng.integers(0, H))
        r = int(rng.integers(1, 4))
        cv2.circle(out, (cx, cy), r, (25, 18, 12), -1)
    # gate weave — small translation each frame
    M = np.float32([[1, 0, rng.normal(0, 1.5)],
                    [0, 1, rng.normal(0, 2.0)]])
    out = cv2.warpAffine(out, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return out


# ---- iris wipes -------------------------------------------------------------

def _iris(out: np.ndarray, r: float) -> np.ndarray:
    mask = ((_xx - W / 2) ** 2 + (_yy - H / 2) ** 2 <= r * r).astype(np.float32)
    mask = cv2.GaussianBlur(mask, (0, 0), 6)[..., None]
    return (out.astype(np.float32) * mask).astype(np.uint8)


# ---- master frame function ------------------------------------------------

def render_frame(fi: int) -> np.ndarray:
    t = fi / FPS
    impact = CONFIG["impact_t"]
    # animate on twos except at the impact moment
    if impact is not None and impact - 0.05 < t < impact + 0.35:
        tq = t
    else:
        tq = math.floor(t * 12) / 12
    if t < S2:
        img = draw_map_scene(tq)
    elif t < TI:
        img = draw_street_scene(tq)
    else:
        img = draw_intertitle(tq)
    out = apply_film_treatment(img, t, fi)
    # impact flash and small frame-jump
    if impact is not None:
        st = t - impact
        if 0 <= st < 0.25:
            k = 1 - st / 0.25
            out = np.clip(out.astype(np.float32) + 230 * k, 0, 255).astype(np.uint8)
            sh = int(16 * k)
            out = np.roll(out, sh, axis=0)
    # iris wipes in/out of the insert and between scenes
    full_r = math.hypot(W / 2, H / 2)
    if t < T0 + 0.6:
        out = _iris(out, full_r * _smoothstep((t - T0) / 0.6))
    if S2 - 0.25 < t < S2:
        out = _iris(out, full_r * (1 - _smoothstep((t - (S2 - 0.25)) / 0.25)))
    if S2 <= t < S2 + 0.3:
        out = _iris(out, full_r * _smoothstep((t - S2) / 0.3))
    if TI - 0.3 < t < TI:
        out = _iris(out, full_r * (1 - _smoothstep((t - (TI - 0.3)) / 0.3)))
    if TI <= t < TI + 0.3:
        out = _iris(out, full_r * _smoothstep((t - TI) / 0.3))
    if t > T1 - 0.45:
        out = _iris(out, full_r * (1 - _smoothstep((t - (T1 - 0.45)) / 0.45)))
    # RGB -> BGR for ffmpeg
    return cv2.cvtColor(out, cv2.COLOR_RGB2BGR)


# ═══════════════════════════════════════════════════════════════════════════
# ENTRYPOINT
# ═══════════════════════════════════════════════════════════════════════════

def _load_config_file(path: str):
    global CONFIG, PALETTE, MAP_SCENE, STREET_SCENE, INTERTITLE_LINES
    global T0, T1, S2, TI
    cfg = json.load(open(path))
    CONFIG.update(cfg.get("CONFIG", {}))
    PALETTE.update(cfg.get("PALETTE", {}))
    MAP_SCENE.update(cfg.get("MAP_SCENE", {}))
    STREET_SCENE.update(cfg.get("STREET_SCENE", {}))
    if "INTERTITLE_LINES" in cfg:
        INTERTITLE_LINES[:] = [tuple(l) for l in cfg["INTERTITLE_LINES"]]
    T0 = CONFIG["insert_t0"]
    T1 = CONFIG["insert_t1"]
    S2 = T0 + CONFIG["scene2_offset"]
    TI = T0 + CONFIG["intertitle_offset"]


if __name__ == "__main__":
    scene_file = os.environ.get("VINTAGE_SCENE")
    if scene_file and os.path.exists(scene_file):
        _load_config_file(scene_file)

    if len(sys.argv) < 2:
        print("Usage: vintage_reel.py stills t1,t2,... | full", file=sys.stderr)
        sys.exit(2)

    mode = sys.argv[1]
    if mode == "stills":
        for s in sys.argv[2].split(","):
            img = render_frame(int(float(s) * FPS))
            cv2.imwrite(f"v_{s}.jpg", img)
    elif mode == "full":
        start_fi = int(T0 * FPS)
        end_fi = int(T1 * FPS)
        proc = subprocess.Popen(
            ["ffmpeg", "-y", "-loglevel", "error",
             "-f", "rawvideo", "-pix_fmt", "bgr24",
             "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
             "-c:v", "libx264", "-preset", "veryfast",
             "-crf", str(CONFIG["crf"]),
             "-pix_fmt", "yuv420p", "vintage.mp4"],
            stdin=subprocess.PIPE)
        for fi in range(start_fi, end_fi):
            proc.stdin.write(render_frame(fi).tobytes())
        proc.stdin.close()
        proc.wait()
    else:
        print(f"Unknown mode: {mode}", file=sys.stderr)
        sys.exit(2)
