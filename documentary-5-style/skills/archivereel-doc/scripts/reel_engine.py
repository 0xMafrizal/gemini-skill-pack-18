"""
archivereel reel_engine.py — evidence-board documentary renderer.

Fresh code, not forked from any other plugin. Produces: one continuous camera
over a dark-teal surface with a tinted map, pinned photo cards with cream
borders, red accent marks (circles / strings / stamps), typed name tags,
year and thesis slates, glitch end title, grain and vignette.

Per-video editing lives in the DATA block at the top of this file (CONFIG dict,
KEYFRAMES, CARDS, TAGS, STRINGS, CIRCLES, ROUTE, SLATES). The machinery below
should not change.

Modes:
    python3 reel_engine.py stills t1,t2,t3,...     -> stills.mp4
    python3 reel_engine.py full START END out.mp4  -> frame range render
    python3 reel_engine.py probe                   -> prints camera coverage
"""
from __future__ import annotations
import sys
import os
import math
import json
import subprocess
from dataclasses import dataclass, field
from typing import Optional, Sequence

import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter


# ═══════════════════════════════════════════════════════════════════════════
# DATA — edit per video
# ═══════════════════════════════════════════════════════════════════════════

CONFIG = dict(
    out_w=1920, out_h=1080, fps=30, duration_s=92.6,
    world_w=4800, world_h=3600,
    card_scale=2.5,                     # px per world unit on source cards
    bg_bgr=(42, 40, 22),                # dark teal in BGR
    accent_rgb=(208, 49, 45),           # the one red
    cream_rgb=(234, 227, 210),          # paper border
    ink_rgb=(235, 235, 228),            # label text
    mono_font="/usr/share/fonts/truetype/freefont/FreeMonoBold.ttf",
    serif_font="/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf",
    grain_sigma=7.0,
    vignette_amount=0.45,
    crf_master=18,
)

# fonts fallback
_FONT_FALLBACKS = {
    "/usr/share/fonts/truetype/freefont/FreeMonoBold.ttf":
        "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf",
    "/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf":
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
}

# Per-video asset paths — rewritten by the shot planner
ASSETS: dict[str, str] = {}

# Tinted map inset — set to None for a plain surface (scrapbook, chalkboard)
MAP_PLACEMENT: Optional[dict] = None

# Camera path. Pairs: short move, long drift, so the camera is never resting.
# (time_s, world_cx, world_cy, zoom, rot_deg)
KEYFRAMES: list[tuple[float, float, float, float, float]] = []

# Pinned photo cards. Each dict = {image_key, cx, cy, rot_deg, appear_t, world_width}
CARDS: list[dict] = []

# Typed name tags. (world_anchor, text, start_t, (screen_off_x, screen_off_y))
TAGS: list[tuple] = []

# Red strings. (A, B, start_t, duration_s, "string")
STRINGS: list[tuple] = []

# Hand-drawn wobbly red circles. (centre, rx, ry, start_t, duration_s)
CIRCLES: list[tuple] = []

# Dashed red route. {"waypoints": [(x,y),...], "start_t": float, "duration_s": float}
ROUTE: Optional[dict] = None

# Year / thesis / title slates — render in screen space on top of everything.
SLATES: dict = {
    # "year":   {"t_in": 5.2, "t_out": 7.8, "label": "28 JUNE", "year": "1914"},
    # "thesis": {"t_in": 20.1, "t_out": 28.7,
    #            "mono_line": "NOT JUST A MURDER.", "serif_line": "A SPARK."},
    # "title":  {"t_in": 89.6, "serif": "SARAJEVO, 1914", "mono": "THE SPARK"},
}

# Shake and flash cues (impact timings). List of seconds at which to shake+flash.
IMPACT_CUES: list[float] = []

# Fact-check banner overlay (set by shot planner if master prompt output had one).
# {"t_out": 4.0, "text": "FACT-CHECKED: every claim verified against primary sources."}
FACT_CHECK_BANNER: Optional[dict] = None


# ═══════════════════════════════════════════════════════════════════════════
# MACHINERY — do not edit per video
# ═══════════════════════════════════════════════════════════════════════════

W = CONFIG["out_w"]
H = CONFIG["out_h"]
FPS = CONFIG["fps"]
WW = CONFIG["world_w"]
WH = CONFIG["world_h"]
K_CARD = CONFIG["card_scale"]
_rng = np.random.default_rng(42)


