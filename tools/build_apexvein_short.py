#!/usr/bin/env python3
"""Builds a crisp 1080x1920 Minecraft-style 3D isometric animated gameplay Short
for ApexVein v1.0.0 synced to Hinglish voiceover + synthesized amethyst chime SFX.
"""
import json
import math
import os
import random
import subprocess
import wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
FPS = 30
SR = 44100

ROOT = Path("/home/antigravity/hollow-chime")
WORK = ROOT / "shorts" / "apexvein"
ICON_PATH = ROOT / "apexvein-dist" / "apexvein_icon_512.png"
OUT_MP4 = WORK / "ApexVein_Animated_Short_1080x1920.mp4"

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

F_TITLE = ImageFont.truetype(FONT_BOLD, 66)
F_BIG = ImageFont.truetype(FONT_BOLD, 54)
F_MED = ImageFont.truetype(FONT_BOLD, 40)
F_CAP = ImageFont.truetype(FONT_BOLD, 44)
F_BADGE = ImageFont.truetype(FONT_BOLD, 30)
F_HUD = ImageFont.truetype(FONT_MONO, 30)
F_SLOT = ImageFont.truetype(FONT_MONO, 26)
F_SMALL = ImageFont.truetype(FONT_BOLD, 28)

RNG = random.Random(42)


# ---------------------------------------------------------------------------
# 1. Voiceover pacing (~33s punchy Shorts flow)
# ---------------------------------------------------------------------------
def prepare_voice_clips():
    keys = ["s1_hook", "s2_vein", "s3_tree", "s4_guard", "s5_cta"]
    timings = {}
    t_cur = 0.0
    for k in keys:
        raw = WORK / f"{k}_raw.mp3"
        out = WORK / f"{k}_fast.mp3"
        # Clean energetic 1.38x Shorts pace without pitch shift
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw),
             "-filter:a", "atempo=1.38,treble=g=2.5,highpass=f=90,volume=1.35",
             "-b:a", "128k", str(out)],
            check=True,
        )
        p = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", str(out)],
            capture_output=True, text=True, check=True,
        )
        dur = float(p.stdout.strip())
        # Add tiny dramatic breathing gap after each scene
        pad = 0.25 if k != "s5_cta" else 0.75
        timings[k] = {"start": t_cur, "voice_dur": dur, "dur": dur + pad, "path": str(out)}
        t_cur += dur + pad
    return timings, t_cur


# ---------------------------------------------------------------------------
# 2. Procedural 3D Isometric Minecraft Block Textures (Cached Sprites!)
# ---------------------------------------------------------------------------
def shade(rgb, f):
    return tuple(max(0, min(255, int(c * f))) for c in rgb)


def make_iso_cube(top_fn, left_fn, right_fn, size=104):
    """Render one crisp shaded isometric cube onto a transparent RGBA sprite."""
    # Draw onto a larger canvas for razor-sharp edges
    hw = size // 2
    hh = int(size * 0.28)
    side_h = int(size * 0.56)
    cw, ch = size + 4, hh * 2 + side_h + 4
    ox, oy = cw // 2, 2
    im = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # Vertices
    top = (ox, oy)
    right = (ox + hw, oy + hh)
    bottom = (ox, oy + hh * 2)
    left = (ox - hw, oy + hh)
    b_left = (ox - hw, oy + hh + side_h)
    b_mid = (ox, oy + hh * 2 + side_h)
    b_right = (ox + hw, oy + hh + side_h)

    # Helper to paint pixelated 8x8 grid onto an isometric quad
    N = 8
    def paint_quad(p0, pu, pv, color_fn, mult=1.0):
        for gy in range(N):
            for gx in range(N):
                u0, u1 = gx / N, (gx + 1) / N
                v0, v1 = gy / N, (gy + 1) / N
                def pt(u, v):
                    return (
                        p0[0] + (pu[0] - p0[0]) * u + (pv[0] - p0[0]) * v,
                        p0[1] + (pu[1] - p0[1]) * u + (pv[1] - p0[1]) * v,
                    )
                poly = [pt(u0, v0), pt(u1, v0), pt(u1, v1), pt(u0, v1)]
                c = color_fn(gx, gy)
                if len(c) == 3:
                    d.polygon(poly, fill=(*shade(c, mult), 255))
                else:
                    d.polygon(poly, fill=(*shade(c[:3], mult), c[3]))

    paint_quad(top, right, left, top_fn, 1.08)
    paint_quad(left, bottom, b_left, left_fn, 0.88)
    paint_quad(bottom, right, b_mid, right_fn, 0.68)

    # Subtle crisp silhouette lines so stacked cubes read super cleanly
    d.line([top, right, b_right, b_mid, b_left, left, top], fill=(10, 14, 22, 110), width=2)
    d.line([left, bottom, right], fill=(255, 255, 255, 45), width=2)
    d.line([bottom, b_mid], fill=(0, 0, 0, 75), width=2)
    return im, (ox, oy + hh)


def _hash(x, y, s=0):
    return ((x * 73856093) ^ (y * 19349663) ^ (s * 83492791)) & 255


def deepslate_px(x, y, s=1):
    n = (_hash(x, y, s) % 28) - 14
    stripe = 8 if (y % 3 == 0 and (x + y) % 4 < 2) else 0
    return (54 + n + stripe, 58 + n + stripe, 72 + n + stripe)


def diamond_ore_px(x, y, s=2):
    gems = {(1, 2), (2, 2), (2, 3), (5, 1), (6, 1), (5, 2), (3, 5), (4, 5), (4, 6), (1, 6)}
    if (x, y) in gems:
        return (130, 255, 255) if (x + y) % 2 == 0 else (30, 230, 248)
    if (x - 1, y) in gems or (x, y + 1) in gems:
        return (12, 130, 165)
    return deepslate_px(x, y, s)


