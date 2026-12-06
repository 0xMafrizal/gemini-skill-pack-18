import math
import cairo
from palette_and_utils import (
    INK, WHITE, GOLD, GOLD_LIGHT, GOLD_DARK, BRONZE, BRONZE_DARK,
    CRIMSON, CRIMSON_DARK, SKIN_HERO, SKIN_HERO_SHADE, SKIN_LIGHT,
    SKIN_LIGHT_SHADE, SKIN_TAN, SKIN_TAN_SHADE, BLUE_ROYAL, BLUE_ROYAL_DARK,
    rounded_rect, fill_stroke
)


def _draw_box_hand(ctx, x, y, rot=0.0, skin=SKIN_HERO, mode="fist", scale=1.0):
    """Chunky Zeus-reference rounded-box fist or open gripping hand (always visible!)."""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)
    ctx.scale(scale, scale)
    if mode == "fist":
        rounded_rect(ctx, -20, -22, 40, 44, 12)
        fill_stroke(ctx, skin, INK, 3.8)
        # Finger divider lines
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(2.5)
        for fx in (-7, 5):
            ctx.move_to(fx, -20)
            ctx.line_to(fx, 4)
            ctx.stroke()
        # Horizontal thumb wrap bar (exact Zeus/Kratos fist detail!)
        rounded_rect(ctx, -18, 2, 34, 14, 6)
        fill_stroke(ctx, skin, INK, 3.2)
    else:
        rounded_rect(ctx, -18, -24, 36, 44, 12)
        fill_stroke(ctx, skin, INK, 3.8)
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(2.3)
        for fx in (-6, 6):
            ctx.move_to(fx, -22)
            ctx.line_to(fx, -2)
            ctx.stroke()
    ctx.restore()


def _draw_spear(ctx, length=380, shaft_color=(0.48, 0.32, 0.16)):
    """Greek bronze-tipped spear gripped directly in the hand at origin."""
    ctx.save()
    # Shaft
    ctx.rectangle(-6, -length * 0.65, 12, length)
    fill_stroke(ctx, shaft_color, INK, 3.2)
    # Bronze collar
    ctx.rectangle(-9, -length * 0.65 - 12, 18, 16)
    fill_stroke(ctx, GOLD, INK, 2.8)
    # Spearhead
    ctx.move_to(0, -length * 0.65 - 78)
    ctx.line_to(18, -length * 0.65 - 10)
    ctx.line_to(-18, -length * 0.65 - 10)
    ctx.close_path()
    fill_stroke(ctx, (0.86, 0.90, 0.94), INK, 3.5)
    # Center ridge
    ctx.move_to(0, -length * 0.65 - 72)
    ctx.line_to(0, -length * 0.65 - 12)
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(2.0)
    ctx.stroke()
    ctx.restore()


def _draw_shield(ctx, radius=82, rim_color=GOLD, face_color=BRONZE):
    """Round hoplite bronze shield with Greek chevron."""
    ctx.save()
    ctx.arc(0, 0, radius, 0, math.pi * 2)
    fill_stroke(ctx, rim_color, INK, 4.2)
    ctx.arc(0, 0, radius * 0.80, 0, math.pi * 2)
    fill_stroke(ctx, face_color, INK, 3.0)
    # Greek lambda / chevron emblem
    ctx.move_to(-26, 28)
    ctx.line_to(0, -32)
    ctx.line_to(26, 28)
    ctx.set_source_rgb(*CRIMSON)
    ctx.set_line_width(11.0)
    ctx.set_line_join(cairo.LINE_JOIN_MITER)
    ctx.stroke_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(3.0)
    ctx.stroke()
    ctx.restore()