def _resolve_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    if not os.path.exists(path):
        path = _FONT_FALLBACKS.get(path, path)
    return ImageFont.truetype(path, int(size))


def _clip01(x: float) -> float:
    return max(0.0, min(1.0, x))


def _smoothstep(x: float) -> float:
    x = _clip01(x)
    return x * x * (3 - 2 * x)


def _eased(x: float) -> float:
    x = _clip01(x)
    return 4 * x * x * x if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def _backout(x: float, s: float = 1.7) -> float:
    x = _clip01(x) - 1
    return 1 + (s + 1) * x ** 3 + s * x ** 2


# ---- surface background ----------------------------------------------------

def _build_map_tint(surface: np.ndarray) -> np.ndarray:
    if not MAP_PLACEMENT:
        return surface
    p = MAP_PLACEMENT
    src = cv2.imread(p["path"])
    if src is None:
        print(f"WARN: map file {p['path']} not found", file=sys.stderr)
        return surface
    gray = cv2.cvtColor(src, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
    scale = p["scale"]
    gray = cv2.resize(gray, (int(p["src_w"] * scale), int(p["src_h"] * scale)),
                      interpolation=cv2.INTER_CUBIC)
    gray = cv2.GaussianBlur(gray, (0, 0), 1.2)
    dark = np.array([40, 38, 20], np.float32)
    light = np.array([150, 150, 112], np.float32)
    tint = dark + (light - dark) * gray[..., None]
    mh, mw = gray.shape
    fy = np.minimum(np.arange(mh), np.arange(mh)[::-1]) / 320.0
    fx = np.minimum(np.arange(mw), np.arange(mw)[::-1]) / 320.0
    feather = np.clip(np.minimum(fy[:, None], fx[None, :]), 0, 1)[..., None] * 0.8
    x0, y0 = int(p["world_x"]), int(p["world_y"])
    y1, x1 = min(y0 + mh, WH), min(x0 + mw, WW)
    th, tw = y1 - y0, x1 - x0
    if th <= 0 or tw <= 0:
        return surface
    region = surface[y0:y1, x0:x1]
    f = feather[:th, :tw]
    surface[y0:y1, x0:x1] = region * (1 - f) + tint[:th, :tw] * f
    return surface


def build_surface() -> np.ndarray:
    """Base world-space surface: dark teal plus optional tinted map and a grid."""
    bg_bgr = np.array(CONFIG["bg_bgr"], np.float32)
    surface = np.zeros((WH, WW, 3), np.float32) + bg_bgr
    # subtle low-freq noise
    rough = cv2.resize(_rng.random((WH // 40, WW // 40)).astype(np.float32),
                       (WW, WH), interpolation=cv2.INTER_CUBIC)
    surface += (rough[..., None] - 0.5) * 14
    # optional tinted map inset
    surface = _build_map_tint(surface)
    # faint grid lines every 250 world units
    for g in range(0, WW, 250):
        surface[:, g:g + 2] += 6
    for g in range(0, WH, 250):
        surface[g:g + 2, :] += 6
    return np.clip(surface, 0, 255).astype(np.uint8)


def map_coord(px: float, py: float) -> tuple[float, float]:
    """Convert map source-image pixel coordinates to world coordinates."""
    if not MAP_PLACEMENT:
        raise RuntimeError("MAP_PLACEMENT is not configured.")
    p = MAP_PLACEMENT
    return (p["world_x"] + px * p["scale"], p["world_y"] + py * p["scale"])


# ---- cards -----------------------------------------------------------------

def build_photo_card(path: str, world_w: float,
                     border_world: float = 14,
                     crop: Optional[tuple] = None,
                     grayscale: bool = False) -> np.ndarray:
    """Return an RGBA BGRA image of a card: shadow, cream border, inner photo."""
    im = Image.open(path).convert("RGB")
    if crop:
        im = im.crop(crop)
    if grayscale:
        im = im.convert("L").convert("RGB")
    pw = int(world_w * K_CARD)
    ph = int(im.height * pw / im.width)
    im = im.resize((pw, ph), Image.LANCZOS)
    b = int(border_world * K_CARD)
    pad = int(50 * K_CARD)
    inner_w, inner_h = pw + 2 * b, ph + 2 * b
    canvas = Image.new("RGBA", (inner_w + 2 * pad, inner_h + 2 * pad), (0, 0, 0, 0))
    # drop shadow
    shadow = Image.new("L", canvas.size, 0)
    ImageDraw.Draw(shadow).rectangle(
        [pad, pad + 16 * K_CARD, pad + inner_w, pad + inner_h + 16 * K_CARD],
        fill=130)
    shadow = shadow.filter(ImageFilter.GaussianBlur(14 * K_CARD))
    canvas.paste((0, 0, 0, 255), (0, 0), shadow)
    # cream paper
    paper = Image.new("RGBA", (inner_w, inner_h), CONFIG["cream_rgb"] + (255,))
    paper.paste(im, (b, b))
    canvas.alpha_composite(paper, (pad, pad))
    arr = np.array(canvas)
    return cv2.cvtColor(arr, cv2.COLOR_RGBA2BGRA)


def build_text_card(lines: Sequence[tuple[str, int]], world_w: float,
                    world_h: float) -> np.ndarray:
    """Build a typed-note card. lines = [(text, font_size_world), ...]."""
    pw, ph = int(world_w * K_CARD), int(world_h * K_CARD)
    pad = int(50 * K_CARD)
    canvas = Image.new("RGBA", (pw + 2 * pad, ph + 2 * pad), (0, 0, 0, 0))
    shadow = Image.new("L", canvas.size, 0)
    ImageDraw.Draw(shadow).rectangle(
        [pad, pad + 16 * K_CARD, pad + pw, pad + ph + 16 * K_CARD], fill=130)
    canvas.paste((0, 0, 0, 255), (0, 0), shadow.filter(ImageFilter.GaussianBlur(14 * K_CARD)))
    paper = Image.new("RGBA", (pw, ph), (228, 218, 196, 255))
    d = ImageDraw.Draw(paper)
    for i in range(0, ph, int(26 * K_CARD)):
        d.line([(0, i), (pw, i)], fill=(205, 196, 176), width=2)
    y = 40 * K_CARD
    for text, size in lines:
        d.text((36 * K_CARD, y), text,
               font=_resolve_font(CONFIG["mono_font"], size * K_CARD),
               fill=(40, 36, 32))
        y += size * K_CARD * 1.7
    canvas.alpha_composite(paper, (pad, pad))
    return cv2.cvtColor(np.array(canvas), cv2.COLOR_RGBA2BGRA)


def build_stamp(text: str) -> np.ndarray:
    """Red-bordered stamp ('FAILED', 'DENIED') with noisy alpha for the weathered look."""
    f = _resolve_font(CONFIG["serif_font"], 120 * K_CARD)
    tw = f.getbbox(text)[2] + 60 * K_CARD
    th = 170 * K_CARD
    c = Image.new("RGBA", (int(tw), int(th)), (0, 0, 0, 0))
    d = ImageDraw.Draw(c)
    d.rectangle([6 * K_CARD, 6 * K_CARD, tw - 6 * K_CARD, th - 6 * K_CARD],
                outline=CONFIG["accent_rgb"] + (235,), width=int(9 * K_CARD))
    d.text((30 * K_CARD, 12 * K_CARD), text, font=f,
           fill=CONFIG["accent_rgb"] + (235,))
    arr = np.array(c)
    mask = _rng.random(arr.shape[:2]) > 0.22
    arr[..., 3] = arr[..., 3] * mask
    return cv2.cvtColor(arr, cv2.COLOR_RGBA2BGRA)


# ---- camera ----------------------------------------------------------------

def sample_camera(t: float) -> tuple[float, float, float, float]:
    """Return (cx, cy, zoom, rot_deg) at time t by interpolating KEYFRAMES."""
    if not KEYFRAMES:
        return (WW / 2, WH / 2, 1.0, 0.0)
    if t <= KEYFRAMES[0][0]:
        return KEYFRAMES[0][1:]
    if t >= KEYFRAMES[-1][0]:
        return KEYFRAMES[-1][1:]
    for i in range(len(KEYFRAMES) - 1):
        a, b = KEYFRAMES[i], KEYFRAMES[i + 1]
        if a[0] <= t <= b[0]:
            u = _eased((t - a[0]) / max(b[0] - a[0], 1e-6))
            cx = a[1] + (b[1] - a[1]) * u
            cy = a[2] + (b[2] - a[2]) * u
            # zoom interpolate in log space
            zoom = math.exp(math.log(a[3]) + (math.log(b[3]) - math.log(a[3])) * u)
            rot = a[4] + (b[4] - a[4]) * u
            return (cx, cy, zoom, rot)
    return KEYFRAMES[-1][1:]


def world_to_screen(p: tuple[float, float], cam: tuple) -> tuple[float, float]:
    cx, cy, z, r = cam
    a = math.radians(-r)
    x, y = (p[0] - cx) * z, (p[1] - cy) * z
    sx = x * math.cos(a) - y * math.sin(a) + W / 2
    sy = x * math.sin(a) + y * math.cos(a) + H / 2
    return (sx, sy)


def world_warp_M(cam: tuple) -> np.ndarray:
    cx, cy, z, r = cam
    a = math.radians(-r)
    c, s = math.cos(a) * z, math.sin(a) * z
    return np.array(
        [[c, -s, W / 2 - c * cx + s * cy],
         [s,  c, H / 2 - s * cx - c * cy]],
        np.float32)


def _card_warp_M(card_img: np.ndarray, cx: float, cy: float, rot_deg: float,
                 cam: tuple, scale_mod: float = 1.0, dy: float = 0.0) -> np.ndarray:
    h, w = card_img.shape[:2]
    rr = math.radians(rot_deg)
    k = scale_mod / K_CARD
    c, s = math.cos(rr) * k, math.sin(rr) * k
    L = np.array(
        [[c, -s, cx - (c * w / 2 - s * h / 2)],
         [s,  c, cy + dy - (s * w / 2 + c * h / 2)],
         [0,  0, 1]])
    Wm = np.vstack([world_warp_M(cam), [0, 0, 1]])
    return (Wm @ L)[:2].astype(np.float32)


def _blend_rgba(frame: np.ndarray, bgra: np.ndarray, M: np.ndarray):
    warped = cv2.warpAffine(bgra, M, (W, H),
                            flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    a = warped[..., 3:4].astype(np.float32) / 255
    frame[:] = frame * (1 - a) + warped[..., :3] * a


# ---- overlays: red marks + typed tags --------------------------------------

def _wobble_ellipse(c: tuple, rx: float, ry: float, progress: float,
                    cam: tuple, seed: float) -> np.ndarray:
    n = int(90 * progress) + 2
    pts = []
    for i in range(n):
        th = -2.3 + 2 * math.pi * 1.08 * (i / 89.0)
        jit = 1 + 0.04 * math.sin(i * 0.7 + seed)
        pts.append(world_to_screen(
            (c[0] + rx * jit * math.cos(th), c[1] + ry * jit * math.sin(th)),
            cam))
    return np.array(pts, np.int32)


def draw_overlays_rgb(img_bgr: np.ndarray, t: float, cam: tuple,
                      cards_cache: dict) -> np.ndarray:
    pil = Image.fromarray(cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB))
    d = ImageDraw.Draw(pil, "RGBA")
    red = CONFIG["accent_rgb"]
    zoom = cam[2]

    # red circles with hand-drawn wobble
    for c, rx, ry, t0, du in CIRCLES:
        if t < t0:
            continue
        pts = _wobble_ellipse(c, rx, ry, _clip01((t - t0) / du), cam, seed=t0)
        d.line([tuple(p) for p in pts], fill=red + (240,),
               width=max(3, int(5 * zoom)), joint="curve")

    # red strings with parabolic sag
    for A, B, t0, du, kind in STRINGS:
        if t < t0:
            continue
        u = _eased((t - t0) / du)
        a = world_to_screen(A, cam)
        b0 = world_to_screen(B, cam)
        bx = a[0] + (b0[0] - a[0]) * u
        by = a[1] + (b0[1] - a[1]) * u + math.sin(u * math.pi) * 25 * zoom
        d.line([a, (bx, by)], fill=red + (230,),
               width=max(2, int(4 * zoom)))
        for p in (a, (bx, by)):
            d.ellipse([p[0] - 7, p[1] - 7, p[0] + 7, p[1] + 7],
                      fill=red + (255,))

    # dashed route
    if ROUTE and t > ROUTE["start_t"]:
        rt_u = _clip01((t - ROUTE["start_t"]) / max(ROUTE["duration_s"], 1e-3))
        pts = [world_to_screen(p, cam) for p in ROUTE["waypoints"]]
        segs = len(pts) - 1
        L = rt_u * segs
        for i in range(segs):
            if L <= i:
                break
            f = min(1.0, L - i)
            a, b = pts[i], pts[i + 1]
            b_now = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
            n_dash = int(math.dist(a, b_now) // 14)
            for k in range(0, n_dash, 2):
                p, q = k / max(n_dash, 1), min(1, (k + 1) / max(n_dash, 1))
                d.line(
                    [(a[0] + (b_now[0] - a[0]) * p,
                      a[1] + (b_now[1] - a[1]) * p),
                     (a[0] + (b_now[0] - a[0]) * q,
                      a[1] + (b_now[1] - a[1]) * q)],
                    fill=red + (240,), width=5)

    # typed name tags
    tag_font = _resolve_font(CONFIG["mono_font"], 30)
    for anchor, text, t0, (ox, oy) in TAGS:
        if t < t0:
            continue
        life = 1 - _smoothstep((t - t0 - 7) / 0.5)
        if t > CONFIG["duration_s"] - 7.3:  # NETWORK_REVEAL: tags return
            life = max(life, _smoothstep((t - (CONFIG["duration_s"] - 7.3)) / 0.6))
        if life <= 0:
            continue
        la = int(235 * life)
        n_vis = min(len(text), int((t - t0) * 22))
        s = text[:n_vis]
        if n_vis < len(text) or (int(t * 2.5) % 2 == 0 and t - t0 < 3):
            s += "_"
        p = world_to_screen(anchor, cam)
        q = (p[0] + ox, p[1] + oy)
        if not (-400 < q[0] < W + 100 and -100 < q[1] < H + 100):
            continue
        tw = tag_font.getbbox(text + "_")[2]
        d.line([p, (q[0], q[1] + 22)], fill=red + (la,), width=2)
        d.ellipse([p[0] - 6, p[1] - 6, p[0] + 6, p[1] + 6], fill=red + (la,))
        d.rectangle([q[0] - 10, q[1] - 4, q[0] + tw + 10, q[1] + 44],
                    fill=(14, 14, 14, la))
        d.text((q[0], q[1] + 2), s, font=tag_font,
               fill=CONFIG["ink_rgb"] + (la,))

    return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)


# ---- screen-space slates ---------------------------------------------------

def _text_center(draw: ImageDraw.ImageDraw, y: int, s: str,
                 font: ImageFont.FreeTypeFont, fill: tuple):
    tw = font.getbbox(s)[2]
    draw.text(((W - tw) / 2, y), s, font=font, fill=fill)


def render_slates(img_bgr: np.ndarray, t: float) -> np.ndarray:
    out = img_bgr.astype(np.float32)

    # YEAR SLATE
    if "year" in SLATES:
        s = SLATES["year"]
        t_in, t_out = s["t_in"], s["t_out"]
        if t_in < t < t_out:
            a = _smoothstep((t - t_in) / 0.3) * (1 - _smoothstep((t - (t_out - 0.4)) / 0.4))
            out *= 1 - 0.45 * a
            flicker = math.exp(-(t - t_in) * 5) * a
            yy, xx = np.ogrid[:H, :W]
            g = np.exp(-(((xx - W / 2) / 700) ** 2 + ((yy - H / 2) / 400) ** 2))
            out += (g * flicker * 120)[..., None] * np.array([40, 120, 230]) / 230
            pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB))
            d = ImageDraw.Draw(pil, "RGBA")
            # year rolls up across 0.7 sec
            full_year = s.get("year", "0000")
            roll = int(_clip01((t - (t_in + 0.2)) / 0.7) * (len(full_year) + 4))
            year_text = full_year[:min(len(full_year), roll)] + ("" if roll >= len(full_year) else "_")
            al = int(255 * a)
            _text_center(d, 340, s.get("label", ""),
                         _resolve_font(CONFIG["mono_font"], 44),
                         (220, 220, 210, al))
            _text_center(d, 420, year_text if roll >= len(full_year) else full_year[:roll],
                         _resolve_font(CONFIG["serif_font"], 190),
                         (240, 236, 225, al))
            # horizontal rules either side
            d.line([(560, 540), (860, 540)], fill=(200, 200, 190, al), width=2)
            d.line([(1060, 540), (1360, 540)], fill=(200, 200, 190, al), width=2)
            return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)

    # THESIS SLATE
    if "thesis" in SLATES:
        s = SLATES["thesis"]
        t_in, t_out = s["t_in"], s["t_out"]
        if t_in < t < t_out:
            a = _smoothstep((t - t_in) / 0.5) * (1 - _smoothstep((t - (t_out - 0.6)) / 0.5))
            out *= 1 - 0.55 * a
            pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB))
            d = ImageDraw.Draw(pil, "RGBA")
            al = int(255 * a)
            mono_line = s.get("mono_line", "")
            serif_line = s.get("serif_line", "")
            f_mono = _resolve_font(CONFIG["mono_font"], 50)
            n = min(len(mono_line), int(max(0, t - t_in - 0.4) * 16))
            w_mono = f_mono.getbbox(mono_line)[2]
            x1 = (W - w_mono) / 2
            d.text((x1, 400), mono_line[:n], font=f_mono, fill=(220, 220, 212, al))
            if t > t_in + 2.1:
                u = _eased((t - (t_in + 2.1)) / 0.5)
                d.line([(x1 - 10, 432), (x1 - 10 + (w_mono + 20) * u, 432)],
                       fill=CONFIG["accent_rgb"] + (al,), width=6)
            if t > t_in + 3.8:
                f_serif = _resolve_font(CONFIG["serif_font"], 150)
                n2 = min(len(serif_line), int((t - (t_in + 3.8)) * 12))
                w_serif = f_serif.getbbox(serif_line + ".")[2]
                d.text(((W - w_serif) / 2, 500), serif_line[:n2],
                       font=f_serif, fill=(242, 238, 228, al))
                if n2 == len(serif_line):
                    d.text(((W - w_serif) / 2 + f_serif.getbbox(serif_line)[2], 500),
                           ".", font=f_serif, fill=CONFIG["accent_rgb"] + (al,))
            return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)

    # GLITCH TITLE
    if "title" in SLATES:
        s = SLATES["title"]
        t_in = s["t_in"]
        if t > t_in:
            a = _smoothstep((t - (t_in + 0.1)) / 0.6)
            fade = 1 - _smoothstep((t - (t_in + 2.2)) / 0.6)
            out *= 1 - 0.85 * a
            pil = Image.fromarray(cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB))
            d = ImageDraw.Draw(pil, "RGBA")
            f = _resolve_font(CONFIG["serif_font"], 140)
            _text_center(d, 420, s.get("serif", ""), f,
                         CONFIG["accent_rgb"] + (int(255 * a),))
            _text_center(d, 600, s.get("mono", ""),
                         _resolve_font(CONFIG["mono_font"], 40),
                         (220, 220, 212, int(255 * a)))
            final = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
            # glitch slice bursts during entry
            if t_in + 0.1 < t < t_in + 0.6:
                for _ in range(6):
                    y = int(_rng.integers(380, 640))
                    hh = int(_rng.integers(8, 30))
                    sh = int(_rng.integers(-60, 60))
                    final[y:y + hh] = np.roll(final[y:y + hh], sh, axis=1)
            return (final * fade).astype(np.uint8)

    return np.clip(out, 0, 255).astype(np.uint8)


