#!/usr/bin/env python3
"""ApexVein v5 FINAL MAX EDITION — Viral Cinematic Short (1080x1920 @ 30 FPS).

Upgrades v4 with:
  - Snappy ~25-28s pacing driven directly by v5_timings.json & 132 BPM v5_mixed.wav
  - Word-by-word kinetic pop captions (spring scale bounce, stroke outline, active highlight)
  - 2-3 frame RGB chromatic aberration glitch pulse on major drops (Scene 2 shatter & Scene 4 lock)
  - Dynamic crosshair hit-marker ('X') expanding outward on every diamond break & axe hit
  - Dynamic environmental rim lighting on 3D tools (lava orange flicker + cyan hit flash + golden forest glow)
  - Foreground blurred depth-of-field crystal shards & emerald leaves swooshing across camera lens
  - Seamless loop ending cross-fading smoothly back into frame 0
  - Retains ALL v4 polish: ghost swing trails, slash arcs, speedlines, Dutch roll, zoom punch,
    floating loot popups, XP orbs -> live XP bar, shimmer glints, Durability Guard, bottom progress bar.
"""
import argparse
import json
import math
import random
import subprocess
import time
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

W, H = 1080, 1920
FPS = 30

ROOT = Path("/home/antigravity/hollow-chime")
WORK = ROOT / "shorts" / "apexvein"
ART = Path("/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/86ea8178-76aa-4e9e-ba29-27cb380e2294")

PLATES = {
    "cave": ART / "apexvein_s1_cave_1798827152411.jpg",
    "burst": ART / "apexvein_s2_burst_1798827154114.jpg",
    "forest": ART / "apexvein_s3_forest_1798827152124.jpg",
    "replant": ART / "apexvein_s3_replant_1798827157352.jpg",
}
TOOL_DIA_PATH = WORK / "tool_pick_dia_3d.png"
TOOL_AXE_PATH = WORK / "tool_axe_neth_3d.png"
TOOL_NETH_PATH = WORK / "tool_pick_neth_3d.png"
ICON_PATH = ROOT / "apexvein-dist" / "apexvein_icon_512.png"
TIMINGS_JSON = WORK / "v5_timings.json"
MIXED_WAV = WORK / "v5_mixed.wav"
OUT_MP4 = WORK / "ApexVein_V5_FINAL_Short_1080x1920.mp4"
QA_PATH = WORK / "apexvein_v5_qa.jpg"

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

F_TITLE = ImageFont.truetype(FONT_BOLD, 72)
F_MED = ImageFont.truetype(FONT_BOLD, 40)
F_POP = ImageFont.truetype(FONT_BOLD, 34)
F_BADGE = ImageFont.truetype(FONT_BOLD, 28)
F_HUD = ImageFont.truetype(FONT_MONO, 29)
F_SLOT = ImageFont.truetype(FONT_MONO, 26)
F_SMALL = ImageFont.truetype(FONT_BOLD, 28)
F_XP = ImageFont.truetype(FONT_MONO, 27)

# Pre-rendered kinetic caption font cache
_KIN_FONTS = {}


def kin_font(size):
    sz = max(36, min(116, int(size)))
    if sz not in _KIN_FONTS:
        _KIN_FONTS[sz] = ImageFont.truetype(FONT_BOLD, sz)
    return _KIN_FONTS[sz]


RNG = random.Random(202705)

# Kinetic Hinglish caption chunks mapped per scene (word, highlight_color)
KINETIC_SCENES = {
    "v5_s1": [
        [("EK", (255, 255, 255)), ("DIAMOND", (85, 252, 255))],
        [("TODO...", (255, 224, 90))],
        [("POORI", (255, 255, 255)), ("VEIN", (85, 252, 255))],
        [("1 SEC", (255, 224, 90)), ("GAYAB!", (255, 95, 95))],
    ],
    "v5_s2": [
        [("SHIFT", (255, 224, 90)), ("DABAO", (255, 255, 255))],
        [("LAG-FREE", (85, 255, 195)), ("WAVE!", (85, 252, 255))],
        [("AUTO", (255, 224, 90)), ("PICKUP", (85, 255, 195))],
        [("LAVA", (255, 145, 65)), ("SAFE!", (85, 255, 170))],
        [("RISING", (200, 155, 255)), ("CHIME!", (85, 252, 255))],
    ],
    "v5_s3": [
        [("1 AXE", (255, 224, 90)), ("HIT", (255, 125, 95))],
        [("POORA", (255, 255, 255)), ("PED", (125, 255, 130))],
        [("CLEAR!", (85, 255, 175))],
        [("SAPLING", (125, 255, 130)), ("AUTO-", (255, 255, 255))],
        [("REPLANT!", (255, 224, 90))],
    ],
    "v5_s4": [
        [("SMART", (255, 224, 90)), ("GUARD!", (85, 255, 175))],
        [("2 LEFT", (255, 95, 95)), ("PE", (255, 255, 255))],
        [("AUTO", (85, 252, 255)), ("STOP!", (85, 255, 175))],
        [("KABHI", (255, 255, 255)), ("NAHI", (255, 224, 90))],
        [("TOOTEGA!", (85, 255, 175))],
    ],
    "v5_s5": [
        [("LIVE", (85, 255, 195)), ("NOW!", (255, 224, 90))],
        [("1.21.8", (255, 224, 90)), ("– 26.4.1", (85, 255, 195))],
        [("CURSEFORGE", (255, 155, 70))],
        [("DOWNLOAD!", (255, 224, 90))],
    ],
}