def _draw_bow(ctx, drawn=True):
    """Curved Trojan bow held in hand."""
    ctx.save()
    ctx.set_source_rgb(0.46, 0.28, 0.14)
    ctx.set_line_width(11.0)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(0, -105)
    ctx.curve_to(52, -55, 52, 55, 0, 105)
    ctx.stroke_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(3.5)
    ctx.stroke()
    # String
    pull = -42 if drawn else 0
    ctx.move_to(0, -102)
    ctx.line_to(pull, 0)
    ctx.line_to(0, 102)
    ctx.set_source_rgb(0.92, 0.90, 0.84)
    ctx.set_line_width(2.8)
    ctx.stroke()
    if drawn:
        # Arrow nocked
        ctx.move_to(pull, 0)
        ctx.line_to(95, 0)
        ctx.set_source_rgb(0.55, 0.38, 0.20)
        ctx.set_line_width(5.0)
        ctx.stroke()
        ctx.move_to(116, 0)
        ctx.line_to(90, -10)
        ctx.line_to(90, 10)
        ctx.close_path()
        fill_stroke(ctx, GOLD_LIGHT, INK, 2.5)
    ctx.restore()


def _draw_arm(ctx, sx, sy, upper_ang, fore_ang, skin, bracer_color=GOLD,
              held_item=None, hand_mode="fist", arm_len=74):
    """Zeus-reference ball-jointed shoulder + tapered upper/forearm + chunky box hand."""
    ctx.save()
    ctx.translate(sx, sy)
    # Upper arm
    ctx.save()
    ctx.rotate(upper_ang)
    rounded_rect(ctx, -18, 0, 36, arm_len, 14)
    fill_stroke(ctx, skin, INK, 4.0)
    # Forearm at elbow
    ctx.translate(0, arm_len - 6)
    ctx.rotate(fore_ang)
    rounded_rect(ctx, -16, 0, 32, arm_len * 0.92, 12)
    fill_stroke(ctx, skin, INK, 4.0)
    # Bracer / cuff
    if bracer_color is not None:
        rounded_rect(ctx, -18, arm_len * 0.42, 36, arm_len * 0.44, 6)
        fill_stroke(ctx, bracer_color, INK, 3.2)
    # Held item BEHIND/IN hand
    hx, hy = 0, arm_len * 0.92
    if held_item == "spear":
        ctx.save()
        ctx.translate(hx, hy)
        ctx.rotate(-upper_ang - fore_ang)
        _draw_spear(ctx)
        ctx.restore()
    elif held_item == "shield":
        ctx.save()
        ctx.translate(hx, hy)
        _draw_shield(ctx)
        ctx.restore()
    elif held_item == "bow":
        ctx.save()
        ctx.translate(hx, hy)
        ctx.rotate(-upper_ang - fore_ang)
        _draw_bow(ctx, drawn=True)
        ctx.restore()
    # Chunky box hand on top so grip is unmistakable
    _draw_box_hand(ctx, hx, hy, rot=0.0, skin=skin, mode=hand_mode)
    ctx.restore()

    # Signature Zeus circular ball-joint shoulder sphere!
    ctx.arc(0, 0, 32, 0, math.pi * 2)
    fill_stroke(ctx, skin, INK, 4.2)
    # Subtle crescent shadow on shoulder ball
    ctx.save()
    ctx.arc(0, 0, 29, 0, math.pi * 2)
    ctx.clip()
    ctx.arc(10, 8, 28, 0, math.pi * 2)
    ctx.set_source_rgba(0.15, 0.08, 0.04, 0.14)
    ctx.fill()
    ctx.restore()
    ctx.restore()