# ---- fact-check banner overlay --------------------------------------------

def render_fact_check_banner(frame: np.ndarray, t: float) -> np.ndarray:
    if not FACT_CHECK_BANNER:
        return frame
    b = FACT_CHECK_BANNER
    t_out = b.get("t_out", 4.0)
    text = b.get("text", "")
    if t > t_out or not text:
        return frame
    alpha = _smoothstep(t / 0.5) * (1 - _smoothstep((t - (t_out - 0.6)) / 0.6))
    if alpha <= 0:
        return frame
    pil = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    d = ImageDraw.Draw(pil, "RGBA")
    f = _resolve_font(CONFIG["mono_font"], 32)
    tw = f.getbbox(text)[2] + 60
    th = 60
    bx, by = (W - tw) // 2, H - 120
    al = int(220 * alpha)
    d.rectangle([bx, by, bx + tw, by + th],
                fill=(14, 14, 14, al),
                outline=CONFIG["accent_rgb"] + (al,), width=2)
    d.text((bx + 30, by + 14), text, font=f,
           fill=(230, 230, 220, int(255 * alpha)))
    # green check mark on the left
    d.ellipse([bx + 8, by + 18, bx + 32, by + 42],
              outline=(120, 220, 140, int(255 * alpha)), width=3)
    d.line([(bx + 14, by + 30), (bx + 20, by + 36)],
           fill=(120, 220, 140, int(255 * alpha)), width=3)
    d.line([(bx + 20, by + 36), (bx + 28, by + 24)],
           fill=(120, 220, 140, int(255 * alpha)), width=3)
    return cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)


