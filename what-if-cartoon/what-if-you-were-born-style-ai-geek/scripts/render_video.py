import os
import math
import subprocess
from multiprocessing import Pool
import cairo
import cv2
import numpy as np

from palette_and_utils import (
    W, H, FPS, INK, WHITE, CREAM, GOLD, GOLD_LIGHT, BRONZE, CRIMSON,
    STAMP_RED, CHECK_GREEN, SKIN_HERO, TEAL_STYX,
    clamp, lerp, ease_out_cubic, ease_in_out_cubic, spring_pop,
    shake_offset, rounded_rect, fill_stroke, draw_text_outlined,
    draw_callout_label, draw_ink_stamp, draw_cream_card, draw_sparkle,
    draw_impact_burst, draw_location_tag, draw_vignette, surface_to_bgr
)
from characters import draw_adult_character, draw_chibi_baby, _draw_box_hand
from environments import (
    build_greek_cliffs_bg, build_troy_walls_bg, build_nursery_bg,
    build_river_styx_bg, build_greek_camp_bg, build_battlement_bg,
    build_sunrise_shore_bg, draw_sunburst_bg, draw_corkboard_scene,
    draw_chapter_card
)

TOTAL_DUR = 80.10
TOTAL_FRAMES = int(round(TOTAL_DUR * FPS))

OUT_DIR = "/working_dir/c_f3ecc191ec203a6d/artifacts/file_generation/ttl=63d/output"
WORK_DIR = "/working_dir/c_f3ecc191ec203a6d/work/achilles_video"
OUT_MP4 = os.path.join(OUT_DIR, "What_If_You_Were_Born_as_Achilles.mp4")
OUT_SHEET = os.path.join(OUT_DIR, "achilles_character_sheet.png")
CONTACT_PNG = os.path.join(WORK_DIR, "contact_sheet.png")
MIXED_WAV = os.path.join(WORK_DIR, "mixed_audio.wav")

BGS = {}


def init_worker():
    global BGS
    BGS = {
        "cliffs": build_greek_cliffs_bg(),
        "troy": build_troy_walls_bg(),
        "nursery": build_nursery_bg(),
        "styx": build_river_styx_bg(),
        "camp": build_greek_camp_bg(),
        "battlement": build_battlement_bg(),
        "sunrise": build_sunrise_shore_bg(),
    }


def blit_bg(ctx, key, zoom=1.0, pan_x=0.0, pan_y=0.0):
    ctx.save()
    ctx.translate(W / 2 + pan_x, H / 2 + pan_y)
    ctx.scale(zoom, zoom)
    ctx.translate(-W / 2, -H / 2)
    ctx.set_source_surface(BGS[key], 0, 0)
    ctx.paint()
    ctx.restore()


def draw_cradle(ctx, cx, cy, scale=1.0):
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(scale, scale)
    # Rockers
    ctx.set_source_rgb(0.46, 0.28, 0.14)
    ctx.set_line_width(14.0)
    ctx.arc(0, -140, 265, math.pi * 0.26, math.pi * 0.74)
    ctx.stroke()
    # Cradle body
    ctx.move_to(-185, -35)
    ctx.line_to(185, -35)
    ctx.line_to(150, 95)
    ctx.line_to(-150, 95)
    ctx.close_path()
    fill_stroke(ctx, (0.64, 0.42, 0.22), INK, 4.5)
    # Side posts
    for px in (-180, 160):
        rounded_rect(ctx, px, -70, 22, 160, 6)
        fill_stroke(ctx, (0.54, 0.34, 0.16), INK, 4.0)
    ctx.restore()


def draw_flying_arrow(ctx, x, y, angle=0.0, scale=1.0, glow=True):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(angle)
    ctx.scale(scale, scale)
    if glow:
        pat = cairo.RadialGradient(60, 0, 5, 60, 0, 75)
        pat.add_color_stop_rgba(0, 1.0, 0.90, 0.35, 0.75)
        pat.add_color_stop_rgba(1, 1.0, 0.72, 0.12, 0.0)
        ctx.set_source(pat)
        ctx.arc(60, 0, 75, 0, math.pi * 2)
        ctx.fill()
    # Shaft
    ctx.rectangle(-95, -5, 165, 10)
    fill_stroke(ctx, (0.54, 0.36, 0.18), INK, 3.0)
    # Fletching feathers
    for side in (-1, 1):
        ctx.move_to(-92, 0)
        ctx.line_to(-118, side * 18)
        ctx.line_to(-70, side * 16)
        ctx.line_to(-58, 0)
        ctx.close_path()
        fill_stroke(ctx, WHITE, INK, 2.5)
    # Golden arrowhead
    ctx.move_to(108, 0)
    ctx.line_to(64, -18)
    ctx.line_to(72, 0)
    ctx.line_to(64, 18)
    ctx.close_path()
    fill_stroke(ctx, GOLD_LIGHT, INK, 3.2)
    ctx.restore()