def draw_adult_character(ctx, char_id, cx, cy, scale=1.0, facing=1,
                         expr="stoic", t_sec=0.0, pose="idle",
                         held_l=None, held_r=None, silhouette=False,
                         glow_aura=0.0):
    """
    Draws an adult character in the EXACT Zeus reference ball-jointed puppet style.
    char_id: 'achilles', 'thetis', 'agamemnon', 'patroclus', 'hector', 'paris', 'apollo'
    """
    # Breathing & blink
    breath = 1.0 + 0.012 * math.sin(t_sec * 3.1)
    blink_cycle = (t_sec * 1.0 + (hash(char_id) % 7) * 0.4) % 3.4
    is_blink = 3.25 < blink_cycle < 3.38 and expr not in ("shocked", "rage")

    # Character styling presets
    cfg = {
        "achilles": dict(
            skin=SKIN_HERO, shade=SKIN_HERO_SHADE,
            tunic=BRONZE, tunic_dark=BRONZE_DARK, cape=CRIMSON,
            bracer=GOLD, belt=GOLD, hair=(0.88, 0.72, 0.30),
            helmet="achilles", beard=None, glow_eyes=(expr == "rage"),
            shoulder_w=82, waist_w=60
        ),
        "thetis": dict(
            skin=SKIN_LIGHT, shade=SKIN_LIGHT_SHADE,
            tunic=(0.24, 0.62, 0.72), tunic_dark=(0.16, 0.45, 0.55), cape=(0.16, 0.48, 0.60),
            bracer=GOLD_LIGHT, belt=GOLD_LIGHT, hair=(0.42, 0.24, 0.16),
            helmet="diadem", beard=None, glow_eyes=True,
            shoulder_w=66, waist_w=46
        ),
        "agamemnon": dict(
            skin=SKIN_TAN, shade=SKIN_TAN_SHADE,
            tunic=(0.56, 0.14, 0.16), tunic_dark=(0.38, 0.08, 0.10), cape=CRIMSON_DARK,
            bracer=GOLD, belt=GOLD, hair=(0.28, 0.20, 0.16),
            helmet="crown", beard=(0.28, 0.20, 0.16), glow_eyes=False,
            shoulder_w=86, waist_w=66
        ),
        "patroclus": dict(
            skin=SKIN_LIGHT, shade=SKIN_LIGHT_SHADE,
            tunic=BRONZE, tunic_dark=BRONZE_DARK, cape=(0.70, 0.24, 0.20),
            bracer=GOLD, belt=GOLD, hair=(0.40, 0.26, 0.16),
            helmet="achilles_big", beard=None, glow_eyes=False,
            shoulder_w=72, waist_w=54
        ),
        "hector": dict(
            skin=SKIN_TAN, shade=SKIN_TAN_SHADE,
            tunic=(0.26, 0.36, 0.54), tunic_dark=(0.16, 0.24, 0.38), cape=(0.18, 0.26, 0.42),
            bracer=BRONZE, belt=GOLD, hair=(0.20, 0.16, 0.14),
            helmet="trojan", beard=(0.20, 0.16, 0.14), glow_eyes=False,
            shoulder_w=84, waist_w=62
        ),
        "paris": dict(
            skin=SKIN_LIGHT, shade=SKIN_LIGHT_SHADE,
            tunic=BLUE_ROYAL, tunic_dark=BLUE_ROYAL_DARK, cape=(0.15, 0.28, 0.50),
            bracer=(0.60, 0.46, 0.26), belt=GOLD, hair=(0.32, 0.22, 0.14),
            helmet=None, beard=None, glow_eyes=False,
            shoulder_w=66, waist_w=48
        ),
        "apollo": dict(
            skin=(0.96, 0.82, 0.50), shade=(0.86, 0.66, 0.28),
            tunic=(0.98, 0.94, 0.80), tunic_dark=(0.88, 0.78, 0.46), cape=GOLD_LIGHT,
            bracer=GOLD_LIGHT, belt=GOLD, hair=GOLD_LIGHT,
            helmet="sun_crown", beard=None, glow_eyes=True,
            shoulder_w=80, waist_w=58
        ),
    }[char_id]

    if silhouette:
        # Pure black silhouette mode for dramatic sunburst clash frames
        sil = (0.06, 0.05, 0.05)
        cfg = {**cfg, "skin": sil, "shade": sil, "tunic": sil, "tunic_dark": sil,
               "cape": sil, "bracer": sil, "belt": sil, "hair": sil,
               "beard": sil if cfg["beard"] else None, "glow_eyes": False}

    # Pose angles (radians: 0 = straight down)
    poses = {
        "idle": (0.18, -0.25, -0.18, 0.25),
        "hero_spear": (0.28, -0.55, -2.55, -0.25),
        "point": (0.15, -0.15, -1.45, -0.10),
        "crossed": (-0.62, -1.30, 0.62, 1.30),
        "charge": (0.95, -0.70, -2.15, -0.45),
        "nervous": (0.35, -1.65, -0.35, 1.65),
        "bow_aim": (1.40, -0.15, -1.25, 1.15),
        "dip_baby": (0.25, -0.20, -1.52, 0.05),
        "guide_arrow": (0.25, -0.30, -1.65, -0.10),
        "victory": (0.30, -0.20, -2.70, -0.15),
    }
    ul, fl, ur, fr = poses.get(pose, poses["idle"])
    # Subtle idle sway
    ul += math.sin(t_sec * 2.3) * 0.03
    ur -= math.sin(t_sec * 2.3) * 0.03

    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(scale * facing, scale * breath)

    # Optional golden god/invincible aura
    if glow_aura > 0.01 and not silhouette:
        pat = cairo.RadialGradient(0, -100, 30, 0, -100, 260)
        pat.add_color_stop_rgba(0, 1.0, 0.88, 0.35, 0.45 * glow_aura)
        pat.add_color_stop_rgba(1, 1.0, 0.72, 0.12, 0.0)
        ctx.set_source(pat)
        ctx.arc(0, -100, 260, 0, math.pi * 2)
        ctx.fill()

    sw = cfg["shoulder_w"]
    ww = cfg["waist_w"]

    # Flowing back hair behind torso for Thetis (Rhea/Hera style)
    if char_id == "thetis":
        ctx.move_to(-64, -275)
        ctx.curve_to(-86, -185, -90, -115, -72, -65)
        ctx.line_to(72, -65)
        ctx.curve_to(90, -115, 86, -185, 64, -275)
        ctx.close_path()
        fill_stroke(ctx, cfg["hair"], INK, 4.0)

    # Cape behind torso
    if cfg["cape"] is not None:
        flutter = math.sin(t_sec * 5.2) * 14.0
        ctx.move_to(-sw * 0.85, -142)
        ctx.line_to(sw * 0.85, -142)
        ctx.line_to(sw * 1.15 + flutter, 130)
        ctx.line_to(-sw * 1.15 + flutter * 0.6, 130)
        ctx.close_path()
        fill_stroke(ctx, cfg["cape"], INK, 4.0)

    # Back/lower skirt/tunic
    ctx.move_to(-ww, 12)
    ctx.line_to(ww, 12)
    ctx.line_to(ww * 1.32, 135)
    ctx.line_to(-ww * 1.32, 135)
    ctx.close_path()
    fill_stroke(ctx, cfg["tunic_dark"], INK, 4.2)

    # Tapered V-chest torso
    ctx.move_to(-sw, -145)
    ctx.line_to(sw, -145)
    ctx.line_to(ww, 15)
    ctx.line_to(-ww, 15)
    ctx.close_path()
    fill_stroke(ctx, cfg["tunic"], INK, 4.4)

    # Right-side cel shadow on torso
    if not silhouette:
        ctx.save()
        ctx.move_to(0, -143)
        ctx.line_to(sw - 2, -143)
        ctx.line_to(ww - 2, 13)
        ctx.line_to(0, 13)
        ctx.close_path()
        ctx.set_source_rgba(0.10, 0.06, 0.04, 0.16)
        ctx.fill()
        ctx.restore()

    # Armor breastplate detail or toga sash
    if not silhouette:
        if char_id in ("achilles", "patroclus", "hector"):
            # Pectoral plates
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(3.0)
            ctx.move_to(-sw * 0.62, -92)
            ctx.line_to(-8, -86)
            ctx.line_to(-8, -120)
            ctx.move_to(sw * 0.62, -92)
            ctx.line_to(8, -86)
            ctx.line_to(8, -120)
            ctx.stroke()
        elif char_id == "apollo":
            ctx.move_to(-sw * 0.7, -144)
            ctx.line_to(-sw * 0.25, -144)
            ctx.line_to(ww * 0.85, 14)
            ctx.line_to(ww * 0.35, 14)
            ctx.close_path()
            fill_stroke(ctx, GOLD_LIGHT, INK, 3.0)

    # Belt + round buckle (exact Zeus belt style!)
    rounded_rect(ctx, -ww - 3, 2, (ww + 3) * 2, 24, 6)
    fill_stroke(ctx, cfg["belt"], INK, 3.8)
    ctx.arc(0, 14, 15, 0, math.pi * 2)
    fill_stroke(ctx, GOLD_LIGHT if not silhouette else cfg["belt"], INK, 3.2)

    # Arms (ball-jointed shoulders!)
    _draw_arm(ctx, -sw - 8, -122, ul, fl, cfg["skin"], cfg["bracer"], held_item=held_l)
    _draw_arm(ctx, sw + 8, -122, ur, fr, cfg["skin"], cfg["bracer"], held_item=held_r)

    # Neck
    rounded_rect(ctx, -22, -172, 44, 38, 10)
    fill_stroke(ctx, cfg["shade"], INK, 4.0)



    # Shield-shaped Head (exact Zeus/Kratos/Hera geometry)
    ctx.save()
    ctx.translate(0, -238)
    # Ears
    for ex in (-56, 56):
        ctx.arc(ex, 6, 14, 0, math.pi * 2)
        fill_stroke(ctx, cfg["skin"], INK, 3.8)
    # Main head polygon with rounded corners
    ctx.move_to(-54, -56)
    ctx.curve_to(-54, -84, 54, -84, 54, -56)
    ctx.line_to(52, 24)
    ctx.curve_to(48, 60, 18, 76, 0, 78)
    ctx.curve_to(-18, 76, -48, 60, -52, 24)
    ctx.close_path()
    fill_stroke(ctx, cfg["skin"], INK, 4.4)

    # Half-face soft cel shadow (signature Zeus lighting!)
    if not silhouette:
        ctx.save()
        ctx.move_to(2, -74)
        ctx.line_to(54, -56)
        ctx.line_to(52, 24)
        ctx.curve_to(48, 60, 18, 76, 0, 78)
        ctx.close_path()
        ctx.set_source_rgba(0.22, 0.11, 0.05, 0.16)
        ctx.fill()
        ctx.restore()

    if not silhouette:
        # Eyes
        for side in (-1, 1):
            ex = side * 22
            ey = -6
            if is_blink:
                ctx.move_to(ex - 12, ey)
                ctx.line_to(ex + 12, ey)
                ctx.set_source_rgb(*INK)
                ctx.set_line_width(4.0)
                ctx.stroke()
            elif cfg["glow_eyes"]:
                ctx.save()
                ctx.translate(ex, ey)
                ctx.scale(1.0, 0.62)
                ctx.arc(0, 0, 14, 0, math.pi * 2)
                fill_stroke(ctx, (0.98, 0.99, 1.0), INK, 3.2)
                ctx.restore()
            else:
                ctx.arc(ex, ey, 11 if expr != "shocked" else 14, 0, math.pi * 2)
                fill_stroke(ctx, WHITE, INK, 3.0)
                ctx.arc(ex + (2 if facing > 0 else -2), ey, 5.5, 0, math.pi * 2)
                fill_stroke(ctx, INK, None, 0)
                ctx.arc(ex + 4, ey - 3, 2.2, 0, math.pi * 2)
                fill_stroke(ctx, WHITE, None, 0)

        # Bold blocky eyebrows
        brow_angles = {
            "stoic": (0.14, -0.14, -24),
            "angry": (0.36, -0.36, -21),
            "rage": (0.45, -0.45, -19),
            "smug": (0.18, -0.28, -26),
            "nervous": (-0.28, 0.28, -28),
            "shocked": (-0.22, 0.22, -32),
            "sad": (-0.30, 0.30, -26),
        }
        bl, br, by = brow_angles.get(expr, brow_angles["stoic"])
        for side, ang in ((-1, bl), (1, br)):
            ctx.save()
            ctx.translate(side * 22, by)
            ctx.rotate(ang)
            rounded_rect(ctx, -16, -6, 32, 11, 4)
            fill_stroke(ctx, cfg["hair"], INK, 2.8)
            ctx.restore()

        # Simple wedge nose
        ctx.move_to(0, -10)
        ctx.line_to(9, 18)
        ctx.line_to(-7, 18)
        ctx.close_path()
        fill_stroke(ctx, cfg["shade"], INK, 2.5)

        # Beard (Agamemnon / Hector)
        if cfg["beard"] is not None:
            ctx.move_to(-46, 26)
            ctx.line_to(46, 26)
            ctx.line_to(34, 72)
            ctx.line_to(0, 96)
            ctx.line_to(-34, 72)
            ctx.close_path()
            fill_stroke(ctx, cfg["beard"], INK, 3.8)

        # Mouth
        if expr in ("angry", "rage"):
            rounded_rect(ctx, -20, 34, 40, 18, 5)
            fill_stroke(ctx, WHITE, INK, 3.2)
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(2.2)
            for gx in (-8, 0, 8):
                ctx.move_to(gx, 34)
                ctx.line_to(gx, 52)
                ctx.stroke()
        elif expr == "shocked":
            ctx.arc(0, 44, 12, 0, math.pi * 2)
            fill_stroke(ctx, (0.35, 0.12, 0.12), INK, 3.2)
        elif expr == "smug":
            ctx.move_to(-16, 42)
            ctx.curve_to(-2, 46, 12, 40, 20, 32)
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(4.0)
            ctx.stroke()
        elif expr in ("nervous", "sad"):
            ctx.move_to(-15, 46)
            ctx.curve_to(-5, 36, 5, 36, 15, 46)
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(4.0)
            ctx.stroke()
        else:
            ctx.move_to(-16, 42)
            ctx.line_to(16, 42)
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(4.0)
            ctx.stroke()

        # Sweat drop for nervous expressions
        if expr == "nervous":
            ctx.move_to(42, -38)
            ctx.curve_to(34, -22, 34, -14, 42, -14)
            ctx.curve_to(50, -14, 50, -22, 42, -38)
            fill_stroke(ctx, (0.62, 0.88, 1.0), INK, 2.5)

    # Helmets / Crowns / Hair on top
    hmode = cfg["helmet"]
    if hmode in ("achilles", "achilles_big"):
        sc_h = 1.18 if hmode == "achilles_big" else 1.0
        ctx.save()
        ctx.scale(sc_h, sc_h)
        # Sweeping crimson horsehair plume
        ctx.move_to(-12, -74)
        ctx.curve_to(-32, -148, 36, -158, 56, -78)
        ctx.curve_to(26, -110, -4, -104, 10, -74)
        ctx.close_path()
        fill_stroke(ctx, CRIMSON if not silhouette else cfg["skin"], INK, 4.0)
        # Bronze dome + nose guard + cheek guards
        ctx.move_to(-58, -32)
        ctx.curve_to(-58, -94, 58, -94, 58, -32)
        ctx.line_to(54, -18)
        ctx.line_to(10, -34)
        ctx.line_to(0, -12)
        ctx.line_to(-10, -34)
        ctx.line_to(-54, -18)
        ctx.close_path()
        fill_stroke(ctx, GOLD if not silhouette else cfg["skin"], INK, 4.2)
        ctx.restore()
    elif hmode == "trojan":
        # Blue-gold Trojan crest
        ctx.move_to(-14, -74)
        ctx.curve_to(-22, -140, 26, -144, 42, -76)
        ctx.close_path()
        fill_stroke(ctx, BLUE_ROYAL if not silhouette else cfg["skin"], INK, 4.0)
        ctx.move_to(-58, -28)
        ctx.curve_to(-58, -92, 58, -92, 58, -28)
        ctx.line_to(48, -16)
        ctx.line_to(0, -28)
        ctx.line_to(-48, -16)
        ctx.close_path()
        fill_stroke(ctx, BRONZE if not silhouette else cfg["skin"], INK, 4.2)
    elif hmode == "crown":
        # Spiked royal gold crown (like Hera/Poseidon/Agamemnon)
        ctx.move_to(-48, -56)
        ctx.line_to(-52, -104)
        ctx.line_to(-24, -78)
        ctx.line_to(0, -114)
        ctx.line_to(24, -78)
        ctx.line_to(52, -104)
        ctx.line_to(48, -56)
        ctx.close_path()
        fill_stroke(ctx, GOLD if not silhouette else cfg["skin"], INK, 4.0)
    elif hmode == "diadem":
        # Golden headband + hairline
        ctx.move_to(-54, -44)
        ctx.curve_to(-46, -86, 46, -86, 54, -44)
        ctx.line_to(46, -34)
        ctx.curve_to(20, -54, -20, -54, -46, -34)
        ctx.close_path()
        fill_stroke(ctx, cfg["hair"], INK, 3.8)
        ctx.rectangle(-50, -58, 100, 12)
        fill_stroke(ctx, GOLD_LIGHT, INK, 2.8)
    elif hmode == "sun_crown":
        # Helios/Apollo radial golden sun spikes!
        for i in range(9):
            ang = -math.pi * 0.92 + i * (math.pi * 0.84 / 8.0)
            ctx.save()
            ctx.rotate(ang + math.pi / 2)
            ctx.move_to(-10, -72)
            ctx.line_to(0, -124)
            ctx.line_to(10, -72)
            ctx.close_path()
            fill_stroke(ctx, GOLD_LIGHT, INK, 3.2)
            ctx.restore()
        ctx.move_to(-52, -46)
        ctx.curve_to(-44, -84, 44, -84, 52, -46)
        ctx.close_path()
        fill_stroke(ctx, GOLD, INK, 3.5)
    else:
        # Neat hair cap (Paris / bareheaded)
        ctx.move_to(-56, -36)
        ctx.curve_to(-54, -88, 54, -88, 56, -36)
        ctx.line_to(44, -44)
        ctx.line_to(14, -36)
        ctx.line_to(-14, -44)
        ctx.line_to(-44, -36)
        ctx.close_path()
        fill_stroke(ctx, cfg["hair"], INK, 4.0)

    ctx.restore()  # end head
    ctx.restore()  # end character