# ---- master render loop ----------------------------------------------------

def _build_cards_cache() -> list[dict]:
    cache = []
    for c in CARDS:
        if c.get("text_lines"):
            # typed-note card — no image asset needed
            img = build_text_card(c["text_lines"], c.get("world_w", 500),
                                  c.get("world_h", 400))
        else:
            key = c.get("image_key")
            path = ASSETS.get(key) if key else None
            if not path or not os.path.exists(path):
                print(f"WARN: asset '{key}' → {path} missing, card skipped",
                      file=sys.stderr)
                continue
            img = build_photo_card(path, c["world_w"],
                                   border_world=c.get("border", 14),
                                   crop=c.get("crop"),
                                   grayscale=c.get("grayscale", False))
        cache.append(dict(img=img, cx=c["cx"], cy=c["cy"],
                          rot=c["rot"], t0=c["appear_t"]))
    return cache


def _apply_impact(frame: np.ndarray, cam_list: list, t: float) -> np.ndarray:
    for st in IMPACT_CUES:
        if st < t < st + 0.35:
            k = (1 - (t - st) / 0.35) * 14
            cam_list[0] += k * math.sin(t * 90) / cam_list[2]
            cam_list[1] += k * math.cos(t * 77) / cam_list[2]
    return frame


def _impact_flash(frame_f: np.ndarray, t: float) -> np.ndarray:
    for st in IMPACT_CUES:
        if st < t < st + 0.3:
            k = 1 - (t - st) / 0.3
            frame_f = frame_f + 160 * k
            frame_f[..., 2] = np.roll(frame_f[..., 2], int(12 * k), axis=1)
            frame_f[..., 0] = np.roll(frame_f[..., 0], -int(12 * k), axis=1)
    return frame_f