def load_plate(path, overscan=1.28):
    im = Image.open(path).convert("RGB")
    tw, th = int(W * overscan), int(H * overscan)
    sw, sh = im.size
    tar, car = tw / th, sw / sh
    if car > tar:
        nw = int(sh * tar)
        im = im.crop(((sw - nw) // 2, 0, (sw - nw) // 2 + nw, sh))
    else:
        nh = int(sw / tar)
        im = im.crop((0, (sh - nh) // 2, sw, (sh - nh) // 2 + nh))
    im = im.resize((tw, th), Image.Resampling.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.10)
    im = ImageEnhance.Color(im).enhance(1.16)
    return im


def sample_camera(plate, zoom=1.0, pan_x=0.0, pan_y=0.0, roll_deg=0.0):
    pw, ph = plate.size
    cw = max(200, min(pw, int(W / zoom)))
    ch = max(200, min(ph, int(H / zoom)))
    cx = pw * 0.5 + pan_x
    cy = ph * 0.5 + pan_y
    x0 = max(0, min(pw - cw, int(cx - cw * 0.5)))
    y0 = max(0, min(ph - ch, int(cy - ch * 0.5)))
    crop = plate.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.Resampling.BILINEAR)
    if abs(roll_deg) > 0.10:
        crop = crop.rotate(roll_deg, resample=Image.Resampling.BILINEAR, expand=False)
    return crop.convert("RGBA")


def apply_chromatic_aberration(rgba_img, shift_px=12):
    """Fast RGB channel horizontal offset glitch pulse."""
    if shift_px <= 0:
        return rgba_img
    r, g, b, a = rgba_img.split()
    r = ImageChops.offset(r, int(shift_px), 0)
    b = ImageChops.offset(b, -int(shift_px), 0)
    return Image.merge("RGBA", (r, g, b, a))


def make_tool_scaled(path, max_dim=660):
    im = Image.open(path).convert("RGBA")
    im.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
    return im


def make_rim_tinted_tool(sprite, rim_col=(255, 130, 40), strength=0.45, from_bottom=True):
    """Pre-compute directional edge rim highlight clipped strictly to sprite alpha."""
    w, h = sprite.size
    alpha = sprite.split()[3]
    # Shift alpha slightly opposite the light direction to isolate edge pixels
    dx = 0
    dy = -8 if from_bottom else 8
    shifted = ImageChops.offset(alpha, dx, dy)
    edge = ImageChops.subtract(alpha, shifted)
    edge = edge.filter(ImageFilter.GaussianBlur(radius=5))
    edge = edge.point(lambda v: min(255, int(v * strength * 2.2)))
    rim = Image.new("RGBA", (w, h), (*rim_col, 0))
    rim.putalpha(edge)
    return Image.alpha_composite(sprite, rim)


def apply_shimmer_band(sprite, u, col=(255, 255, 255)):
    w, h = sprite.size
    glint = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(glint)
    pos = -w * 0.4 + u * (w * 1.8)
    d.polygon([(pos, 0), (pos + w * 0.22, 0), (pos - w * 0.25, h), (pos - w * 0.47, h)], fill=(*col, 128))
    mask = sprite.split()[3]
    out = sprite.copy()
    g_masked = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    g_masked.paste(glint, (0, 0), mask)
    return Image.alpha_composite(out, g_masked)


def make_tool_flash(sprite, col=(145, 255, 255), alpha=125):
    w, h = sprite.size
    a = sprite.split()[3].point(lambda v: int(v * (alpha / 255.0)))
    ov = Image.new("RGBA", (w, h), (*col, 0))
    ov.putalpha(a)
    return Image.alpha_composite(sprite, ov)


def paste_swinging_tool(canvas, tool_spr, swing_val, base_x, base_y, slash_col=(90, 250, 255), with_ghost=True):
    def pose(sv):
        ang = 14.0 - sv * 38.0
        px = base_x - int(sv * 94)
        py = base_y + int(abs(sv) * 62) - int(sv * 45)
        return ang, px, py

    if with_ghost and abs(swing_val) > 0.14:
        for lag, alpha_mult in ((0.26, 0.20), (0.13, 0.42)):
            lag_sv = math.sin(math.asin(max(-1.0, min(1.0, swing_val))) - lag * 1.45)
            ang, px, py = pose(lag_sv)
            rt = tool_spr.rotate(ang, resample=Image.Resampling.BILINEAR, expand=True)
            a = rt.split()[3].point(lambda v: int(v * alpha_mult))
            ghost = Image.new("RGBA", rt.size, (*slash_col, 0))
            ghost.putalpha(a)
            canvas.paste(ghost, (px - rt.width // 2, py - rt.height // 2), ghost)

    ang, px, py = pose(swing_val)
    rt = tool_spr.rotate(ang, resample=Image.Resampling.BILINEAR, expand=True)
    canvas.paste(rt, (px - rt.width // 2, py - rt.height // 2), rt)


def make_fg_crystal_sprite(size=96):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = size // 2
    pts = [(c, 8), (size - 16, c - 6), (c + 8, size - 8), (16, c + 10)]
    d.polygon(pts, fill=(75, 248, 255, 195), outline=(215, 255, 255, 235))
    d.polygon([(c, 16), (c + 14, c - 2), (c - 4, size - 20)], fill=(205, 255, 255, 140))
    return im.filter(ImageFilter.GaussianBlur(radius=6))


def make_fg_leaf_sprite(size=84):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([12, 22, size - 12, size - 22], fill=(95, 232, 92, 190))
    d.ellipse([22, 28, size - 26, size - 32], fill=(175, 255, 130, 140))
    return im.filter(ImageFilter.GaussianBlur(radius=5))


def make_diamond_item(size=58):
    grid = [
        "...cc...", "..cwwc..", ".cwbbwc.", "cwbBBbwc",
        "cwbBBbwc", ".cbbbb..", "..cbbc..", "...cc...",
    ]
    pal = {"c": (16, 118, 142, 255), "w": (215, 255, 255, 255), "b": (38, 232, 248, 255), "B": (125, 255, 255, 255)}
    im = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
    px = im.load()
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch in pal:
                px[x, y] = pal[ch]
    return im.resize((size, size), Image.NEAREST)


def make_log_item(size=54):
    im = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
    px = im.load()
    for y in range(1, 7):
        for x in range(1, 7):
            px[x, y] = (176, 134, 78, 255) if y <= 2 else ((88, 60, 34, 255) if x % 2 == 0 else (118, 84, 48, 255))
    return im.resize((size, size), Image.NEAREST)


def make_xp_orb(size=30):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([0, 0, size - 1, size - 1], fill=(120, 255, 65, 115))
    d.ellipse([5, 5, size - 6, size - 6], fill=(165, 255, 95, 235))
    d.ellipse([9, 9, size - 10, size - 10], fill=(245, 255, 210, 255))
    return im


def make_heart(size=32):
    grid = [".rr.rr.", "rWrrRrr", "rrrrrrr", "rrrrrrr", ".rrrrr.", "..rrr..", "...r..."]
    pal = {"r": (235, 28, 38, 255), "R": (168, 12, 24, 255), "W": (255, 205, 210, 255)}
    im = Image.new("RGBA", (7, 7), (0, 0, 0, 0))
    px = im.load()
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch in pal:
                px[x, y] = pal[ch]
    return im.resize((size, size), Image.NEAREST)


def make_hunger(size=32):
    grid = ["..bbb..", ".bBBBb.", ".bBWBb.", "..bbbs.", "....ss.", "...sS..", "..ss..."]
    pal = {"b": (128, 64, 22, 255), "B": (200, 114, 46, 255), "W": (240, 174, 96, 255), "s": (228, 218, 198, 255), "S": (165, 155, 140, 255)}
    im = Image.new("RGBA", (7, 7), (0, 0, 0, 0))
    px = im.load()
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch in pal:
                px[x, y] = pal[ch]
    return im.resize((size, size), Image.NEAREST)


def draw_hitmarker(d, cx, cy, age, max_age=0.14, col=(125, 255, 255)):
    """Dynamic crisp diagonal 'X' hit-marker expanding around crosshair."""
    if not (0 <= age < max_age):
        return
    u = age / max_age
    inner = 16 + int(u * 18)
    outer = inner + 24 + int(u * 10)
    a = int(255 * (1.0 - u * u))
    w = max(3, int(8 * (1.0 - u * 0.55)))
    c_main = (255, 255, 255, a) if u < 0.35 else (*col, a)
    for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        p0 = (cx + sx * inner, cy + sy * inner)
        p1 = (cx + sx * outer, cy + sy * outer)
        d.line([p0, p1], fill=(0, 0, 0, int(a * 0.7)), width=w + 5)
        d.line([p0, p1], fill=c_main, width=w)


def draw_speedlines(d, t, intensity=1.0, col=(140, 250, 255)):
    if intensity <= 0.05:
        return
    cx, cy = W // 2, int(H * 0.46)
    rng = random.Random(int(t * 18) + 77)
    for _ in range(20):
        ang = rng.uniform(0, math.pi * 2)
        r0 = rng.uniform(330, 460)
        r1 = rng.uniform(760, 1080)
        a = int(rng.uniform(48, 130) * intensity)
        d.line(
            [(cx + math.cos(ang) * r0, cy + math.sin(ang) * r0),
             (cx + math.cos(ang) * r1, cy + math.sin(ang) * r1)],
            fill=(*col, a), width=rng.randint(3, 6),
        )


def draw_slash_arc(d, cx, cy, age, max_age=0.22, col=(105, 252, 255)):
    if not (0 <= age < max_age):
        return
    k = age / max_age
    a = int(235 * (1 - k))
    r = int(130 + 175 * k)
    d.arc([cx - r, cy - r, cx + r, cy + r], start=202, end=334, fill=(*col, a), width=max(2, int(24 * (1 - k))))


def draw_floating_popup(d, text, x, y, age, max_age=0.78, col=(110, 255, 255)):
    if not (0 <= age < max_age):
        return
    u = age / max_age
    py = y - u * 135
    alpha = int(255 * (1.0 - max(0.0, (u - 0.52) / 0.48)))
    tw = d.textlength(text, font=F_POP)
    d.text((x - tw / 2, py), text, font=F_POP, fill=(*col, alpha), stroke_width=4, stroke_fill=(0, 0, 0, min(230, alpha)))


def draw_kinetic_caption(d, scene_key, local_t, voice_dur, y_center=1345):
    """Word-by-word kinetic pop caption with elastic bounce scale & bold outline."""
    chunks = KINETIC_SCENES[scene_key]
    span = max(0.5, voice_dur) / len(chunks)
    idx = min(len(chunks) - 1, max(0, int(local_t / span)))
    u = (local_t - idx * span) / span  # 0..1 inside chunk

    # Elastic spring scale bounce: 1.24 -> 0.96 -> 1.0
    if u < 0.16:
        s = 0.72 + (u / 0.16) * 0.52
    elif u < 0.30:
        s = 1.24 - ((u - 0.16) / 0.14) * 0.28
    elif u < 0.40:
        s = 0.96 + ((u - 0.30) / 0.10) * 0.04
    else:
        s = 1.0

    font = kin_font(70 * s)
    words = chunks[idx]
    space_w = d.textlength(" ", font=font)
    widths = [d.textlength(w, font=font) for w, _ in words]
    total_w = sum(widths) + space_w * (len(words) - 1)

    # Subtle translucent pill behind popped words so it reads crisp over lava & bright forest
    px0 = (W - total_w) / 2 - 28
    px1 = (W + total_w) / 2 + 28
    py0 = y_center - 52 * s
    py1 = y_center + 54 * s
    d.rounded_rectangle([px0, py0, px1, py1], radius=24, fill=(4, 8, 16, 155))

    x = (W - total_w) / 2
    ty = y_center - 44 * s
    for (word, col), ww in zip(words, widths):
        d.text((x + 4, ty + 6), word, font=font, fill=(0, 0, 0, 175))
        d.text((x, ty), word, font=font, fill=(*col, 255), stroke_width=max(5, int(8 * s)), stroke_fill=(4, 6, 12, 255))
        x += ww + space_w


def draw_top_pill(d, text, accent=(0, 242, 255)):
    tw = d.textlength(text, font=F_BADGE)
    pw = int(tw + 66)
    x0 = (W - pw) // 2
    y0 = 96
    d.rounded_rectangle([x0, y0, x0 + pw, y0 + 60], radius=30, fill=(8, 12, 22, 224), outline=(*accent, 245), width=3)
    d.ellipse([x0 + 22, y0 + 22, x0 + 38, y0 + 38], fill=(*accent, 255))
    d.text((x0 + 48, y0 + 13), text, font=F_BADGE, fill=(246, 252, 255, 255))


def draw_mc_hud(im, d, dia_cnt, log_cnt, xp_lvl, xp_frac, active_slot, heart, hunger, dia_spr, log_spr, action_text, accent, show_crosshair=True, progress=0.0, hit_age=-1.0, hit_col=(125, 255, 255)):
    if show_crosshair:
        cx, cy = W // 2, H // 2 - 40
        d.rectangle([cx - 24, cy - 4, cx + 24, cy + 4], fill=(0, 0, 0, 120))
        d.rectangle([cx - 4, cy - 24, cx + 4, cy + 24], fill=(0, 0, 0, 120))
        d.rectangle([cx - 21, cy - 2, cx + 21, cy + 2], fill=(255, 255, 255, 240))
        d.rectangle([cx - 2, cy - 21, cx + 2, cy + 21], fill=(255, 255, 255, 240))
        if hit_age >= 0:
            draw_hitmarker(d, cx, cy, hit_age, 0.14, hit_col)

    tw = d.textlength(action_text, font=F_HUD)
    x0 = int((W - tw) / 2 - 28)
    x1 = int((W + tw) / 2 + 28)
    d.rounded_rectangle([x0, 1522, x1, 1578], radius=14, fill=(8, 12, 18, 222), outline=(*accent, 205), width=2)
    d.text(((W - tw) / 2, 1534), action_text, font=F_HUD, fill=(*accent, 255))

    slots = 7
    sw = 96
    gap = 6
    total_w = slots * sw + (slots - 1) * gap
    hx0 = (W - total_w) // 2
    hy0 = 1692

    for i in range(10):
        im.paste(heart, (hx0 + i * 32, hy0 - 80), heart)
        im.paste(hunger, (hx0 + total_w - 34 - i * 32, hy0 - 80), hunger)

    d.rectangle([hx0, hy0 - 30, hx0 + total_w, hy0 - 14], fill=(14, 20, 14, 225), outline=(0, 0, 0, 230), width=2)
    fw = max(4, int((total_w - 4) * xp_frac))
    d.rectangle([hx0 + 2, hy0 - 28, hx0 + 2 + fw, hy0 - 16], fill=(132, 255, 65, 255))
    lv_s = str(xp_lvl)
    lvw = d.textlength(lv_s, font=F_XP)
    d.text(((W - lvw) / 2 + 2, hy0 - 56), lv_s, font=F_XP, fill=(0, 0, 0, 255))
    d.text(((W - lvw) / 2, hy0 - 58), lv_s, font=F_XP, fill=(142, 255, 76, 255))

    d.rounded_rectangle([hx0 - 10, hy0 - 10, hx0 + total_w + 10, hy0 + sw + 10], radius=14, fill=(14, 16, 22, 222), outline=(132, 140, 160, 225), width=3)
    for i in range(slots):
        sx = hx0 + i * (sw + gap)
        sel = i == active_slot
        d.rounded_rectangle([sx, hy0, sx + sw, hy0 + sw], radius=8,
                            fill=(64, 72, 88, 228) if sel else (28, 32, 42, 210),
                            outline=(250, 254, 255, 255) if sel else (82, 88, 106, 195),
                            width=4 if sel else 2)
        if i == 0 and dia_cnt > 0:
            im.paste(dia_spr, (sx + 19, hy0 + 16), dia_spr)
            s = str(dia_cnt)
            d.text((sx + sw - d.textlength(s, font=F_SLOT) - 9, hy0 + sw - 31), s, font=F_SLOT, fill=(255, 255, 255, 255))
        elif i == 1 and log_cnt > 0:
            im.paste(log_spr, (sx + 21, hy0 + 18), log_spr)
            s = str(log_cnt)
            d.text((sx + sw - d.textlength(s, font=F_SLOT) - 9, hy0 + sw - 31), s, font=F_SLOT, fill=(255, 255, 255, 255))

    pw = int(W * max(0.0, min(1.0, progress)))
    d.rectangle([0, H - 10, W, H], fill=(15, 20, 30, 190))
    if pw > 0:
        d.rectangle([0, H - 10, pw, H], fill=(55, 248, 210, 255))


def vignette_overlay():
    v = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(v)
    for i in range(14):
        pad = i * 24
        a = max(0, int((14 - i) * 5.2))
        d.rectangle([pad, pad, W - pad, H - pad], outline=(4, 6, 14, a), width=26)
    return v.filter(ImageFilter.GaussianBlur(radius=14))


def paste_fg_debris(im, sprite, items, t, speed_mult=1.0):
    """Blurred foreground parallax debris swooshing across edges near the lens."""
    for x0, y0, vx, vy, sz, rot0, rspd in items:
        px = (x0 + t * vx * speed_mult) % (W + 240) - 120
        py = (y0 + t * vy * speed_mult) % (H + 240) - 120
        # Keep center relatively clear so focal action stays sharp
        if 250 < px < W - 250 and 450 < py < 1220:
            continue
        ang = rot0 + t * rspd
        sp = sprite.resize((sz, sz), Image.Resampling.BILINEAR).rotate(ang, resample=Image.Resampling.BILINEAR, expand=True)
        im.paste(sp, (int(px - sp.width // 2), int(py - sp.height // 2)), sp)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--timings", type=Path, default=TIMINGS_JSON)
    ap.add_argument("--audio", type=Path, default=MIXED_WAV)
    ap.add_argument("--out", type=Path, default=OUT_MP4)
    ap.add_argument("--qa", type=Path, default=QA_PATH)
    args = ap.parse_args()

    t0 = time.time()
    tm = json.loads(args.timings.read_text())
    sc = tm["scenes"]
    S1_T = sc["v5_s1"]["start"]
    S2_T = sc["v5_s2"]["start"]
    S3_T = sc["v5_s3"]["start"]
    S4_T = sc["v5_s4"]["start"]
    S5_T = sc["v5_s5"]["start"]
    TOTAL_DUR = tm["total_dur"]
    DIAMOND_TIMES = tm["dia_times"]
    TREE_TIMES = tm["tree_times"]
    SAPLING_T = tm["sapling_t"]
    GUARD_T = tm["guard_t"]

    print(f"Loaded v5 timings: TOTAL={TOTAL_DUR:.2f}s | engine={tm['engine']}")

    p_cave = load_plate(PLATES["cave"], 1.28)
    p_burst = load_plate(PLATES["burst"], 1.28)
    p_forest = load_plate(PLATES["forest"], 1.28)
    p_replant = load_plate(PLATES["replant"], 1.28)

    bg_guard = p_burst.crop((140, 220, 140 + W, 220 + H)).filter(ImageFilter.GaussianBlur(radius=10)).convert("RGBA")
    bg_guard = Image.alpha_composite(bg_guard, Image.new("RGBA", (W, H), (5, 9, 18, 152)))
    bg_cta = p_cave.crop((130, 220, 130 + W, 220 + H)).filter(ImageFilter.GaussianBlur(radius=12)).convert("RGBA")
    bg_cta = Image.alpha_composite(bg_cta, Image.new("RGBA", (W, H), (4, 8, 18, 174)))

    # 3D tools + pre-baked environmental rim-lighting variants!
    pick_dia_base = make_tool_scaled(TOOL_DIA_PATH, 665)
    pick_dia_lava = make_rim_tinted_tool(pick_dia_base, (255, 132, 36), strength=0.58, from_bottom=True)
    pick_dia_flash = make_tool_flash(pick_dia_lava, (130, 255, 255), alpha=110)

    axe_neth_base = make_tool_scaled(TOOL_AXE_PATH, 645)
    axe_neth_sun = make_rim_tinted_tool(axe_neth_base, (255, 228, 118), strength=0.48, from_bottom=False)
    axe_neth_green = make_rim_tinted_tool(axe_neth_base, (115, 255, 135), strength=0.55, from_bottom=True)
    axe_neth_flash = make_tool_flash(axe_neth_sun, (215, 145, 255), alpha=105)

    pick_neth_card = make_tool_scaled(TOOL_NETH_PATH, 325)

    fg_crystal = make_fg_crystal_sprite(104)
    fg_leaf = make_fg_leaf_sprite(92)
    fg_crystals = [(RNG.uniform(0, W + 200), RNG.uniform(0, H + 200), RNG.uniform(-340, -140), RNG.uniform(-220, -80), RNG.randint(68, 138), RNG.uniform(0, 360), RNG.uniform(-160, 160)) for _ in range(10)]
    fg_leaves = [(RNG.uniform(0, W + 200), RNG.uniform(0, H + 200), RNG.uniform(110, 260), RNG.uniform(160, 320), RNG.randint(64, 128), RNG.uniform(0, 360), RNG.uniform(-180, 180)) for _ in range(10)]

    heart = make_heart(32)
    hunger = make_hunger(32)
    dia_spr = make_diamond_item(58)
    log_spr = make_log_item(54)
    xp_orb = make_xp_orb(30)
    vig = vignette_overlay()

    raw_icon = Image.open(ICON_PATH).convert("RGBA").resize((440, 440), Image.Resampling.LANCZOS)
    mask = Image.new("L", (440, 440), 0)
    ImageDraw.Draw(mask).ellipse([12, 12, 428, 428], fill=255)
    mod_icon = Image.new("RGBA", (440, 440), (0, 0, 0, 0))
    mod_icon.paste(raw_icon, (0, 0), mask)

    embers = [(RNG.uniform(60, W - 60), RNG.uniform(0, H), RNG.uniform(130, 270), RNG.uniform(5, 13)) for _ in range(52)]
    motes = [(RNG.uniform(40, W - 40), RNG.uniform(0, H), RNG.uniform(45, 95), RNG.uniform(4, 11)) for _ in range(42)]

    total_frames = int(TOTAL_DUR * FPS)
    print(f"Rendering {total_frames} frames ({TOTAL_DUR:.2f}s @ {FPS}fps, ApexVein v5 FINAL MAX)...")

    ff = subprocess.Popen(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "rawvideo", "-vcodec", "rawvideo",
            "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS),
            "-i", "-",
            "-i", str(args.audio),
            "-c:v", "libx264", "-preset", "medium", "-crf", "24",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart",
            "-c:a", "aac", "-b:a", "128k",
            "-shortest",
            str(args.out),
        ],
        stdin=subprocess.PIPE,
    )

    qa_idx = {
        int((S1_T + sc["v5_s1"]["dur"] * 0.48) * FPS): "s1_cave",
        int((tm["s2_hit"] + 0.08) * FPS): "s2_glitch_hit",
        int((tm["s2_hit"] + 1.15) * FPS): "s2_burst",
        int((tm["s3_hit"] + 0.65) * FPS): "s3_forest",
        int((GUARD_T + 0.55) * FPS): "s4_guard",
        int((S5_T + 0.90) * FPS): "s5_cta",
    }
    qa_imgs = {}
    first_frame_rgb = None
    loop_fade_dur = 0.42

    for fidx in range(total_frames):
        t = fidx / FPS
        prog = t / TOTAL_DUR
        dia_cnt = sum(1 for dt_i in DIAMOND_TIMES if t >= dt_i + 0.28)
        log_cnt = min(16, sum(1 for tt in TREE_TIMES if t >= tt + 0.22))
        xp_total = 14.2 + dia_cnt * 0.22
        xp_lvl = int(xp_total)
        xp_frac = xp_total - xp_lvl

        # ---- SCENE 1: HOOK + LAVA RIM-LIT 3D PICKAXE + KINETIC CAPTIONS ----
        if t < S2_T:
            u = t / sc["v5_s1"]["dur"]
            im = sample_camera(p_cave, 1.04 + u * 0.14, math.sin(t * 0.95) * 28, math.sin(t * 1.6) * 14 - u * 26, roll_deg=math.sin(t * 0.8) * 0.9)
            im = Image.alpha_composite(im, vig)
            d = ImageDraw.Draw(im)

            for ex, ey0, espd, esz in embers:
                ey = (ey0 - t * espd) % H
                ex_w = ex + math.sin(t * 2.8 + ey0 * 0.02) * 22
                if ey > 820:
                    a = int(235 * min(1.0, (ey - 820) / 340))
                    d.ellipse([ex_w - esz, ey - esz, ex_w + esz, ey + esz], fill=(255, 165, 50, a))

            pulse = 0.5 + 0.5 * math.sin(t * 7.5)
            d.ellipse([360, 815, 740, 1195], outline=(85, 252, 255, int(95 * pulse)), width=6)

            shim_u = (t * 0.85) % 1.3
            p_base = pick_dia_lava if math.sin(t * 12.0) > -0.25 else pick_dia_base
            pick_s = apply_shimmer_band(p_base, shim_u, (165, 255, 255)) if shim_u <= 1.0 else p_base
            sw = math.sin(t * 3.1) * 0.10
            paste_swinging_tool(im, pick_s, sw, 825, 1290 + int(math.sin(t * 5.0) * 14), with_ghost=False)
            paste_fg_debris(im, fg_crystal, fg_crystals[:5], t, speed_mult=0.55)

            draw_top_pill(d, "APEXVEIN v1.0.0  ·  FABRIC", (45, 245, 255))
            draw_kinetic_caption(d, "v5_s1", t - S1_T, sc["v5_s1"]["voice_dur"])
            draw_mc_hud(im, d, 0, 0, 14, 0.2, 0, heart, hunger, dia_spr, log_spr, "Hold SHIFT + Break 1 Ore", (120, 242, 255), progress=prog)

        # ---- SCENE 2: SHATTER + RGB GLITCH + HIT-MARKER + FOREGROUND SHARDS ----
        elif t < S3_T:
            local = t - S2_T
            u = local / sc["v5_s2"]["dur"]
            shx = shy = roll = zoom_kick = 0.0
            hit_age = -1.0
            just_hit = False
            for idx, dt_i in enumerate(DIAMOND_TIMES):
                age = t - dt_i
                if 0 <= age < 0.14 and (hit_age < 0 or age < hit_age):
                    hit_age = age
                if 0 <= age < 0.10:
                    k = 1.0 - age / 0.10
                    shx += math.sin(fidx * 3.1) * k * 22.0
                    shy += math.cos(fidx * 3.5) * k * 19.0
                    roll += math.sin(fidx * 2.1) * k * 1.7
                    zoom_kick += k * 0.05
                    if age < 0.045:
                        just_hit = True

            im = sample_camera(p_burst, 1.04 + u * 0.13 + zoom_kick, shx + math.sin(local * 0.9) * 16, shy - u * 16, roll_deg=roll)
            im = Image.alpha_composite(im, vig)
            d = ImageDraw.Draw(im)

            sl_int = 0.85 if t < DIAMOND_TIMES[-1] + 0.4 else 0.28
            draw_speedlines(d, t, intensity=sl_int, col=(125, 252, 255))

            for ex, ey0, espd, esz in embers:
                ey = (ey0 - t * espd * 1.4) % H
                ex_w = ex + math.sin(t * 3.2 + ey0 * 0.02) * 26
                col = (95, 252, 255) if ey < 1180 else (255, 165, 50)
                d.ellipse([ex_w - esz, ey - esz, ex_w + esz, ey + esz], fill=(*col, 210))

            for idx, dt_i in enumerate(DIAMOND_TIMES):
                age = t - dt_i
                if 0 <= age < 0.30:
                    k = age / 0.30
                    r = int(55 + 320 * k)
                    d.ellipse([540 - r, 880 - r, 540 + r, 880 + r], outline=(105, 252, 255, int(235 * (1 - k))), width=7)
                if idx % 2 == 0 and 0 <= age < 0.22:
                    draw_slash_arc(d, 545, 885, age, 0.22, (130, 255, 255))
                if 0 <= age < 0.38:
                    uu = age / 0.38
                    eu = uu * uu * (3 - 2 * uu)
                    rng = random.Random(50 + idx)
                    ox = 540 + rng.uniform(-165, 165)
                    oy = 875 + rng.uniform(-145, 145)
                    fx = ox + (245 - ox) * eu
                    fy = oy + (1735 - oy) * eu - math.sin(uu * math.pi) * 165
                    pu = max(0, uu - 0.14)
                    peu = pu * pu * (3 - 2 * pu)
                    pfx = ox + (245 - ox) * peu
                    pfy = oy + (1735 - oy) * peu - math.sin(pu * math.pi) * 165
                    d.line([(pfx, pfy), (fx, fy)], fill=(85, 252, 255, 225), width=11)
                    im.paste(dia_spr, (int(fx - 29), int(fy - 29)), dia_spr)
                if idx % 2 == 1 and 0 <= age < 0.44:
                    uu = age / 0.44
                    eu = uu * uu * (3 - 2 * uu)
                    ox = 540 + (idx % 3 - 1) * 90
                    oy = 860
                    ex_p = ox + (540 - ox) * eu
                    ey_p = oy + (1655 - oy) * eu - math.sin(uu * math.pi) * 110
                    im.paste(xp_orb, (int(ex_p - 15), int(ey_p - 15)), xp_orb)
                if idx in (0, 5, 10, 15) and 0 <= age < 0.72:
                    label = "+1 DIAMOND" if idx < 15 else "COMBO x16!"
                    px_pop = 540 + ((idx % 3) - 1) * 205
                    draw_floating_popup(d, label, px_pop, 690, age, 0.72, (115, 255, 255) if idx < 15 else (255, 225, 85))

            swing = math.sin(local * 19.0) if t < DIAMOND_TIMES[-1] + 0.4 else 0.0
            tool_spr = pick_dia_flash if just_hit else pick_dia_lava
            paste_swinging_tool(im, tool_spr, swing, 835, 1285, slash_col=(85, 252, 255), with_ghost=True)

            # Foreground blurred flying crystal shards!
            paste_fg_debris(im, fg_crystal, fg_crystals, t, speed_mult=1.55)

            if local < 0.22:
                fa = int(205 * (1 - local / 0.22))
                im = Image.alpha_composite(im, Image.new("RGBA", (W, H), (145, 252, 255, fa)))

            # 2-3 frame RGB chromatic aberration glitch pulse on shatter & combo x16!
            s2_age = t - tm["s2_hit"]
            c16_age = t - DIAMOND_TIMES[-1]
            if 0 <= s2_age < 0.14:
                shift = int(18 * (1 - s2_age / 0.14))
                im = apply_chromatic_aberration(im, max(4, shift))
            elif 0 <= c16_age < 0.10:
                im = apply_chromatic_aberration(im, 12)

            d = ImageDraw.Draw(im)
            mined = sum(1 for dt_i in DIAMOND_TIMES if t >= dt_i)
            draw_top_pill(d, "APEXVEIN v1.0.0  ·  AUTO-PICKUP", (45, 245, 255))
            d.rounded_rectangle([62, 198, 300, 260], radius=14, fill=(8, 28, 38, 232), outline=(55, 248, 255, 255), width=4)
            d.text((88, 213), "SHIFT: ON", font=F_BADGE, fill=(120, 255, 255, 255))
            draw_kinetic_caption(d, "v5_s2", local, sc["v5_s2"]["voice_dur"])
            draw_mc_hud(im, d, dia_cnt, 0, xp_lvl, xp_frac, 0, heart, hunger, dia_spr, log_spr,
                        f"ApexVein » {mined}x Diamond Vein | Auto-Pickup", (85, 255, 195),
                        progress=prog, hit_age=hit_age, hit_col=(95, 252, 255))

        # ---- SCENE 3: RTX FOREST + RIM-LIT NETHERITE AXE + LEAVES PARALLAX ----
        elif t < S4_T:
            local = t - S3_T
            in_replant = t >= SAPLING_T
            hit_age = -1.0
            just_hit = False
            if not in_replant:
                u = local / max(0.1, SAPLING_T - S3_T)
                shx = shy = roll = 0.0
                for tt in TREE_TIMES:
                    age = t - tt
                    if 0 <= age < 0.14 and (hit_age < 0 or age < hit_age):
                        hit_age = age
                    if 0 <= age < 0.08:
                        k = 1.0 - age / 0.08
                        shx += math.sin(fidx * 2.7) * k * 16.0
                        shy += math.cos(fidx * 3.1) * k * 13.0
                        roll += math.cos(fidx * 1.9) * k * 1.2
                        if age < 0.04:
                            just_hit = True
                im = sample_camera(p_forest, 1.03 + u * 0.14, shx + math.sin(local) * 18, shy - u * 22, roll_deg=roll)
            else:
                u = (t - SAPLING_T) / max(0.1, S4_T - SAPLING_T)
                im = sample_camera(p_replant, 1.04 + u * 0.12, math.sin(local * 0.9) * 16, 18 - u * 28, roll_deg=math.sin(local * 0.7) * 0.6)

            im = Image.alpha_composite(im, vig)
            d = ImageDraw.Draw(im)

            for mx, my0, mspd, msz in motes:
                my = (my0 + t * mspd) % H
                mx_w = mx + math.sin(t * 2.2 + my0 * 0.03) * 34
                col = (255, 245, 175) if not in_replant else (125, 255, 125)
                d.ellipse([mx_w - msz, my - msz, mx_w + msz, my + msz], fill=(*col, 180))

            if not in_replant:
                draw_speedlines(d, t, intensity=0.40, col=(140, 255, 145))
                for idx, tt in enumerate(TREE_TIMES[:16]):
                    age = t - tt
                    if idx % 3 == 0 and 0 <= age < 0.22:
                        draw_slash_arc(d, 520, 900, age, 0.22, (195, 130, 255))
                    if 0 <= age < 0.34:
                        uu = age / 0.34
                        eu = uu * uu * (3 - 2 * uu)
                        rng = random.Random(200 + idx)
                        ox = 540 + rng.uniform(-140, 140)
                        oy = 900 + rng.uniform(-220, 80)
                        fx = ox + (347 - ox) * eu
                        fy = oy + (1735 - oy) * eu - math.sin(uu * math.pi) * 135
                        im.paste(log_spr, (int(fx - 27), int(fy - 27)), log_spr)
                    if idx in (0, 6, 12) and 0 <= age < 0.68:
                        draw_floating_popup(d, "+1 OAK LOG", 460 + (idx % 3) * 90, 780, age, 0.68, (255, 232, 130))
            else:
                age = t - SAPLING_T
                if age < 0.30:
                    fa = int(205 * (1 - age / 0.30))
                    im = Image.alpha_composite(im, Image.new("RGBA", (W, H), (225, 255, 200, fa)))
                    d = ImageDraw.Draw(im)
                if age < 1.25:
                    draw_floating_popup(d, "SAPLING REPLANTED!", 540, 930, age, 1.25, (125, 255, 135))

            swing = math.sin(local * 17.5) if not in_replant else math.sin(local * 2.5) * 0.08
            axe_spr = axe_neth_green if in_replant else (axe_neth_flash if just_hit else axe_neth_sun)
            paste_swinging_tool(im, axe_spr, swing, 835, 1300, slash_col=(190, 125, 255), with_ghost=not in_replant)
            paste_fg_debris(im, fg_leaf, fg_leaves, t, speed_mult=1.3 if not in_replant else 0.65)

            chopped = min(52, int(52 * min(1.0, local / max(0.1, SAPLING_T - S3_T))))
            draw_top_pill(d, "TREE CHOPPER + AUTO-REPLANT", (95, 248, 120))
            draw_kinetic_caption(d, "v5_s3", local, sc["v5_s3"]["voice_dur"])
            st = "Sapling Replanted!" if in_replant else "Chopping..."
            draw_mc_hud(im, d, dia_cnt, log_cnt, xp_lvl, xp_frac, 1, heart, hunger, dia_spr, log_spr,
                        f"ApexVein » {chopped}/52 Oak Tree | {st}", (125, 255, 135),
                        progress=prog, hit_age=hit_age, hit_col=(135, 255, 135))

        # ---- SCENE 4: SMART DURABILITY GUARD + SHIELD-LOCK RGB GLITCH ----
        elif t < S5_T:
            im = bg_guard.copy()
            d = ImageDraw.Draw(im)

            local = (t - S4_T) / max(0.1, sc["v5_s4"]["dur"])
            drop_u = min(1.0, (t - S4_T) / max(0.1, GUARD_T - S4_T))
            dur_val = max(2, int(2031 - drop_u * 2029))
            locked = t >= GUARD_T

            draw_top_pill(d, "SMART DURABILITY GUARD", (85, 255, 170) if locked else (255, 200, 75))
            border = (85, 255, 170, 255) if locked else (255, 105, 85, 255)
            d.rounded_rectangle([96, 470, 984, 1195], radius=38, fill=(10, 16, 28, 236), outline=border, width=6)

            shim_u = ((t - S4_T) * 1.1) % 1.3
            card_pick = apply_shimmer_band(pick_neth_card, shim_u, (230, 185, 255)) if shim_u <= 1.0 else pick_neth_card
            bob_p = int(math.sin(t * 4.2) * 10)
            im.paste(card_pick, (W // 2 - card_pick.width // 2, 515 + bob_p), card_pick)

            lbl = "NETHERITE PICKAXE"
            d.text(((W - d.textlength(lbl, font=F_MED)) / 2, 852), lbl, font=F_MED, fill=(244, 250, 255, 255))

            bx0, by0, bx1, by1 = 180, 926, 900, 984
            d.rounded_rectangle([bx0, by0, bx1, by1], radius=18, fill=(24, 30, 44, 255), outline=(108, 124, 150, 255), width=3)
            frac = dur_val / 2031.0
            fill_w = max(20, int((bx1 - bx0 - 8) * frac))
            bcol = (70, 245, 130, 255) if frac > 0.35 else ((255, 205, 65, 255) if frac > 0.12 else (255, 72, 72, 255))
            d.rounded_rectangle([bx0 + 4, by0 + 4, bx0 + 4 + fill_w, by1 - 4], radius=13, fill=bcol)

            dt_txt = f"{dur_val} / 2031 DURABILITY"
            d.text(((W - d.textlength(dt_txt, font=F_HUD)) / 2, 1012), dt_txt, font=F_HUD, fill=(245, 250, 255, 255))
            if locked:
                bt = "PAUSED SAFELY AT 2 — TOOL SAVED! ✓"
                bw = d.textlength(bt, font=F_SMALL) + 64
                d.rounded_rectangle([(W - bw) / 2, 1080, (W + bw) / 2, 1144], radius=24, fill=(12, 56, 44, 248), outline=(85, 255, 170, 255), width=3)
                d.text(((W - d.textlength(bt, font=F_SMALL)) / 2, 1094), bt, font=F_SMALL, fill=(140, 255, 208, 255))

            # Shield-lock RGB glitch pulse right when durability hits 2!
            g_age = t - GUARD_T
            if 0 <= g_age < 0.12:
                im = apply_chromatic_aberration(im, int(14 * (1 - g_age / 0.12)))
                d = ImageDraw.Draw(im)

            draw_kinetic_caption(d, "v5_s4", t - S4_T, sc["v5_s4"]["voice_dur"])
            draw_mc_hud(im, d, dia_cnt, log_cnt, xp_lvl, xp_frac, 0, heart, hunger, dia_spr, log_spr,
                        "ApexVein Paused » Low Durability (2 Left)" if locked else "Mining safely...",
                        (255, 212, 90) if locked else (120, 240, 255),
                        show_crosshair=False, progress=prog)

        # ---- SCENE 5: BEAT-REACTIVE 132 BPM END-CARD + SHIMMERING CTA ----
        else:
            im = bg_cta.copy()
            d = ImageDraw.Draw(im)
            local = min(1.0, (t - S5_T) / 0.40)
            zoom = 0.86 + 0.14 * math.sin(local * math.pi * 0.5)
            beat_p = 1.0 + 0.036 * max(0.0, math.sin((t - S5_T) * (math.pi * 2 * 132.0 / 60.0)))
            sz = int(440 * zoom * beat_p)
            ico = mod_icon.resize((sz, sz), Image.Resampling.LANCZOS)

            gr = int(288 * zoom * beat_p)
            d.ellipse([W // 2 - gr, 620 - gr, W // 2 + gr, 620 + gr], outline=(45, 245, 255, 175), width=9)
            d.ellipse([W // 2 - gr + 26, 620 - gr + 26, W // 2 + gr - 26, 620 + gr - 26], fill=(12, 52, 70, 130))
            im.paste(ico, (W // 2 - sz // 2, 620 - sz // 2), ico)

            t1 = "APEXVEIN"
            d.text(((W - d.textlength(t1, font=F_TITLE)) / 2, 905), t1, font=F_TITLE, fill=(248, 253, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0, 210))
            t2 = "by Apex Abhi  ·  Fabric"
            d.text(((W - d.textlength(t2, font=F_MED)) / 2, 1004), t2, font=F_MED, fill=(85, 248, 255, 255))
            t3 = "MC 1.21.8 – 1.21.11  &  26.1 – 26.4.1"
            d.text(((W - d.textlength(t3, font=F_SMALL)) / 2, 1076), t3, font=F_SMALL, fill=(210, 232, 248, 255))

            btn = Image.new("RGBA", (810, 114), (0, 0, 0, 0))
            bd = ImageDraw.Draw(btn)
            bd.rounded_rectangle([0, 0, 809, 113], radius=57, fill=(242, 112, 34, 255), outline=(255, 224, 165, 255), width=5)
            ct = "DOWNLOAD ON CURSEFORGE"
            bd.text(((810 - bd.textlength(ct, font=F_MED)) / 2, 34), ct, font=F_MED, fill=(255, 255, 255, 255))
            su = ((t - S5_T) * 0.72) % 1.35
            if su <= 1.0:
                btn = apply_shimmer_band(btn, su, (255, 250, 220))
            im.paste(btn, (135, 1170), btn)

            draw_kinetic_caption(d, "v5_s5", t - S5_T, sc["v5_s5"]["voice_dur"], y_center=1395)
            pid = "Zero Mixins · Auto-Pickup · CF ID: 1927636"
            d.text(((W - d.textlength(pid, font=F_HUD)) / 2, 1524), pid, font=F_HUD, fill=(182, 208, 232, 255))

            d.rectangle([0, H - 10, W, H], fill=(15, 20, 30, 190))
            d.rectangle([0, H - 10, int(W * prog), H], fill=(55, 248, 210, 255))

        rgb = im.convert("RGB")
        if fidx == 0:
            first_frame_rgb = rgb.copy()
        elif TOTAL_DUR - t <= loop_fade_dur and first_frame_rgb is not None:
            # Seamless loop cross-fade back into frame 0!
            alpha_loop = max(0.0, min(1.0, 1.0 - (TOTAL_DUR - t) / loop_fade_dur))
            rgb = Image.blend(rgb, first_frame_rgb, alpha_loop * 0.85)

        if fidx in qa_idx:
            qa_imgs[qa_idx[fidx]] = rgb.copy()
        ff.stdin.write(rgb.tobytes())

    ff.stdin.close()
    rc = ff.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg failed rc={rc}")

    order = ["s1_cave", "s2_glitch_hit", "s2_burst", "s3_forest", "s4_guard", "s5_cta"]
    sheet = Image.new("RGB", (320 * len(order), 569))
    for i, k in enumerate(order):
        if k in qa_imgs:
            sheet.paste(qa_imgs[k].resize((320, 569), Image.Resampling.LANCZOS), (i * 320, 0))
    sheet.save(args.qa, "JPEG", quality=92)

    mb = args.out.stat().st_size / (1024 * 1024)
    print(f"DONE v5 FINAL: {args.out} ({mb:.2f} MB, {TOTAL_DUR:.2f}s, {total_frames} frames in {time.time()-t0:.1f}s)")
    print(f"QA SHEET: {args.qa}")


if __name__ == "__main__":
    main()