def draw_icon_card(ctx, cx, cy, label, icon_type, t_prog=1.0, tilt_deg=-4.0):
    """Zeus 00:16 pop-in cream icon card with red X badge (ARMOR X, SPEAR X)."""
    s = spring_pop(t_prog)
    if s <= 0.01:
        return
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(math.radians(tilt_deg))
    ctx.scale(s, s)
    rounded_rect(ctx, -125 + 8, -145 + 10, 250, 290, 16)
    ctx.set_source_rgba(0, 0, 0, 0.25)
    ctx.fill()
    rounded_rect(ctx, -125, -145, 250, 290, 16)
    fill_stroke(ctx, CREAM, INK, 4.5)
    if icon_type == "armor":
        # Mini bronze breastplate
        ctx.move_to(-48, -68)
        ctx.line_to(48, -68)
        ctx.line_to(38, 28)
        ctx.line_to(-38, 28)
        ctx.close_path()
        fill_stroke(ctx, BRONZE, INK, 3.8)
    elif icon_type == "spear":
        ctx.save()
        ctx.rotate(0.55)
        ctx.rectangle(-5, -62, 10, 130)
        fill_stroke(ctx, (0.50, 0.34, 0.16), INK, 3.0)
        ctx.move_to(0, -96)
        ctx.line_to(16, -58)
        ctx.line_to(-16, -58)
        ctx.close_path()
        fill_stroke(ctx, (0.86, 0.90, 0.95), INK, 3.0)
        ctx.restore()
    draw_text_outlined(ctx, label, 0, 108, size=32, color=INK,
                       outline=None, outline_w=0, family="Inter Display", bold=True)
    # Red X badge top-right
    ctx.arc(106, -124, 34, 0, math.pi * 2)
    fill_stroke(ctx, STAMP_RED, INK, 4.0)
    ctx.set_source_rgb(*WHITE)
    ctx.set_line_width(8.0)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(93, -137)
    ctx.line_to(119, -111)
    ctx.move_to(119, -137)
    ctx.line_to(93, -111)
    ctx.stroke()
    ctx.restore()


def draw_flames_row(ctx, t_sec, y_base=H, count=6):
    for i in range(count):
        fx = 160 + i * (W - 320) / max(1, count - 1)
        fh = 190 + 45 * math.sin(t_sec * 10.0 + i * 1.4)
        sway = math.sin(t_sec * 7.5 + i) * 18
        ctx.move_to(fx - 95, y_base + 10)
        ctx.curve_to(fx - 110, y_base - fh * 0.5, fx - 35, y_base - fh * 0.8, fx + sway, y_base - fh)
        ctx.curve_to(fx + 35, y_base - fh * 0.8, fx + 110, y_base - fh * 0.5, fx + 95, y_base + 10)
        ctx.close_path()
        fill_stroke(ctx, (0.96, 0.48, 0.12), INK, 3.5)
        ctx.move_to(fx - 52, y_base + 10)
        ctx.curve_to(fx - 50, y_base - fh * 0.35, fx - 18, y_base - fh * 0.55, fx + sway * 0.5, y_base - fh * 0.68)
        ctx.curve_to(fx + 18, y_base - fh * 0.55, fx + 50, y_base - fh * 0.35, fx + 52, y_base + 10)
        ctx.close_path()
        fill_stroke(ctx, (1.0, 0.86, 0.34), None, 0)