def render(frame_indices, out_path: str, *, stamp_at: Optional[dict] = None):
    surface = build_surface()
    cards_cache = _build_cards_cache()
    stamp_img = build_stamp(stamp_at["text"]) if stamp_at else None

    # vignette and grain
    yy, xx = np.ogrid[:H, :W]
    vignette = 1 - CONFIG["vignette_amount"] * np.clip(
        ((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2,
        0, 1)
    vignette = vignette[..., None].astype(np.float32)
    grain_tiles = [_rng.normal(0, CONFIG["grain_sigma"], (H, W, 1)).astype(np.float32)
                   for _ in range(6)]

    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error",
         "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
         "-r", str(FPS), "-i", "-",
         "-c:v", "libx264", "-preset", "veryfast",
         "-crf", str(CONFIG["crf_master"]),
         "-pix_fmt", "yuv420p", out_path],
        stdin=subprocess.PIPE)

    for fi in frame_indices:
        t = fi / FPS
        cam = list(sample_camera(t))
        _apply_impact(None, cam, t)
        cam_t = tuple(cam)
        # world → screen warp of the surface
        frame = cv2.warpAffine(surface, world_warp_M(cam_t), (W, H),
                               flags=cv2.INTER_LINEAR,
                               borderValue=(38, 38, 24)).astype(np.float32)
        # pin cards
        for cd in cards_cache:
            if t < cd["t0"]:
                continue
            u = (t - cd["t0"]) / 0.45
            sc = 1.12 - 0.12 * _backout(u)
            dy = -60 * (1 - _eased(u))
            p = world_to_screen((cd["cx"], cd["cy"]), cam_t)
            r_bound = max(cd["img"].shape[:2]) / K_CARD * cam_t[2]
            if (p[0] + r_bound < 0 or p[0] - r_bound > W
                    or p[1] + r_bound < 0 or p[1] - r_bound > H):
                continue
            card_img = cd["img"]
            if u < 1:
                card_img = card_img.copy()
                card_img[..., 3] = (card_img[..., 3] * _smoothstep(u * 1.6)).astype(np.uint8)
            M = _card_warp_M(card_img, cd["cx"], cd["cy"], cd["rot"],
                             cam_t, sc, dy)
            _blend_rgba(frame, card_img, M)
        # stamp slam
        if stamp_img is not None and stamp_at and t > stamp_at["t"]:
            u = (t - stamp_at["t"]) / 0.2
            sc = 1.6 - 0.6 * _backout(u, 2.2)
            M = _card_warp_M(stamp_img, stamp_at["cx"], stamp_at["cy"],
                             stamp_at.get("rot", -12), cam_t, sc)
            _blend_rgba(frame, stamp_img, M)
        frame_u8 = np.clip(frame, 0, 255).astype(np.uint8)
        frame_u8 = draw_overlays_rgb(frame_u8, t, cam_t, cards_cache)
        frame_u8 = render_slates(frame_u8, t)
        frame_u8 = render_fact_check_banner(frame_u8, t)
        frame_f = frame_u8.astype(np.float32)
        frame_f = _impact_flash(frame_f, t)
        # vignette + grain
        frame_f = frame_f * vignette + grain_tiles[fi % 6]
        if t < 0.5:
            frame_f *= t / 0.5
        proc.stdin.write(np.clip(frame_f, 0, 255).astype(np.uint8).tobytes())
    proc.stdin.close()
    proc.wait()