def lava_px(x, y, phase=0):
    v = (_hash(x, y, 7 + phase) % 100)
    if v < 22:
        return (255, 238, 95)
    if v < 60:
        return (255, 128, 12)
    return (215, 45, 5)


def grass_top_px(x, y):
    n = (_hash(x, y, 11) % 24) - 12
    return (88 + n, 184 + n, 64 + n)


def grass_side_px(x, y):
    if y <= 1 or (y == 2 and _hash(x, y, 12) % 3 == 0):
        return grass_top_px(x, y)
    n = (_hash(x, y, 13) % 22) - 11
    return (130 + n, 88 + n, 52 + n)


def oak_top_px(x, y):
    ring = max(abs(x - 3.5), abs(y - 3.5))
    if ring > 3.2:
        return (96, 68, 40)
    if int(ring) % 2 == 0:
        return (176, 138, 86)
    return (152, 114, 68)


def oak_side_px(x, y):
    stripe = ((x * 17 + y * 5) % 24) - 12
    bark = -16 if x in (1, 4, 6) else 6
    return (108 + stripe + bark, 76 + stripe + bark, 46 + stripe + bark)


def leaf_px(x, y):
    n = (_hash(x, y, 19) % 30) - 15
    if _hash(x, y, 20) % 11 == 0:
        return (36, 98, 28)
    return (54 + n, 148 + n, 42 + n)


def make_diamond_item(size=52):
    grid = [
        "...cc...",
        "..cwwc..",
        ".cwbbwc.",
        "cwbBBbwc",
        "cwbBBbwc",
        ".cbbbb..",
        "..cbbc..",
        "...cc...",
    ]
    pal = {"c": (16, 120, 145, 255), "w": (190, 255, 255, 255), "b": (40, 232, 248, 255), "B": (95, 255, 255, 255)}
    im = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
    px = im.load()
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch in pal:
                px[x, y] = pal[ch]
    return im.resize((size, size), Image.NEAREST)


def make_pickaxe_sprite(size=240, netherite=False):
    grid = [
        ".....HHHHHH.",
        "....HBBBBBHH",
        "...HBWBBWWBH",
        "..HBB..SBBBH",
        ".......S.BBH",
        "......S...BH",
        ".....S....H.",
        "....S.......",
        "...S........",
        "..S.........",
        ".S..........",
        "W...........",
    ]
    if netherite:
        pal = {
            "H": (42, 34, 46, 255), "B": (88, 72, 92, 255), "W": (145, 118, 158, 255),
            "S": (108, 74, 42, 255),
        }
    else:
        pal = {
            "H": (18, 108, 128, 255), "B": (42, 232, 246, 255), "W": (190, 255, 255, 255),
            "S": (122, 84, 46, 255),
        }
    im = Image.new("RGBA", (12, 12), (0, 0, 0, 0))
    px = im.load()
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch in pal:
                px[x, y] = pal[ch]
    return im.resize((size, size), Image.NEAREST)


def make_axe_sprite(size=240):
    grid = [
        ".....HHH....",
        "....HBBBH...",
        "...HBBWWBH..",
        "...HBBBBBH..",
        "....HBBSH...",
        ".....HHS....",
        "......S.....",
        ".....S......",
        "....S.......",
        "...S........",
        "..S.........",
        ".S..........",
    ]
    pal = {
        "H": (36, 30, 42, 255), "B": (110, 86, 118, 255), "W": (190, 155, 215, 255),
        "S": (122, 84, 46, 255),
    }
    im = Image.new("RGBA", (12, 12), (0, 0, 0, 0))
    px = im.load()
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch in pal:
                px[x, y] = pal[ch]
    return im.resize((size, size), Image.NEAREST)


def make_sapling_sprite(size=108):
    grid = [
        "..gggg..",
        ".gGggGg.",
        "gGGggGGg",
        ".gGGGGg.",
        "..gBBg..",
        "...BB...",
        "...BB...",
        "..BBBB..",
    ]
    pal = {"g": (46, 150, 42, 255), "G": (108, 232, 74, 255), "B": (122, 84, 46, 255)}
    im = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
    px = im.load()
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch in pal:
                px[x, y] = pal[ch]
    return im.resize((size, size), Image.NEAREST)


def make_log_item(size=48):
    im = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
    px = im.load()
    for y in range(1, 7):
        for x in range(1, 7):
            px[x, y] = (*oak_side_px(x, y), 255) if y > 2 else (*oak_top_px(x, y), 255)
    return im.resize((size, size), Image.NEAREST)


# ---------------------------------------------------------------------------
# 3. Audio Synthesizer (Amethyst Chime Wave + Wood Thuds + Synth Pulse!)
# ---------------------------------------------------------------------------
def add_tone(buf, t_sec, freq, dur, vol=0.2, kind="chime"):
    s0 = int(t_sec * SR)
    n = int(dur * SR)
    if s0 >= len(buf) or n <= 0:
        return
    n = min(n, len(buf) - s0)
    t = np.arange(n, dtype=np.float32) / SR
    if kind == "chime":
        env = np.exp(-t * 8.5) * np.minimum(1.0, t / 0.005)
        w = 0.7 * np.sin(2 * np.pi * freq * t) + 0.3 * np.sin(2 * np.pi * freq * 2.0 * t)
    elif kind == "pop":
        f_env = freq * (1.0 + 0.9 * np.exp(-t * 35))
        env = np.exp(-t * 24)
        w = np.sin(2 * np.pi * np.cumsum(f_env) / SR)
    elif kind == "thud":
        f_env = freq * np.exp(-t * 18)
        env = np.exp(-t * 20)
        w = np.sin(2 * np.pi * np.cumsum(f_env) / SR) + 0.25 * np.random.default_rng(7).uniform(-1, 1, n).astype(np.float32) * np.exp(-t * 35)
    elif kind == "shield":
        env = np.exp(-t * 6.0)
        w = 0.5 * np.sin(2 * np.pi * freq * t) + 0.5 * np.sin(2 * np.pi * freq * 1.498 * t)
    else:
        env = np.exp(-t * 12)
        w = np.sin(2 * np.pi * freq * t)
    buf[s0:s0 + n] += (w * env * vol).astype(np.float32)