def draw_chibi_baby(ctx, cx, cy, scale=1.0, expr="grumpy",
                    upside_down=False, show_foot=False, golden_glow=0.0):
    """Exact Zeus-reference chibi baby in teardrop white swaddle blanket."""
    ctx.save()
    ctx.translate(cx, cy)
    if upside_down:
        ctx.rotate(math.pi)
    ctx.scale(scale, scale)

    if golden_glow > 0.01:
        pat = cairo.RadialGradient(0, 10, 15, 0, 10, 145)
        pat.add_color_stop_rgba(0, 1.0, 0.90, 0.38, 0.65 * golden_glow)
        pat.add_color_stop_rgba(1, 1.0, 0.72, 0.15, 0.0)
        ctx.set_source(pat)
        ctx.arc(0, 10, 145, 0, math.pi * 2)
        ctx.fill()

    # Teardrop white swaddle body
    ctx.move_to(-66, 12)
    ctx.curve_to(-82, 84, -42, 128, 0, 134)
    ctx.curve_to(42, 128, 82, 84, 66, 12)
    ctx.curve_to(40, -10, -40, -10, -66, 12)
    ctx.close_path()
    fill_stroke(ctx, WHITE, INK, 4.5)
    # Swaddle V-fold line
    ctx.move_to(-56, 26)
    ctx.line_to(14, 78)
    ctx.move_to(56, 26)
    ctx.line_to(-18, 92)
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(3.2)
    ctx.stroke()

    # Optional cute dry foot poking out!
    if show_foot:
        ctx.save()
        ctx.translate(46, 112)
        ctx.rotate(0.45)
        rounded_rect(ctx, -18, -14, 48, 28, 13)
        fill_stroke(ctx, SKIN_HERO, INK, 3.8)
        ctx.restore()

    # Ears
    for ex in (-56, 56):
        ctx.arc(ex, -22, 13, 0, math.pi * 2)
        fill_stroke(ctx, SKIN_HERO, INK, 3.8)

    # Big round chibi head
    ctx.arc(0, -26, 56, 0, math.pi * 2)
    fill_stroke(ctx, SKIN_HERO, INK, 4.5)

    # Little golden curly hair swirl on top (exact Zeus baby curl!)
    ctx.move_to(0, -82)
    ctx.curve_to(-18, -104, 22, -112, 14, -92)
    ctx.curve_to(10, -84, -2, -88, 2, -96)
    ctx.set_source_rgb(*GOLD)
    ctx.set_line_width(6.5)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.stroke_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(2.5)
    ctx.stroke()

    # Rosy pink blush ovals
    for bx in (-34, 34):
        ctx.save()
        ctx.translate(bx, -10)
        ctx.scale(1.0, 0.65)
        ctx.arc(0, 0, 11, 0, math.pi * 2)
        ctx.set_source_rgba(0.92, 0.45, 0.45, 0.45)
        ctx.fill()
        ctx.restore()

    # Eyes & brows
    for side in (-1, 1):
        ex = side * 20
        ey = -26
        if expr == "shocked":
            ctx.arc(ex, ey, 13, 0, math.pi * 2)
            fill_stroke(ctx, WHITE, INK, 3.2)
            ctx.arc(ex, ey, 4.5, 0, math.pi * 2)
            fill_stroke(ctx, INK, None, 0)
        else:
            ctx.arc(ex, ey, 7.5, 0, math.pi * 2)
            fill_stroke(ctx, INK, None, 0)
            ctx.arc(ex + 2.5, ey - 2.5, 2.5, 0, math.pi * 2)
            fill_stroke(ctx, WHITE, None, 0)

    if expr == "grumpy":
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(4.5)
        ctx.move_to(-32, -42)
        ctx.line_to(-10, -34)
        ctx.move_to(32, -42)
        ctx.line_to(10, -34)
        ctx.stroke()
        ctx.move_to(-10, -6)
        ctx.curve_to(-3, -12, 3, -12, 10, -6)
        ctx.stroke()
    elif expr == "sad":
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(4.0)
        ctx.move_to(-32, -36)
        ctx.line_to(-10, -44)
        ctx.move_to(32, -36)
        ctx.line_to(10, -44)
        ctx.stroke()
        ctx.move_to(-10, -4)
        ctx.curve_to(-4, -12, 4, -12, 10, -4)
        ctx.stroke()
    elif expr == "shocked":
        ctx.arc(0, -6, 10, 0, math.pi * 2)
        fill_stroke(ctx, (0.35, 0.12, 0.12), INK, 3.2)

    ctx.restore()