def render_frame(frame_idx):
    t = frame_idx / float(FPS)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)

    # Apply screen shake on key stamp/impact moments
    sx, sy = 0.0, 0.0
    for trig in (26.60, 28.60, 45.15, 46.90, 53.40, 66.55, 72.85):
        ox, oy = shake_offset(frame_idx, int(trig * FPS), duration=6, amp=13.0)
        sx += ox
        sy += oy
    ctx.save()
    ctx.translate(sx, sy)

    # ============================================================
    # SHOT 1 (0.00 - 3.55s): Untouchable Achilles deflecting blades
    # ============================================================
    if t < 3.55:
        u = t / 3.55
        blit_bg(ctx, "cliffs", zoom=lerp(1.00, 1.07, u))
        draw_adult_character(ctx, "achilles", 960, 740, scale=1.35, facing=1,
                             expr="stoic", t_sec=t, pose="hero_spear",
                             held_l="shield", held_r="spear", glow_aura=0.45)
        # 3 incoming arrows/spears bouncing off with metallic sparks!
        for k, (bt, by) in enumerate([(0.55, 430), (1.40, 530), (2.35, 390)]):
            dt = t - bt
            if -0.35 < dt < 0.7:
                if dt < 0:
                    ax = lerp(180, 790, (dt + 0.35) / 0.35)
                    draw_flying_arrow(ctx, ax, by, 0.06, 0.95, glow=False)
                else:
                    ax = lerp(790, 420, dt / 0.7)
                    ay = by + dt * 360
                    draw_flying_arrow(ctx, ax, ay, -1.2 - dt * 5.0, 0.95, glow=False)
                    if dt < 0.25:
                        draw_sparkle(ctx, 800, by, 38 * (1 - dt / 0.25), GOLD_LIGHT, dt * 8)
        draw_callout_label(ctx, "ACHILLES", "(that's you)", 420, 420,
                           t_prog=clamp((t - 0.25) / 0.45), arrow_to=(780, 500))

    # ============================================================
    # SHOT 2 (3.55 - 5.55s): Crush Troy's greatest champion (Sunburst!)
    # ============================================================
    elif t < 5.55:
        u = (t - 3.55) / 2.00
        draw_sunburst_bg(ctx, t, "orange")
        # Silhouetted clash: Achilles driving spear into Hector's guard
        draw_adult_character(ctx, "achilles", lerp(560, 690, ease_out_cubic(u)), 760,
                             scale=1.45, facing=1, t_sec=t, pose="charge",
                             held_r="spear", silhouette=True)
        draw_adult_character(ctx, "hector", lerp(1360, 1440, ease_out_cubic(u)), 760,
                             scale=1.45, facing=-1, t_sec=t, pose="nervous",
                             silhouette=True)
        if u > 0.18:
            draw_impact_burst(ctx, 1020, 480, lerp(110, 220, clamp((u - 0.18) * 3)),
                              lerp(50, 95, clamp((u - 0.18) * 3)), rot=u * 1.2)
        draw_callout_label(ctx, "TROY'S CHAMPION", "(about to lose)", 960, 175,
                           t_prog=clamp((t - 3.70) / 0.4))

    # ============================================================
    # SHOT 3 (5.55 - 8.40s): Turn a ten-year war alone (Troy walls)
    # ============================================================
    elif t < 8.40:
        u = (t - 5.55) / 2.85
        blit_bg(ctx, "troy", zoom=1.08, pan_x=lerp(45, -45, u))
        # Distant Greek warrior silhouettes behind
        for gx, gs in ((240, 0.55), (390, 0.58), (540, 0.54)):
            draw_adult_character(ctx, "hector", gx, 800, scale=gs, facing=1,
                                 t_sec=t, pose="hero_spear", silhouette=True)
        # Hero Achilles striding ahead
        draw_adult_character(ctx, "achilles", lerp(760, 860, u), 770, scale=1.35,
                             facing=1, expr="angry", t_sec=t, pose="charge",
                             held_l="shield", held_r="spear")
        draw_flames_row(ctx, t, y_base=H + 25, count=5)
        draw_callout_label(ctx, "TEN-YEAR WAR", "(solo carry)", 1420, 210,
                           t_prog=clamp((t - 5.75) / 0.45))

    # ============================================================
    # SHOT 4 (8.40 - 10.45s): Extreme close-up — Cause of death?
    # ============================================================
    elif t < 10.45:
        u = (t - 8.40) / 2.05
        blit_bg(ctx, "troy", zoom=lerp(1.18, 1.28, u))
        # Extreme close-up of Achilles's face
        draw_adult_character(ctx, "achilles", 1040, 1280, scale=2.65, facing=1,
                             expr="stoic", t_sec=t, pose="idle")
        # Dark blurred archer silhouette sliding in on left foreground (Zeus 00:08!)
        draw_adult_character(ctx, "paris", lerp(120, 310, ease_out_cubic(u)), 1120,
                             scale=2.2, facing=1, t_sec=t, pose="bow_aim", silhouette=True)
        draw_callout_label(ctx, "CAUSE OF DEATH:", "", 1430, 860,
                           t_prog=clamp((t - 8.75) / 0.4), tilt_deg=0.0, main_size=46)

    # ============================================================
    # SHOT 5 (10.45 - 12.00s): Rack-focus — One arrow!
    # ============================================================
    elif t < 12.00:
        u = (t - 10.45) / 1.55
        blit_bg(ctx, "battlement", zoom=lerp(1.04, 1.12, u))
        # Background Paris (slightly softer via dark tint)
        draw_adult_character(ctx, "paris", 580, 770, scale=1.45, facing=1,
                             expr="smug", t_sec=t, pose="bow_aim", held_r="bow")
        # Sharp foreground arrow popping up with comic sparkles (Zeus 00:11 fist gag!)
        ay = lerp(920, 520, spring_pop(clamp(u * 2.2)))
        draw_flying_arrow(ctx, 1340, ay, angle=-math.pi / 2, scale=2.55, glow=True)
        draw_sparkle(ctx, 1270, ay - 220, 34, WHITE, t * 4)
        draw_sparkle(ctx, 1410, ay - 190, 28, GOLD_LIGHT, -t * 5)
        draw_callout_label(ctx, "ONE ARROW", "(just one)", 1340, 175,
                           t_prog=clamp((t - 10.60) / 0.35), main_size=56)

    # ============================================================
    # SHOT 6 (12.00 - 14.00s): Fired by a coward (Paris peeking)
    # ============================================================
    elif t < 14.00:
        u = (t - 12.00) / 2.00
        blit_bg(ctx, "battlement", zoom=lerp(1.0, 1.08, u))
        # Paris peeking nervously from behind a stone battlement
        draw_adult_character(ctx, "paris", lerp(740, 820, ease_out_cubic(u)), 790,
                             scale=1.32, facing=1, expr="nervous", t_sec=t,
                             pose="bow_aim", held_r="bow")
        # Limestone wall merlon in foreground left
        ctx.rectangle(0, 440, 680, 640)
        fill_stroke(ctx, (0.78, 0.70, 0.58), INK, 5.0)
        ctx.rectangle(0, 680, W, 400)
        fill_stroke(ctx, (0.74, 0.66, 0.54), INK, 5.0)
        draw_callout_label(ctx, "PARIS", "(hiding behind a wall)", 1360, 340,
                           t_prog=clamp((t - 12.15) / 0.4), arrow_to=(930, 490))

    # ============================================================
    # SHOT 7 (14.00 - 16.50s): Bright nursery — But right now? You're a baby!
    # ============================================================
    elif t < 16.50:
        u = (t - 14.00) / 2.50
        blit_bg(ctx, "nursery", zoom=lerp(1.00, 1.07, u))
        # Hanging nursery mobile
        ctx.move_to(W / 2, 46)
        ctx.line_to(W / 2, 230)
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(4.0)
        ctx.stroke()
        ctx.move_to(W / 2 - 90, 230)
        ctx.line_to(W / 2 + 90, 230)
        ctx.stroke()
        for mx, mc in ((W / 2 - 90, GOLD), (W / 2 + 90, CRIMSON)):
            ctx.arc(mx, 275 + math.sin(t * 4) * 6, 22, 0, math.pi * 2)
            fill_stroke(ctx, mc, INK, 3.0)
        # Chibi baby Achilles in wooden cradle
        draw_chibi_baby(ctx, W / 2, 665, scale=1.28, expr="grumpy")
        draw_cradle(ctx, W / 2, 775, scale=1.22)
        draw_callout_label(ctx, "YOU", "(day one)", 1380, 430,
                           t_prog=clamp((t - 14.25) / 0.45), arrow_to=(1065, 620))

    # ============================================================
    # SHOT 8 (16.50 - 18.45s): No armor, no spear (Icon cards pop in!)
    # ============================================================
    elif t < 18.45:
        u = (t - 16.50) / 1.95
        blit_bg(ctx, "nursery", zoom=lerp(1.16, 1.24, u))
        draw_chibi_baby(ctx, W / 2, 610, scale=1.82,
                        expr="sad" if u > 0.45 else "grumpy")
        draw_cradle(ctx, W / 2, 810, scale=1.65)
        draw_icon_card(ctx, 430, 380, "ARMOR", "armor",
                       t_prog=clamp((t - 16.55) / 0.35), tilt_deg=-4.5)
        if t > 17.35:
            draw_icon_card(ctx, 1490, 380, "SPEAR", "spear",
                           t_prog=clamp((t - 17.35) / 0.35), tilt_deg=4.5)

    # ============================================================
    # SHOT 9 (18.45 - 20.50s): Just one dry heel!
    # ============================================================
    elif t < 20.50:
        u = (t - 18.45) / 2.05
        blit_bg(ctx, "nursery", zoom=lerp(1.22, 1.32, u))
        draw_chibi_baby(ctx, 840, 520, scale=2.15, expr="grumpy", show_foot=True)
        # Pulsing golden highlight ring around the bare foot
        pulse = 1.0 + 0.10 * math.sin(t * 10.0)
        ctx.arc(955, 765, 86 * pulse, 0, math.pi * 2)
        ctx.set_source_rgba(0.95, 0.20, 0.16, 0.85)
        ctx.set_line_width(7.0)
        ctx.stroke()
        draw_callout_label(ctx, "THE HEEL", "(unprotected)", 1420, 510,
                           t_prog=clamp((t - 18.65) / 0.4), arrow_to=(1040, 745))

    # ============================================================
    # SHOT 10 (20.50 - 24.05s): Thetis dips baby into River Styx
    # ============================================================
    elif t < 24.05:
        u = (t - 20.50) / 3.55
        blit_bg(ctx, "styx", zoom=lerp(1.00, 1.07, u))
        # Thetis standing on bank with arm extended holding baby Achilles by the ankle!
        dip_y = lerp(635, 765, ease_in_out_cubic(clamp(u * 1.4)))
        draw_chibi_baby(ctx, 1015, dip_y, scale=1.05, expr="shocked",
                        upside_down=True, golden_glow=clamp((u - 0.4) * 1.6))
        draw_adult_character(ctx, "thetis", 740, 690 + (dip_y - 635) * 0.45, scale=1.32, facing=1,
                             expr="stoic", t_sec=t, pose="dip_baby", glow_aura=0.35)
        # Glowing water ripple rings at river surface
        for r in (95, 160, 225):
            ctx.save()
            ctx.translate(1080, 770)
            ctx.scale(1.0, 0.25)
            ctx.arc(0, 0, r + (t * 60) % 60, 0, math.pi * 2)
            ctx.set_source_rgba(0.75, 0.99, 0.99, 0.65)
            ctx.set_line_width(5.0)
            ctx.stroke()
            ctx.restore()
        draw_callout_label(ctx, "THETIS", "(your mom)", 350, 280,
                           t_prog=clamp((t - 20.70) / 0.4), arrow_to=(620, 410))
        draw_callout_label(ctx, "RIVER STYX", "(magic water)", 1520, 620,
                           t_prog=clamp((t - 21.80) / 0.4), arrow_to=(1260, 760))

    # ============================================================
    # SHOT 11 (24.05 - 26.30s): Every inch turns invincible!
    # ============================================================
    elif t < 26.30:
        u = (t - 24.05) / 2.25
        blit_bg(ctx, "styx", zoom=lerp(1.12, 1.22, u))
        draw_chibi_baby(ctx, W / 2, 560, scale=1.95, expr="grumpy",
                        golden_glow=ease_out_cubic(u))
        # Rising golden sparkles
        for i in range(8):
            ang = i * math.pi / 4 + t * 1.5
            draw_sparkle(ctx, W / 2 + math.cos(ang) * 260, 560 + math.sin(ang) * 210,
                         26, GOLD_LIGHT, t * 3)
        draw_callout_label(ctx, "INVINCIBLE", "(almost everywhere)", W / 2, 165,
                           t_prog=clamp((t - 24.20) / 0.4), main_size=58)

    # ============================================================
    # SHOT 12 (26.30 - 28.55s): Except the heel she holds you by (Stamp!)
    # ============================================================
    elif t < 28.55:
        u = (t - 26.30) / 2.25
        blit_bg(ctx, "styx", zoom=lerp(1.22, 1.30, u))
        # Tight close-up on baby leg + Thetis's gripping hand + glowing vs dry skin
        ctx.save()
        ctx.translate(W / 2, 560)
        # Golden invincible leg above
        rounded_rect(ctx, -56, -280, 112, 260, 44)
        fill_stroke(ctx, GOLD_LIGHT, INK, 5.5)
        # Plain mortal heel below
        rounded_rect(ctx, -64, -30, 195, 112, 46)
        fill_stroke(ctx, SKIN_HERO, INK, 5.5)
        # Thetis gripping hand right across ankle!
        _draw_box_hand(ctx, -8, -42, rot=math.pi / 2, skin=(0.95, 0.81, 0.68), scale=2.2)
        ctx.restore()
        draw_ink_stamp(ctx, "99% INVINCIBLE", W / 2, 840,
                       t_prog=clamp((t - 26.55) / 0.22), angle_deg=-7.0, size=62)

    # ============================================================
    # SHOT 13 (28.55 - 30.30s): THINGS TO REMEMBER corkboard!
    # ============================================================
    elif t < 30.30:
        draw_corkboard_scene(ctx, t, checked=False,
                             pin_prog=clamp((t - 28.60) / 0.35))

    # ============================================================
    # SHOT 14 (30.30 - 33.75s): Years pass. And the cute baby? Gone.
    # ============================================================
    elif t < 33.75:
        u = (t - 30.30) / 3.45
        if u < 0.62:
            # Flipping hourglass + growing kid
            blit_bg(ctx, "nursery", zoom=lerp(1.02, 1.12, u))
            draw_chibi_baby(ctx, 560, 720, scale=lerp(1.25, 1.50, u), expr="grumpy")
            # Golden hourglass
            ctx.save()
            ctx.translate(1060, 480)
            ctx.rotate(ease_in_out_cubic(clamp((u - 0.15) * 2.5)) * math.pi)
            ctx.move_to(-80, -110); ctx.line_to(80, -110); ctx.line_to(0, 0); ctx.close_path()
            fill_stroke(ctx, GOLD_LIGHT, INK, 4.5)
            ctx.move_to(-80, 110); ctx.line_to(80, 110); ctx.line_to(0, 0); ctx.close_path()
            fill_stroke(ctx, CREAM, INK, 4.5)
            ctx.restore()
            draw_callout_label(ctx, "YEARS PASS", "", 1060, 210,
                               t_prog=clamp(u * 3.0), tilt_deg=0.0, main_size=56)
        else:
            # Towering glowing-eyed warrior silhouette reveal (Zeus 01:25!)
            u2 = (u - 0.62) / 0.38
            blit_bg(ctx, "troy", zoom=lerp(1.05, 1.16, u2))
            draw_adult_character(ctx, "achilles", W / 2, 820, scale=1.65, facing=1,
                                 expr="rage", t_sec=t, pose="hero_spear",
                                 held_r="spear", silhouette=True)
            # Glowing eyes on silhouette!
            for ex in (W / 2 - 36, W / 2 + 36):
                ctx.arc(ex, 418, 13, 0, math.pi * 2)
                fill_stroke(ctx, WHITE, None, 0)
            draw_callout_label(ctx, "GONE", "", 420, 340,
                               t_prog=clamp(u2 * 3.5), main_size=74)

    # ============================================================
    # SHOT 15 (33.75 - 37.15s): Chapter I + Greece's deadliest warrior
    # ============================================================
    elif t < 37.15:
        u = (t - 33.75) / 3.40
        if u < 0.42:
            draw_chapter_card(ctx, "I", "The Rage", t)
        else:
            u2 = (u - 0.42) / 0.58
            blit_bg(ctx, "troy", zoom=lerp(1.00, 1.08, u2))
            draw_adult_character(ctx, "achilles", W / 2, 760, scale=1.42, facing=1,
                                 expr="stoic", t_sec=t, pose="hero_spear",
                                 held_l="shield", held_r="spear")
            draw_location_tag(ctx, "TROY · YEAR 10")
            draw_callout_label(ctx, "GREECE'S BEST", "(by far)", 430, 350,
                               t_prog=clamp(u2 * 2.5), arrow_to=(810, 490))

    # ============================================================
    # SHOT 16 (37.15 - 40.80s): King Agamemnon insults you -> ON STRIKE
    # ============================================================
    elif t < 40.80:
        u = (t - 37.15) / 3.65
        blit_bg(ctx, "camp", zoom=lerp(1.00, 1.07, u))
        draw_location_tag(ctx, "GREEK CAMP")
        # Agamemnon yelling & pointing from left; Achilles turns away arms crossed on right!
        draw_adult_character(ctx, "agamemnon", 540, 760, scale=1.32, facing=1,
                             expr="angry", t_sec=t, pose="point")
        draw_adult_character(ctx, "achilles", 1340, 760, scale=1.32, facing=1,
                             expr="stoic", t_sec=t, pose="crossed")
        draw_callout_label(ctx, "AGAMEMNON", "(your boss)", 440, 225,
                           t_prog=clamp((t - 37.35) / 0.4), arrow_to=(540, 350))
        if t > 39.10:
            draw_cream_card(ctx, 1610, 310, 410, 195, "ACHILLES STATUS",
                            ["ON STRIKE"], tilt_deg=2.5,
                            t_prog=clamp((t - 39.10) / 0.35))

    # ============================================================
    # SHOT 17 (40.80 - 45.10s): Patroclus wears your armor instead
    # ============================================================
    elif t < 45.10:
        u = (t - 40.80) / 4.30
        blit_bg(ctx, "troy", zoom=lerp(1.02, 1.10, u))
        draw_location_tag(ctx, "TROY · BATTLEFIELD")
        draw_adult_character(ctx, "patroclus", W / 2, 770, scale=1.38, facing=1,
                             expr="nervous", t_sec=t, pose="hero_spear",
                             held_l="shield", held_r="spear")
        draw_callout_label(ctx, "PATROCLUS", "(best friend · wrong size helmet)",
                           460, 290, t_prog=clamp((t - 41.10) / 0.45),
                           arrow_to=(860, 380), main_size=48, sub_size=24)

    # ============================================================
    # SHOT 18 (45.10 - 46.85s): Quick punch-in — BAD IDEA!
    # ============================================================
    elif t < 46.85:
        u = (t - 45.10) / 1.75
        blit_bg(ctx, "troy", zoom=lerp(1.18, 1.28, u))
        draw_adult_character(ctx, "patroclus", W / 2, 1140, scale=2.25, facing=1,
                             expr="shocked", t_sec=t, pose="nervous")
        draw_ink_stamp(ctx, "BAD IDEA", W / 2, 620,
                       t_prog=clamp((t - 45.15) / 0.22), angle_deg=-8.5, size=82)

    # ============================================================
    # SHOT 19 (46.85 - 48.50s): Prince Hector kills him (Crimson sunburst)
    # ============================================================
    elif t < 48.50:
        u = (t - 46.85) / 1.65
        draw_sunburst_bg(ctx, t, "crimson")
        draw_adult_character(ctx, "hector", 680, 770, scale=1.45, facing=1,
                             t_sec=t, pose="charge", held_r="spear", silhouette=True)
        draw_adult_character(ctx, "patroclus", 1280, 810, scale=1.35, facing=-1,
                             t_sec=t, pose="nervous", silhouette=True)
        draw_impact_burst(ctx, 1060, 520, 195, 85, color=(1.0, 0.85, 0.72), rot=u * 2.0)
        draw_callout_label(ctx, "PRINCE HECTOR", "(Troy's champion)", 960, 170,
                           t_prog=clamp(u * 3.0))

    # ============================================================
    # SHOT 20 (48.50 - 49.70s): YOU SNAP! (Rage meter fills!)
    # ============================================================
    elif t < 49.70:
        u = (t - 48.50) / 1.20
        blit_bg(ctx, "troy", zoom=lerp(1.20, 1.34, u))
        draw_flames_row(ctx, t, y_base=H + 20, count=7)
        draw_adult_character(ctx, "achilles", W / 2, 1260, scale=2.55, facing=1,
                             expr="rage", t_sec=t, pose="idle", glow_aura=0.85)
        # Live RAGE meter (exact Zeus 04:50 Kratos anger bar!)
        rounded_rect(ctx, 110, 860, 560, 62, 12)
        fill_stroke(ctx, (0.14, 0.12, 0.12), INK, 4.5)
        fill_w = lerp(60, 544, ease_out_cubic(u))
        rounded_rect(ctx, 118, 868, fill_w, 46, 8)
        fill_stroke(ctx, CRIMSON, None, 0)
        draw_text_outlined(ctx, "RAGE: MAX", 118, 836, size=36, color=WHITE,
                           outline=INK, outline_w=7.0, align="left")

    # ============================================================
    # SHOT 21 (49.70 - 54.85s): Storm gates -> Duel Hector -> DEFEATED
    # ============================================================
    elif t < 54.85:
        u = (t - 49.70) / 5.15
        if u < 0.48:
            u1 = u / 0.48
            blit_bg(ctx, "troy", zoom=lerp(1.00, 1.12, u1), pan_x=lerp(40, -50, u1))
            draw_adult_character(ctx, "achilles", lerp(380, 960, ease_out_cubic(u1)),
                                 770, scale=1.35, facing=1, expr="rage", t_sec=t,
                                 pose="charge", held_l="shield", held_r="spear",
                                 glow_aura=0.55)
            draw_location_tag(ctx, "GATES OF TROY")
        else:
            u2 = (u - 0.48) / 0.52
            draw_sunburst_bg(ctx, t, "orange")
            draw_adult_character(ctx, "achilles", 640, 770, scale=1.45, facing=1,
                                 t_sec=t, pose="charge", held_r="spear", silhouette=True)
            draw_adult_character(ctx, "hector", lerp(1280, 1420, ease_out_cubic(u2)),
                                 790, scale=1.45, facing=-1, t_sec=t, pose="nervous",
                                 silhouette=True)
            draw_impact_burst(ctx, 1020, 490, 210, 90, rot=u2 * 1.5)
            if t > 53.35:
                draw_ink_stamp(ctx, "HECTOR: DEFEATED", W / 2, 165,
                               t_prog=clamp((t - 53.35) / 0.22), angle_deg=-6.0, size=62)

    # ============================================================
    # SHOT 22 (54.85 - 58.05s): You look unstoppable... Almost.
    # ============================================================
    elif t < 58.05:
        u = (t - 54.85) / 3.20
        blit_bg(ctx, "troy", zoom=lerp(1.02, 1.09, u))
        almost = t > 57.15
        draw_adult_character(ctx, "achilles", W / 2, 760, scale=1.42, facing=1,
                             expr="stoic" if not almost else "shocked", t_sec=t,
                             pose="victory", held_l="shield", held_r="spear",
                             glow_aura=0.0 if almost else 0.75)
        draw_callout_label(ctx, "UNSTOPPABLE", "(almost)" if almost else "(for now)",
                           430, 310, t_prog=clamp((t - 55.00) / 0.4), arrow_to=(820, 460))

    # ============================================================
    # SHOT 23 (58.05 - 59.80s): Remember that dry heel? (Corkboard CHECK!)
    # ============================================================
    elif t < 59.80:
        draw_corkboard_scene(ctx, t, checked=True, pin_prog=1.0,
                             check_prog=clamp((t - 58.15) / 0.35))

    # ============================================================
    # SHOT 24 (59.80 - 63.05s): Paris hides behind the wall
    # ============================================================
    elif t < 63.05:
        u = (t - 59.80) / 3.25
        blit_bg(ctx, "battlement", zoom=lerp(1.00, 1.08, u))
        draw_location_tag(ctx, "TROY · WALL TOP")
        draw_adult_character(ctx, "paris", 860, 770, scale=1.35, facing=1,
                             expr="nervous", t_sec=t, pose="bow_aim", held_r="bow")
        # Stone battlement wall foreground
        ctx.rectangle(0, 480, 690, 600)
        fill_stroke(ctx, (0.78, 0.70, 0.58), INK, 5.0)
        ctx.rectangle(0, 720, W, 360)
        fill_stroke(ctx, (0.74, 0.66, 0.54), INK, 5.0)
        draw_callout_label(ctx, "PARIS", "(not a fighter)", 1380, 300,
                           t_prog=clamp((t - 60.15) / 0.4), arrow_to=(980, 470))

    # ============================================================
    # SHOT 25 (63.05 - 67.95s): Apollo guides arrow -> Strikes the heel!
    # ============================================================
    elif t < 67.95:
        u = (t - 63.05) / 4.90
        if u < 0.54:
            u1 = u / 0.54
            blit_bg(ctx, "battlement", zoom=lerp(1.02, 1.12, u1))
            # Sun god Apollo hovering in golden light nudging the arrow!
            draw_adult_character(ctx, "apollo", 640, 640, scale=1.32, facing=1,
                                 expr="stoic", t_sec=t, pose="guide_arrow", glow_aura=0.90)
            ax = lerp(920, 1720, ease_in_out_cubic(u1))
            ay = lerp(470, 560, u1)
            # Golden guidance beam from Apollo's hand to arrow
            ctx.move_to(820, 500)
            ctx.line_to(ax, ay)
            ctx.set_source_rgba(1.0, 0.90, 0.36, 0.72)
            ctx.set_line_width(14.0)
            ctx.stroke()
            draw_flying_arrow(ctx, ax, ay, angle=0.14, scale=1.35, glow=True)
            draw_callout_label(ctx, "APOLLO", "(helping)", 340, 260,
                               t_prog=clamp(u1 * 2.5), arrow_to=(540, 380))
        else:
            u2 = (u - 0.54) / 0.46
            blit_bg(ctx, "troy", zoom=lerp(1.16, 1.26, u2))
            # Tight insert on Achilles's bronze-armored shin & bare heel!
            ctx.save()
            ctx.translate(1040, 620)
            # Bronze greave (shin guard)
            rounded_rect(ctx, -65, -360, 130, 290, 22)
            fill_stroke(ctx, GOLD, INK, 5.5)
            # Bare exposed heel & sandal foot
            rounded_rect(ctx, -72, -78, 220, 128, 48)
            fill_stroke(ctx, SKIN_HERO, INK, 5.5)
            ctx.restore()
            # Glowing arrow slamming right into the exposed heel!
            hit_p = clamp(u2 / 0.35)
            ax = lerp(380, 910, ease_out_cubic(hit_p))
            draw_flying_arrow(ctx, ax, 608, angle=0.04, scale=1.65, glow=True)
            if u2 >= 0.32:
                draw_impact_burst(ctx, 975, 608, 135, 58, color=GOLD_LIGHT, rot=u2 * 4)
                draw_callout_label(ctx, "DIRECT HIT", "(the one spot)", 1420, 340,
                                   t_prog=clamp((u2 - 0.32) * 3.5), arrow_to=(1040, 560))

    # ============================================================
    # SHOT 26 (67.95 - 75.60s): ACHILLES: A SUMMARY + Red Stamp Slam!
    # ============================================================
    elif t < 75.60:
        u = (t - 67.95) / 7.65
        blit_bg(ctx, "sunrise", zoom=lerp(1.04, 1.12, u))
        checks = [
            clamp((t - 68.15) / 0.30),
            clamp((t - 69.45) / 0.30),
            clamp((t - 71.05) / 0.30),
        ]
        draw_cream_card(
            ctx, W / 2, H / 2, 1020, 540,
            "ACHILLES: A SUMMARY",
            lines=["BROKE ARMIES", "DEFEATED TROY'S CHAMPION", "BECAME A LEGEND"],
            checks=checks, tilt_deg=-1.2,
            t_prog=clamp((t - 67.95) / 0.35)
        )
        if t > 72.80:
            draw_ink_stamp(ctx, "ONE INCH OF SKIN", W / 2, H / 2 + 45,
                           t_prog=clamp((t - 72.80) / 0.22), angle_deg=-7.5, size=74)

    # ============================================================
    # SHOT 27 (75.60 - 80.10s): Quiet sunrise — Would you have stayed home?
    # ============================================================
    else:
        u = (t - 75.60) / 4.50
        blit_bg(ctx, "sunrise", zoom=lerp(1.08, 1.00, u))
        # Achilles's bronze helmet resting on the sand beside a single arrow
        ctx.save()
        ctx.translate(960, 835)
        ctx.rotate(-0.14)
        # Plume
        ctx.move_to(-18, -56)
        ctx.curve_to(-55, -155, 55, -165, 86, -65)
        ctx.close_path()
        fill_stroke(ctx, CRIMSON, INK, 4.5)
        # Helmet dome
        ctx.move_to(-85, 25)
        ctx.curve_to(-85, -88, 85, -88, 85, 25)
        ctx.close_path()
        fill_stroke(ctx, GOLD, INK, 5.0)
        ctx.restore()
        draw_flying_arrow(ctx, 1140, 875, angle=0.22, scale=1.1, glow=False)
        # Final question fades cleanly in center-top
        alpha_q = clamp((t - 76.20) / 0.65)
        draw_text_outlined(ctx, "SO, TELL ME.", W / 2, 260, size=44,
                           color=GOLD_LIGHT, outline=INK, outline_w=8.0,
                           family="DejaVu Serif", bold=True, alpha=alpha_q)
        draw_text_outlined(ctx, "WOULD YOU HAVE STAYED HOME?", W / 2, 355, size=74,
                           color=WHITE, outline=INK, outline_w=11.0,
                           family="Inter Display", bold=True,
                           alpha=clamp((t - 76.85) / 0.65))

    ctx.restore()  # end shake transform
    draw_vignette(ctx, strength=0.16)
    return surface_to_bgr(surf)