def build_sfx_wav(timings, total_dur, diamond_times, tree_times, sapling_t, guard_t, cta_t):
    n = int((total_dur + 0.5) * SR)
    buf = np.zeros(n, dtype=np.float32)

    # Subtle energetic bass pulse bed (keeps momentum high without distracting voice)
    bpm = 128
    beat = 60.0 / bpm
    scale = [55.0, 65.41, 73.42, 61.74]  # A1, C2, D2, B1
    b_idx = 0
    bt = 0.0
    while bt < total_dur:
        f = scale[(b_idx // 4) % len(scale)]
        add_tone(buf, bt, f, 0.26, vol=0.065, kind="thud")
        if b_idx % 2 == 1:
            add_tone(buf, bt, f * 4.0, 0.09, vol=0.018, kind="chime")
        bt += beat
        b_idx += 1

    # Scene 2: rising amethyst chime wave on every diamond ore break!
    for i, t in enumerate(diamond_times):
        pitch = 523.25 * (2.0 ** (i / 14.0))  # C5 climbing smoothly past C6!
        add_tone(buf, t, 145.0, 0.09, vol=0.14, kind="thud")
        add_tone(buf, t, pitch, 0.36, vol=0.20, kind="chime")

    # XP ding when vein completes
    if diamond_times:
        add_tone(buf, diamond_times[-1] + 0.12, 1046.5, 0.28, vol=0.22, kind="chime")
        add_tone(buf, diamond_times[-1] + 0.22, 1318.5, 0.35, vol=0.20, kind="chime")

    # Scene 3: crisp wood chop thuds + rising leaf pops + sapling replant chime!
    for i, t in enumerate(tree_times):
        add_tone(buf, t, 115.0 + (i % 5) * 14.0, 0.08, vol=0.15, kind="thud")
        add_tone(buf, t, 420.0 + i * 28.0, 0.16, vol=0.075, kind="pop")
    add_tone(buf, sapling_t, 587.33, 0.25, vol=0.20, kind="pop")
    add_tone(buf, sapling_t + 0.08, 880.0, 0.35, vol=0.18, kind="chime")

    # Scene 4: metallic durability shield lock!
    add_tone(buf, guard_t, 440.0, 0.45, vol=0.22, kind="shield")
    add_tone(buf, guard_t + 0.06, 659.25, 0.45, vol=0.18, kind="chime")

    # Scene 5: punchy CTA chord
    add_tone(buf, cta_t, 65.41, 0.7, vol=0.16, kind="thud")
    add_tone(buf, cta_t, 523.25, 0.8, vol=0.14, kind="chime")
    add_tone(buf, cta_t + 0.04, 659.25, 0.8, vol=0.12, kind="chime")
    add_tone(buf, cta_t + 0.08, 783.99, 0.9, vol=0.12, kind="chime")

    buf = np.clip(buf, -0.95, 0.95)
    pcm = (buf * 32767.0).astype(np.int16)
    stereo = np.column_stack((pcm, pcm)).flatten()
    wav_path = WORK / "sfx_bed.wav"
    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(stereo.tobytes())
    return str(wav_path)


# ---------------------------------------------------------------------------
# 4. Shared UI Overlays (Top Pill, Action-Bar Combo, Hotbar, Bold Captions)
# ---------------------------------------------------------------------------
def draw_top_pill(d, label, accent=(0, 240, 255)):
    tw = d.textlength(label, font=F_BADGE)
    pw = int(tw + 66)
    x0 = (W - pw) // 2
    y0 = 104
    d.rounded_rectangle([x0, y0, x0 + pw, y0 + 62], radius=31, fill=(10, 16, 28, 225), outline=(*accent, 235), width=3)
    d.ellipse([x0 + 22, y0 + 23, x0 + 38, y0 + 39], fill=(*accent, 255))
    d.text((x0 + 48, y0 + 13), label, font=F_BADGE, fill=(240, 250, 255, 255))


def draw_caption(d, line1, line2="", accent=(0, 245, 255)):
    cy = 1355
    lines = [line1] + ([line2] if line2 else [])
    max_w = max(d.textlength(ln, font=F_CAP) for ln in lines)
    box_h = 66 * len(lines) + 26
    x0 = int((W - max_w) // 2 - 34)
    x1 = int((W + max_w) // 2 + 34)
    d.rounded_rectangle([x0, cy - 14, x1, cy + box_h - 14], radius=22, fill=(8, 12, 22, 220), outline=(*accent, 190), width=3)
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=F_CAP)
        tx = (W - tw) / 2
        ty = cy + i * 64
        d.text((tx + 3, ty + 3), ln, font=F_CAP, fill=(0, 0, 0, 220))
        d.text((tx, ty), ln, font=F_CAP, fill=(255, 255, 255, 255) if i == 0 else (*accent, 255))


def draw_action_bar(d, text, accent=(80, 255, 190)):
    tw = d.textlength(text, font=F_HUD)
    x0 = int((W - tw) // 2 - 26)
    x1 = int((W + tw) // 2 + 26)
    y0 = 1575
    d.rounded_rectangle([x0, y0, x1, y0 + 56], radius=14, fill=(10, 12, 18, 210), outline=(*accent, 160), width=2)
    d.text(((W - tw) / 2, y0 + 11), text, font=F_HUD, fill=(*accent, 255))


def draw_hotbar(im, d, diamond_count, log_count, diamond_icon, log_icon, active_slot=0):
    slots = 7
    sw = 92
    gap = 6
    total_w = slots * sw + (slots - 1) * gap
    x0 = (W - total_w) // 2
    y0 = 1658
    d.rounded_rectangle([x0 - 12, y0 - 12, x0 + total_w + 12, y0 + sw + 12], radius=16, fill=(18, 20, 26, 225), outline=(110, 120, 140, 200), width=3)
    for i in range(slots):
        sx = x0 + i * (sw + gap)
        sel = (i == active_slot)
        d.rounded_rectangle([sx, y0, sx + sw, y0 + sw], radius=10,
                            fill=(52, 58, 72, 230) if sel else (32, 36, 46, 220),
                            outline=(235, 245, 255, 255) if sel else (74, 80, 96, 190),
                            width=4 if sel else 2)
        if i == 0 and diamond_count > 0:
            im.paste(diamond_icon, (sx + 20, y0 + 16), diamond_icon)
            txt = str(diamond_count)
            d.text((sx + sw - d.textlength(txt, font=F_SLOT) - 9, y0 + sw - 31), txt, font=F_SLOT, fill=(255, 255, 255, 255))
        elif i == 1 and log_count > 0:
            im.paste(log_icon, (sx + 22, y0 + 18), log_icon)
            txt = str(log_count)
            d.text((sx + sw - d.textlength(txt, font=F_SLOT) - 9, y0 + sw - 31), txt, font=F_SLOT, fill=(255, 255, 255, 255))
    return (x0 + sw // 2, y0 + sw // 2), (x0 + sw + gap + sw // 2, y0 + sw // 2)


def iso_proj(gx, gy, gz, cx, cy, tile_w=104):
    hw = tile_w / 2.0
    hh = tile_w * 0.28
    vh = tile_w * 0.56
    sx = cx + (gx - gz) * hw
    sy = cy + (gx + gz) * hh - gy * vh
    return sx, sy


def main():
    timings, total_dur = prepare_voice_clips()
    print("Voice timings:", {k: round(v["dur"], 2) for k, v in timings.items()}, f"TOTAL={total_dur:.2f}s")

    s1 = timings["s1_hook"]
    s2 = timings["s2_vein"]
    s3 = timings["s3_tree"]
    s4 = timings["s4_guard"]
    s5 = timings["s5_cta"]

    # Build cached sprites
    cube_slate, slate_anc = make_iso_cube(lambda x, y: deepslate_px(x, y, 1), lambda x, y: deepslate_px(x, y, 2), lambda x, y: deepslate_px(x, y, 3), 108)
    cube_dia, dia_anc = make_iso_cube(diamond_ore_px, diamond_ore_px, diamond_ore_px, 108)
    cube_lava_a, lava_anc = make_iso_cube(lambda x, y: lava_px(x, y, 0), lambda x, y: lava_px(x, y, 1), lambda x, y: lava_px(x, y, 2), 108)
    cube_lava_b, _ = make_iso_cube(lambda x, y: lava_px(x, y, 3), lambda x, y: lava_px(x, y, 4), lambda x, y: lava_px(x, y, 5), 108)
    cube_grass, g_anc = make_iso_cube(grass_top_px, grass_side_px, grass_side_px, 98)
    cube_log, l_anc = make_iso_cube(oak_top_px, oak_side_px, oak_side_px, 98)
    cube_leaf, _ = make_iso_cube(leaf_px, leaf_px, leaf_px, 98)

    pick_dia = make_pickaxe_sprite(290, netherite=False)
    pick_neth = make_pickaxe_sprite(260, netherite=True)
    axe_neth = make_axe_sprite(285)
    sapling_spr = make_sapling_sprite(116)
    dia_item = make_diamond_item(52)
    log_item = make_log_item(48)
    mod_icon_raw = Image.open(ICON_PATH).convert("RGBA").resize((420, 420), Image.Resampling.LANCZOS)
    mask = Image.new("L", (420, 420), 0)
    ImageDraw.Draw(mask).ellipse([12, 12, 408, 408], fill=255)
    mod_icon = Image.new("RGBA", (420, 420), (0, 0, 0, 0))
    mod_icon.paste(mod_icon_raw, (0, 0), mask)

    # Precompute cave vein layout (16 connected glowing diamonds floating above lava!)
    diamond_coords = [
        (0, 1, 2), (1, 1, 2), (0, 2, 2), (1, 2, 2),
        (1, 2, 1), (2, 2, 1), (1, 3, 1), (2, 3, 1),
        (0, 3, 1), (2, 1, 1), (2, 2, 0), (1, 1, 0),
        (1, 2, 0), (0, 2, 0), (1, 3, 0), (0, 3, 0),
    ]
    # Cascade break times during Scene 2
    s2_hit = s2["start"] + 0.95
    diamond_times = [s2_hit + i * 0.20 for i in range(len(diamond_coords))]

    # Precompute tall 3D Oak Tree blocks (6 trunk logs + 18 lush leaves = 24 blocks!)
    tree_logs = [(0, y, 0) for y in range(1, 7)]
    tree_leaves = []
    for y in (4, 5):
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                if abs(dx) + abs(dz) <= 3 and not (dx == 0 and dz == 0 and y == 4):
                    tree_leaves.append((dx, y, dz))
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            if abs(dx) + abs(dz) <= 1:
                tree_leaves.append((dx, 6, dz))
    tree_leaves.append((0, 7, 0))
    all_tree = [("log", c) for c in tree_logs] + [("leaf", c) for c in tree_leaves]
    all_tree.sort(key=lambda it: (it[1][1], abs(it[1][0]) + abs(it[1][2])))

    s3_hit = s3["start"] + 0.85
    tree_times = [s3_hit + i * 0.065 for i in range(len(all_tree))]
    sapling_t = tree_times[-1] + 0.35
    guard_t = s4["start"] + 1.85
    cta_t = s5["start"]

    # Build SFX + subtle synth bed WAV
    sfx_wav = build_sfx_wav(timings, total_dur, diamond_times, tree_times, sapling_t, guard_t, cta_t)

    # Concatenate voiceover with exact padding using ffmpeg filter_complex
    voice_wav = WORK / "voice_full.wav"
    inputs = []
    fparts = []
    for idx, k in enumerate(["s1_hook", "s2_vein", "s3_tree", "s4_guard", "s5_cta"]):
        inputs += ["-i", timings[k]["path"]]
        pad_ms = int((timings[k]["dur"] - timings[k]["voice_dur"]) * 1000)
        fparts.append(f"[{idx}:a]apad=pad_dur={pad_ms/1000.0:.3f},aresample={SR}[v{idx}]")
    concat_in = "".join(f"[v{i}]" for i in range(5))
    fc = ";".join(fparts) + f";{concat_in}concat=n=5:v=0:a=1[aout]"
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", fc,
         "-map", "[aout]", "-ac", "2", "-ar", str(SR), str(voice_wav)],
        check=True,
    )

    # Mix voiceover + SFX cleanly
    mixed_wav = WORK / "mixed_audio.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error",
         "-i", str(voice_wav), "-i", sfx_wav,
         "-filter_complex", "[0:a]volume=1.18[v];[1:a]volume=0.82[s];[v][s]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[m]",
         "-map", "[m]", "-ac", "2", "-ar", str(SR), str(mixed_wav)],
        check=True,
    )

    # Static background canvases (fast!)
    cave_bg = Image.new("RGBA", (W, H), (11, 14, 24, 255))
    cd = ImageDraw.Draw(cave_bg)
    for y in range(H):
        t = y / H
        r = int(8 + 48 * max(0.0, t - 0.55) ** 1.4)
        g = int(12 + 18 * max(0.0, t - 0.65) ** 1.5)
        b = int(26 - 12 * t + 14 * (1 - t))
        cd.line([(0, y), (W, y)], fill=(max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b)), 255))

    sky_bg = Image.new("RGBA", (W, H), (88, 168, 245, 255))
    sd = ImageDraw.Draw(sky_bg)
    for y in range(H):
        t = y / H
        r = int(68 + 90 * t)
        g = int(148 + 75 * t)
        b = int(238 - 10 * t)
        sd.line([(0, y), (W, y)], fill=(r, g, b, 255))
    # Fluffy Minecraft-style blocky clouds
    for cx0, cy0, cw0, ch0 in [(80, 290, 240, 48), (640, 220, 290, 52), (380, 410, 200, 42)]:
        sd.rectangle([cx0, cy0, cx0 + cw0, cy0 + ch0], fill=(255, 255, 255, 195))

    cta_bg = Image.new("RGBA", (W, H), (9, 13, 24, 255))
    ctd = ImageDraw.Draw(cta_bg)
    for y in range(H):
        t = y / H
        ctd.line([(0, y), (W, y)], fill=(int(8 + 6 * t), int(14 + 28 * math.sin(t * math.pi)), int(28 + 38 * math.sin(t * math.pi)), 255))

    # Active particle & flying item state
    particles = []   # [x, y, vx, vy, life, max_life, size, color]
    flyers = []      # [sx, sy, tx, ty, t0, dur, kind]

    def spawn_burst(x, y, color, count=14):
        for _ in range(count):
            ang = RNG.uniform(0, math.pi * 2)
            spd = RNG.uniform(140, 420)
            particles.append([x, y, math.cos(ang) * spd, math.sin(ang) * spd - 120, 0.0, RNG.uniform(0.35, 0.65), RNG.randint(8, 16), color])

    total_frames = int(total_dur * FPS)
    # Pipe raw RGBA straight into ffmpeg (H.264, fast, crisp mobile compatibility)
    ff = subprocess.Popen(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "rawvideo", "-vcodec", "rawvideo",
            "-s", f"{W}x{H}", "-pix_fmt", "rgba", "-r", str(FPS),
            "-i", "-",
            "-i", str(mixed_wav),
            "-c:v", "libx264", "-preset", "medium", "-crf", "24",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart",
            "-c:a", "aac", "-b:a", "128k",
            "-shortest",
            str(OUT_MP4),
        ],
        stdin=subprocess.PIPE,
    )

    dia_triggered = [False] * len(diamond_coords)
    tree_triggered = [False] * len(all_tree)
    sapling_popped = False
    check_frames = {}

    for fidx in range(total_frames):
        t = fidx / FPS
        dt = 1.0 / FPS

        # Update particles
        alive = []
        for p in particles:
            p[4] += dt
            if p[4] < p[5]:
                p[0] += p[2] * dt
                p[1] += p[3] * dt
                p[3] += 620 * dt
                alive.append(p)
        particles = alive

        # Count collected items
        dia_count = sum(1 for dt_i in diamond_times if t >= dt_i + 0.35)
        log_count = sum(1 for idx, (kind, _) in enumerate(all_tree) if kind == "log" and t >= tree_times[idx] + 0.25)

        # ---- SCENE 1 & 2: CAVE DIAMOND VEIN + LAVA ----
        if t < s3["start"]:
            im = cave_bg.copy()
            d = ImageDraw.Draw(im)

            # Subtle camera shake right after each hit
            shake_x = shake_y = 0
            for dt_i in diamond_times:
                age = t - dt_i
                if 0 <= age < 0.09:
                    mag = (1.0 - age / 0.09) * 9.0
                    shake_x += math.sin(fidx * 2.1) * mag
                    shake_y += math.cos(fidx * 2.7) * mag

            cx, cy = W // 2 + int(shake_x), 930 + int(shake_y)
            lava_spr = cube_lava_a if int(t * 3) % 2 == 0 else cube_lava_b

            # Lava floor below vein (makes "Lava Safe Auto-Pickup!" unmistakable!)
            for gx in range(-2, 4):
                for gz in range(-2, 4):
                    px, py = iso_proj(gx, -1, gz, cx, cy, 108)
                    spr = lava_spr if (gx + gz) >= 1 else cube_slate
                    im.paste(spr, (int(px - slate_anc[0]), int(py - slate_anc[1])), spr)

            # Back deepslate wall
            for gx in range(-1, 3):
                for gy in range(0, 4):
                    px, py = iso_proj(gx, gy, -1, cx, cy, 108)
                    im.paste(cube_slate, (int(px - slate_anc[0]), int(py - slate_anc[1])), cube_slate)

            # Sort diamond vein painter's order (back -> front)
            sorted_d = sorted(enumerate(diamond_coords), key=lambda pair: (pair[1][0] + pair[1][2], pair[1][1]))
            for orig_idx, (gx, gy, gz) in sorted_d:
                if t >= diamond_times[orig_idx]:
                    if not dia_triggered[orig_idx]:
                        dia_triggered[orig_idx] = True
                        px, py = iso_proj(gx, gy, gz, cx, cy, 108)
                        spawn_burst(px, py, (60, 248, 255), count=14)
                        # Arc straight into hotbar slot 1!
                        flyers.append([px, py, 260, 1704, t, 0.36, "dia"])
                    continue
                px, py = iso_proj(gx, gy, gz, cx, cy, 108)
                im.paste(cube_dia, (int(px - dia_anc[0]), int(py - dia_anc[1])), cube_dia)
                # Subtle cyan glow pulse on front ore
                if orig_idx == 0 and t < s2_hit:
                    pulse = 0.5 + 0.5 * math.sin(t * 9.0)
                    r = int(58 + 14 * pulse)
                    d.ellipse([px - r, py - r, px + r, py + r], outline=(100, 255, 255, int(140 * pulse)), width=4)

            # Draw particles & shockwaves
            for dt_i in diamond_times:
                age = t - dt_i
                if 0 <= age < 0.32:
                    k = age / 0.32
                    # Approximate vein center wave ring
                    ring_r = int(28 + 180 * k)
                    a = int(200 * (1 - k))
                    d.ellipse([cx - ring_r, cy - 170 - ring_r, cx + ring_r, cy - 170 + ring_r], outline=(90, 250, 255, a), width=5)

            for p in particles:
                alpha = max(0, min(255, int(255 * (1 - p[4] / p[5]))))
                r = p[6]
                d.rectangle([p[0] - r // 2, p[1] - r // 2, p[0] + r // 2, p[1] + r // 2], fill=(*p[7], alpha))

            # Draw flying auto-pickup diamonds arcing straight to hotbar!
            new_flyers = []
            for fl in flyers:
                if fl[6] != "dia":
                    new_flyers.append(fl)
                    continue
                u = (t - fl[4]) / fl[5]
                if 0 <= u <= 1.0:
                    eu = u * u * (3 - 2 * u)
                    fx = fl[0] + (fl[2] - fl[0]) * eu
                    fy = fl[1] + (fl[3] - fl[1]) * eu - math.sin(u * math.pi) * 210
                    d.line([(fl[0] + (fl[2] - fl[0]) * max(0, eu - 0.14), fl[1] + (fl[3] - fl[1]) * max(0, eu - 0.14) - math.sin(max(0, u - 0.14) * math.pi) * 210), (fx, fy)], fill=(60, 245, 255, 190), width=6)
                    im.paste(dia_item, (int(fx - 26), int(fy - 26)), dia_item)
                    new_flyers.append(fl)
            flyers = new_flyers

            # Swinging Diamond Pickaxe directly hitting the vein!
            swing_ang = -12 + math.sin(t * 7.0) * 14
            if t >= s2["start"] and t < diamond_times[-1] + 0.5:
                swing_ang = -22 + math.sin((t - s2["start"]) * 18.0) * 28
            rot_pick = pick_dia.rotate(swing_ang, resample=Image.NEAREST, expand=True)
            im.paste(rot_pick, (545, 730), rot_pick)

            # SHIFT key pill badge during Scene 2
            if t >= s2["start"]:
                d.rounded_rectangle([64, 210, 305, 274], radius=16, fill=(10, 28, 38, 230), outline=(45, 245, 255, 255), width=4)
                d.text((92, 224), "SHIFT: ON", font=F_BADGE, fill=(110, 255, 255, 255))

            draw_top_pill(d, "APEXVEIN v1.0.0  ·  FABRIC", (40, 245, 255))
            if t < s2["start"]:
                draw_caption(d, "1 DIAMOND TODO...", "POORI VEIN GAYAB!", (70, 248, 255))
                draw_action_bar(d, "Hold SHIFT + Break 1 Ore", (120, 240, 255))
            else:
                mined = sum(1 for dt_i in diamond_times if t >= dt_i)
                draw_caption(d, "LAVA SAFE AUTO-PICKUP", f"RISING CHIME WAVE! ({mined}/16)", (80, 255, 195))
                draw_action_bar(d, f"ApexVein » {mined}x Diamond Vein | Auto-Pickup", (85, 255, 190))

            draw_hotbar(im, d, dia_count, log_count, dia_item, log_item, active_slot=0)

        # ---- SCENE 3: INSTANT TREE CHOPPER + AUTO-REPLANT ----
        elif t < s4["start"]:
            im = sky_bg.copy()
            d = ImageDraw.Draw(im)
            cx, cy = W // 2, 1080

            # Grass platform
            for gx in range(-2, 3):
                for gz in range(-2, 3):
                    px, py = iso_proj(gx, 0, gz, cx, cy, 98)
                    im.paste(cube_grass, (int(px - g_anc[0]), int(py - g_anc[1])), cube_grass)

            # Render remaining tree blocks in painter's order
            sorted_tree = sorted(enumerate(all_tree), key=lambda p: (p[1][1][0] + p[1][1][2], p[1][1][1]))
            for idx, (kind, (gx, gy, gz)) in sorted_tree:
                if t >= tree_times[idx]:
                    if not tree_triggered[idx]:
                        tree_triggered[idx] = True
                        px, py = iso_proj(gx, gy, gz, cx, cy, 98)
                        col = (182, 136, 76) if kind == "log" else (78, 204, 66)
                        spawn_burst(px, py, col, count=8)
                        if kind == "log":
                            flyers.append([px, py, 358, 1704, t, 0.32, "log"])
                    continue
                px, py = iso_proj(gx, gy, gz, cx, cy, 98)
                spr = cube_log if kind == "log" else cube_leaf
                im.paste(spr, (int(px - l_anc[0]), int(py - l_anc[1])), spr)

            # Auto-replanted Sapling popping up with sparkles!
            if t >= sapling_t:
                if not sapling_popped:
                    sapling_popped = True
                    px, py = iso_proj(0, 1, 0, cx, cy, 98)
                    spawn_burst(px, py, (110, 255, 110), count=22)
                age = min(1.0, (t - sapling_t) / 0.25)
                sc = max(0.2, math.sin(age * math.pi * 0.5) * 1.08)
                sw_s = int(sapling_spr.width * sc)
                sp_img = sapling_spr.resize((sw_s, sw_s), Image.NEAREST)
                px, py = iso_proj(0, 1, 0, cx, cy, 98)
                im.paste(sp_img, (int(px - sw_s // 2), int(py - sw_s // 2 - 12)), sp_img)

            # Particles
            for p in particles:
                alpha = max(0, min(255, int(255 * (1 - p[4] / p[5]))))
                r = p[6]
                d.rectangle([p[0] - r // 2, p[1] - r // 2, p[0] + r // 2, p[1] + r // 2], fill=(*p[7], alpha))

            # Flying logs
            new_flyers = []
            for fl in flyers:
                if fl[6] != "log":
                    new_flyers.append(fl)
                    continue
                u = (t - fl[4]) / fl[5]
                if 0 <= u <= 1.0:
                    eu = u * u * (3 - 2 * u)
                    fx = fl[0] + (fl[2] - fl[0]) * eu
                    fy = fl[1] + (fl[3] - fl[1]) * eu - math.sin(u * math.pi) * 160
                    im.paste(log_item, (int(fx - 24), int(fy - 24)), log_item)
                    new_flyers.append(fl)
            flyers = new_flyers

            # Swinging Netherite Axe striking tree trunk!
            swing = -20 + math.sin((t - s3["start"]) * 14.0) * 26 if t < tree_times[-1] + 0.3 else -10
            rot_axe = axe_neth.rotate(swing, resample=Image.NEAREST, expand=True)
            im.paste(rot_axe, (545, 795), rot_axe)

            chopped = sum(1 for i, (k, _) in enumerate(all_tree) if t >= tree_times[i])
            total_tree = len(all_tree)
            draw_top_pill(d, "TREE CHOPPER + AUTO-REPLANT", (85, 235, 110))
            draw_caption(d, "1 AXE HIT = POORA PED!", "SAPLING AUTO-REPLANT!", (110, 255, 130))
            status = "Sapling Replanted!" if t >= sapling_t else "Chopping..."
            draw_action_bar(d, f"ApexVein » {chopped}/{total_tree} Oak Tree | {status}", (120, 255, 135))
            draw_hotbar(im, d, dia_count, log_count, dia_item, log_item, active_slot=1)

        # ---- SCENE 4: SMART DURABILITY GUARD ----
        elif t < s5["start"]:
            im = cave_bg.copy()
            d = ImageDraw.Draw(im)

            local = (t - s4["start"]) / max(0.1, s4["dur"])
            drop_u = min(1.0, local / 0.55)
            dur_val = max(2, int(2031 - drop_u * 2029))
            locked = dur_val <= 2

            draw_top_pill(d, "SMART DURABILITY GUARD", (255, 195, 70) if not locked else (85, 255, 170))

            # Center glass card
            card = [110, 510, 970, 1170]
            border = (85, 255, 170, 255) if locked else (255, 110, 90, 255)
            d.rounded_rectangle(card, radius=36, fill=(14, 20, 34, 238), outline=border, width=6)

            im.paste(pick_neth, (W // 2 - 130, 575), pick_neth)
            lbl = "NETHERITE PICKAXE"
            d.text(((W - d.textlength(lbl, font=F_MED)) / 2, 855), lbl, font=F_MED, fill=(235, 245, 255, 255))

            # Durability bar
            bx0, by0, bx1, by1 = 190, 935, 890, 988
            d.rounded_rectangle([bx0, by0, bx1, by1], radius=16, fill=(26, 32, 46, 255), outline=(95, 110, 135, 255), width=3)
            frac = dur_val / 2031.0
            fill_w = max(18, int((bx1 - bx0 - 8) * frac))
            bar_col = (70, 245, 130, 255) if frac > 0.35 else ((255, 205, 65, 255) if frac > 0.12 else (255, 75, 75, 255))
            d.rounded_rectangle([bx0 + 4, by0 + 4, bx0 + 4 + fill_w, by1 - 4], radius=12, fill=bar_col)

            dt_txt = f"{dur_val} / 2031 DURABILITY"
            d.text(((W - d.textlength(dt_txt, font=F_HUD)) / 2, 1015), dt_txt, font=F_HUD, fill=(240, 245, 255, 255))

            if locked:
                badge_txt = "PAUSED SAFELY AT 2 — TOOL SAVED! ✓"
                bw = d.textlength(badge_txt, font=F_SMALL) + 60
                d.rounded_rectangle([(W - bw) / 2, 1078, (W + bw) / 2, 1138], radius=22, fill=(14, 52, 42, 245), outline=(85, 255, 170, 255), width=3)
                d.text(((W - d.textlength(badge_txt, font=F_SMALL)) / 2, 1091), badge_txt, font=F_SMALL, fill=(130, 255, 200, 255))

            draw_caption(d, "DURABILITY GUARD: ON", "TOOL KABHI TOOTEGA NAHI! ", (255, 210, 80))
            draw_action_bar(d, "ApexVein Paused » Low Durability (2 Left)" if locked else "Mining safely...", (255, 210, 90) if locked else (120, 240, 255))
            draw_hotbar(im, d, dia_count, log_count, dia_item, log_item, active_slot=0)

        # ---- SCENE 5: BRANDED CURSEFORGE END-CARD ----
        else:
            im = cta_bg.copy()
            d = ImageDraw.Draw(im)
            local = min(1.0, (t - s5["start"]) / 0.45)
            zoom = 0.85 + 0.15 * math.sin(local * math.pi * 0.5)
            pulse = 1.0 + 0.025 * math.sin((t - s5["start"]) * 6.0)
            sz = int(430 * zoom * pulse)
            ico = mod_icon.resize((sz, sz), Image.Resampling.LANCZOS)

            # Radial cyan glow behind shield icon
            glow_r = int(285 * zoom * pulse)
            d.ellipse([W // 2 - glow_r, 640 - glow_r, W // 2 + glow_r, 640 + glow_r], outline=(40, 240, 255, 110), width=8)
            d.ellipse([W // 2 - glow_r + 30, 640 - glow_r + 30, W // 2 + glow_r - 30, 640 + glow_r - 30], fill=(15, 58, 72, 120))
            im.paste(ico, (W // 2 - sz // 2, 640 - sz // 2), ico)

            t1 = "APEXVEIN"
            d.text(((W - d.textlength(t1, font=F_TITLE)) / 2, 925), t1, font=F_TITLE, fill=(245, 252, 255, 255))
            t2 = "by Apex Abhi  ·  Fabric"
            d.text(((W - d.textlength(t2, font=F_MED)) / 2, 1020), t2, font=F_MED, fill=(85, 245, 255, 255))
            t3 = "MC 1.21.8 – 1.21.11  &  26.1 – 26.4.1"
            d.text(((W - d.textlength(t3, font=F_SMALL)) / 2, 1090), t3, font=F_SMALL, fill=(195, 220, 240, 255))

            # Glowing CTA pill
            d.rounded_rectangle([140, 1190, 940, 1300], radius=55, fill=(240, 110, 35, 255), outline=(255, 215, 150, 255), width=5)
            cta_txt = "DOWNLOAD ON CURSEFORGE"
            d.text(((W - d.textlength(cta_txt, font=F_MED)) / 2, 1222), cta_txt, font=F_MED, fill=(255, 255, 255, 255))

            tags = "Zero Mixins  ·  Auto-Pickup  ·  Press V"
            d.text(((W - d.textlength(tags, font=F_SMALL)) / 2, 1350), tags, font=F_SMALL, fill=(155, 250, 200, 255))

            pid = "Project ID: 1927636"
            d.text(((W - d.textlength(pid, font=F_HUD)) / 2, 1430), pid, font=F_HUD, fill=(160, 185, 215, 255))

        # Capture 6 sample QA frames across key scenes
        if fidx == int((s1["start"] + 1.5) * FPS):
            check_frames["s1_cave"] = im.convert("RGB")
        elif fidx == int((s2_hit + 1.3) * FPS):
            check_frames["s2_vein"] = im.convert("RGB")
        elif fidx == int((s3["start"] + 0.5) * FPS):
            check_frames["s3_fulltree"] = im.convert("RGB")
        elif fidx == int((sapling_t + 0.3) * FPS):
            check_frames["s3_replant"] = im.convert("RGB")
        elif fidx == int((guard_t + 2.2) * FPS):
            check_frames["s4_guard"] = im.convert("RGB")
        elif fidx == int((cta_t + 1.0) * FPS):
            check_frames["s5_cta"] = im.convert("RGB")

        ff.stdin.write(im.tobytes())

    ff.stdin.close()
    rc = ff.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg exited with code {rc}")

    # Save horizontal 6-panel QA contact sheet for visual verification
    order = ["s1_cave", "s2_vein", "s3_fulltree", "s3_replant", "s4_guard", "s5_cta"]
    sheet = Image.new("RGB", (320 * len(order), 569))
    for i, k in enumerate(order):
        if k in check_frames:
            sheet.paste(check_frames[k].resize((320, 569), Image.Resampling.LANCZOS), (i * 320, 0))
    qa_path = WORK / "apexvein_short_qa.jpg"
    sheet.save(qa_path, "JPEG", quality=88)

    size_mb = OUT_MP4.stat().st_size / (1024 * 1024)
    print(f"RENDERED OK: {OUT_MP4} ({size_mb:.2f} MB, {total_dur:.2f}s, {total_frames} frames)")
    print(f"QA SHEET: {qa_path}")


if __name__ == "__main__":
    main()