# ═══════════════════════════════════════════════════════════════════════════
# ENTRYPOINT
# ═══════════════════════════════════════════════════════════════════════════

def _load_config_file(path: str):
    """Optional: load CONFIG, ASSETS, KEYFRAMES etc. from a JSON config file."""
    global ASSETS, MAP_PLACEMENT, KEYFRAMES, CARDS, TAGS, STRINGS, CIRCLES
    global ROUTE, SLATES, IMPACT_CUES, FACT_CHECK_BANNER
    cfg = json.load(open(path))
    ASSETS = cfg.get("ASSETS", ASSETS)
    MAP_PLACEMENT = cfg.get("MAP_PLACEMENT", MAP_PLACEMENT)
    KEYFRAMES = [tuple(k) for k in cfg.get("KEYFRAMES", [])]
    CARDS = cfg.get("CARDS", [])
    TAGS = [tuple(t) if not isinstance(t, tuple) else t for t in cfg.get("TAGS", [])]
    STRINGS = [tuple(s) for s in cfg.get("STRINGS", [])]
    CIRCLES = [tuple(c) for c in cfg.get("CIRCLES", [])]
    ROUTE = cfg.get("ROUTE", ROUTE)
    SLATES = cfg.get("SLATES", SLATES)
    IMPACT_CUES = cfg.get("IMPACT_CUES", [])
    FACT_CHECK_BANNER = cfg.get("FACT_CHECK_BANNER", FACT_CHECK_BANNER)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: reel_engine.py stills t1,t2,... | full START END out.mp4 | probe",
              file=sys.stderr)
        sys.exit(2)

    # Optional: pass a JSON scene config via env var REEL_SCENE
    scene_file = os.environ.get("REEL_SCENE")
    if scene_file and os.path.exists(scene_file):
        _load_config_file(scene_file)

    mode = sys.argv[1]
    if mode == "stills":
        times = [float(x) for x in sys.argv[2].split(",")]
        frames = [int(t * FPS) for t in times]
        render(frames, "stills.mp4")
    elif mode == "full":
        start = int(sys.argv[2])
        end = int(sys.argv[3])
        out = sys.argv[4]
        render(range(start, end), out)
    elif mode == "probe":
        # dump camera coverage
        print(f"World: {WW}x{WH}, output: {W}x{H}, fps: {FPS}, dur: {CONFIG['duration_s']}s")
        print(f"Keyframes: {len(KEYFRAMES)}")
        for k in KEYFRAMES:
            print(f"  t={k[0]:6.2f}  c=({k[1]:5.0f},{k[2]:5.0f})  zoom={k[3]:.3f}  rot={k[4]:+.1f}")
    else:
        print(f"Unknown mode: {mode}", file=sys.stderr)
        sys.exit(2)