def render_character_sheet():
    """Stage 4 deliverable: 1920x1080 character sheet showing all rigs in Zeus reference style."""
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(0.92, 0.90, 0.86)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()
    draw_text_outlined(ctx, "ACHILLES — CHARACTER & STYLE SHEET", W / 2, 74,
                       size=48, color=INK, outline=None, outline_w=0,
                       family="Inter Display", bold=True)
    # Row 1: 4 characters
    row1 = [
        ("achilles", "ACHILLES", "hero_spear", "shield", "spear"),
        ("thetis", "THETIS", "idle", None, None),
        ("agamemnon", "AGAMEMNON", "point", None, None),
        ("patroclus", "PATROCLUS", "nervous", "shield", "spear"),
    ]
    for i, (cid, lbl, pose, hl, hr) in enumerate(row1):
        cx = 260 + i * 465
        draw_adult_character(ctx, cid, cx, 430, scale=0.72, facing=1,
                             t_sec=0.0, pose=pose, held_l=hl, held_r=hr)
        draw_text_outlined(ctx, lbl, cx, 558, size=26, color=INK,
                           outline=None, outline_w=0, family="Inter Display", bold=True)
    # Row 2: Baby Achilles + Hector + Paris + Apollo
    draw_chibi_baby(ctx, 260, 825, scale=1.05, expr="grumpy", show_foot=True)
    draw_text_outlined(ctx, "BABY ACHILLES", 260, 1005, size=26, color=INK,
                       outline=None, outline_w=0, family="Inter Display", bold=True)
    row2 = [
        ("hector", "PRINCE HECTOR", "hero_spear", None, "spear"),
        ("paris", "PARIS", "bow_aim", None, "bow"),
        ("apollo", "APOLLO", "guide_arrow", None, None),
    ]
    for i, (cid, lbl, pose, hl, hr) in enumerate(row2):
        cx = 725 + i * 465
        draw_adult_character(ctx, cid, cx, 880, scale=0.72, facing=1,
                             t_sec=0.0, pose=pose, held_l=hl, held_r=hr)
        draw_text_outlined(ctx, lbl, cx, 1005, size=26, color=INK,
                           outline=None, outline_w=0, family="Inter Display", bold=True)
    surf.write_to_png(OUT_SHEET)
    print(f"Character sheet saved to {OUT_SHEET}")


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    render_character_sheet()

    # Pipe rendered BGR frames directly into ffmpeg + mixed audio!
    ffmpeg_cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{W}x{H}", "-pix_fmt", "bgr24", "-r", str(FPS),
        "-i", "-",
        "-i", MIXED_WAV,
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart",
        "-shortest",
        OUT_MP4
    ]
    proc = subprocess.Popen(ffmpeg_cmd, stdin=subprocess.PIPE)

    # Save 16 evenly-spaced key frames for visual QA contact sheet
    sample_indices = set(int(round(s * FPS)) for s in [
        1.2, 4.4, 6.8, 9.4, 11.2, 13.0, 15.2, 17.8,
        19.5, 22.5, 27.4, 29.4, 34.4, 39.6, 45.8, 49.2,
        53.8, 59.0, 61.5, 64.5, 67.0, 73.6, 78.5
    ])
    samples = []

    with Pool(processes=2, initializer=init_worker) as pool:
        for idx, bgr in enumerate(pool.imap(render_frame, range(TOTAL_FRAMES), chunksize=12)):
            proc.stdin.write(bgr.tobytes())
            if idx in sample_indices:
                samples.append((idx / float(FPS), cv2.resize(bgr, (480, 270))))

    proc.stdin.close()
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"ffmpeg exited with code {ret}")
    print(f"Rendered {TOTAL_FRAMES} frames -> {OUT_MP4}")

    # Build 4x6 contact sheet for QA inspection
    cols, rows = 4, 6
    grid = np.zeros((rows * 270, cols * 480, 3), dtype=np.uint8)
    for k, (sec, thumb) in enumerate(samples[: cols * rows]):
        r, c = divmod(k, cols)
        cv2.putText(thumb, f"{sec:.1f}s", (12, 30), cv2.FONT_HERSHEY_SIMPLEX,
                    0.85, (0, 0, 0), 4, cv2.LINE_AA)
        cv2.putText(thumb, f"{sec:.1f}s", (12, 30), cv2.FONT_HERSHEY_SIMPLEX,
                    0.85, (255, 255, 255), 2, cv2.LINE_AA)
        grid[r * 270 : (r + 1) * 270, c * 480 : (c + 1) * 480] = thumb
    cv2.imwrite(CONTACT_PNG, grid)
    print(f"QA contact sheet saved to {CONTACT_PNG}")


if __name__ == "__main__":
    main()
