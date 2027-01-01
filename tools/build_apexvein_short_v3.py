#!/usr/bin/env python3
"""ApexVein v3 — Cinematic RTX-Shader Minecraft-Style Short (1080x1920 @ 30 FPS).
Combines 4 hyper-detailed 9:16 RTX/BSL-shader voxel plates with:
  - Smooth Ken Burns camera push-in, gentle walking sway & hitstop impact shake
  - Dynamic cyan/emerald flash crossfades synced to beat & voiceover
  - Live rising lava embers, pulsing cyan/golden bloom, shockwave rings & shards
  - Auto-pickup glowing diamonds & oak logs arcing straight into Minecraft Hotbar
  - Shaded 16x16 enchanted Diamond Pickaxe & Netherite Axe viewmodels with shimmer sweep
  - Authentic MC Hearts, Hunger, XP Bar (Lv 14 -> 17), Hotbar & Action-Bar Combo
  - Zero crosshair on Durability Guard card & End-Card
  - Reuses synced Hinglish voiceover + rising amethyst chime wave SFX (mixed_audio.wav)
"""
import math
import random
import subprocess
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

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
ICON_PATH = ROOT / "apexvein-dist" / "apexvein_icon_512.png"
MIXED_WAV = WORK / "mixed_audio.wav"
OUT_MP4 = WORK / "ApexVein_RTX_Cinematic_Short_1080x1920.mp4"
QA_PATH = WORK / "apexvein_v3_qa.jpg"

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

F_TITLE = ImageFont.truetype(FONT_BOLD, 70)
F_MED = ImageFont.truetype(FONT_BOLD, 40)
F_CAP = ImageFont.truetype(FONT_BOLD, 43)
F_BADGE = ImageFont.truetype(FONT_BOLD, 28)
F_HUD = ImageFont.truetype(FONT_MONO, 29)
F_SLOT = ImageFont.truetype(FONT_MONO, 26)
F_SMALL = ImageFont.truetype(FONT_BOLD, 28)
F_XP = ImageFont.truetype(FONT_MONO, 27)

# Exact synced voiceover segment timings (matches shorts/apexvein/mixed_audio.wav)
S_DURS = {"s1": 7.09, "s2": 9.30, "s3": 7.11, "s4": 5.91, "s5": 8.07}
S1_T = 0.0
S2_T = S1_T + S_DURS["s1"]
S3_T = S2_T + S_DURS["s2"]
S4_T = S3_T + S_DURS["s3"]
S5_T = S4_T + S_DURS["s4"]
TOTAL_DUR = S5_T + S_DURS["s5"]

S2_HIT = S2_T + 0.95
DIAMOND_TIMES = [S2_HIT + i * 0.20 for i in range(16)]
S3_HIT = S3_T + 0.85
TREE_TIMES = [S3_HIT + i * 0.085 for i in range(28)]
SAPLING_T = S3_T + 3.40
GUARD_T = S4_T + 1.85

RNG = random.Random(2027)


def load_plate(path, overscan=1.22):
    """Load vertical 9:16 plate overscaled so zoom/pan/shake never shows black edges."""
    im = Image.open(path).convert("RGB")
    tw, th = int(W * overscan), int(H * overscan)
    # Center-crop keeping aspect ratio
    sw, sh = im.size
    target_ar = tw / th
    cur_ar = sw / sh
    if cur_ar > target_ar:
        nw = int(sh * target_ar)
        x0 = (sw - nw) // 2
        im = im.crop((x0, 0, x0 + nw, sh))
    else:
        nh = int(sw / target_ar)
        y0 = (sh - nh) // 2
        im = im.crop((0, y0, sw, y0 + nh))
    im = im.resize((tw, th), Image.Resampling.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.06)
    im = ImageEnhance.Color(im).enhance(1.10)
    return im


def sample_camera(plate, zoom=1.0, pan_x=0.0, pan_y=0.0):
    """Fast smooth Ken Burns crop from overscaled plate -> 1080x1920 RGBA."""
    pw, ph = plate.size
    cw = max(200, min(pw, int(W / zoom)))
    ch = max(200, min(ph, int(H / zoom)))
    cx = pw * 0.5 + pan_x
    cy = ph * 0.5 + pan_y
    x0 = max(0, min(pw - cw, int(cx - cw * 0.5)))
    y0 = max(0, min(ph - ch, int(cy - ch * 0.5)))
    return plate.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.Resampling.BILINEAR).convert("RGBA")


def make_tool_16(kind="dia_pick", size=540):
    """Crisp shaded 16x16 Minecraft-style tool with metallic highlight & enchant aura."""
    if kind in ("dia_pick", "neth_pick"):
        grid = [
            ".......HHHHH....",
            "......HBBBBBH...",
            ".....HBBWWWBBH..",
            "....HBBWWSSBBBH.",
            ".........SSB.BBH",
            "........SS...BBH",
            ".......SS....BH.",
            "......SS.....H..",
            ".....SS.........",
            "....SS..........",
            "...SS...........",
            "..SS............",
            ".SS.............",
            "SS..............",
            "S...............",
            "................",
        ]
    else:
        grid = [
            "......HHHHH.....",
            ".....HBBBBHH....",
            "....HBBWWBBBH...",
            "...HBBWWBBBBH...",
            "...HBBBBBBSHH...",
            "....HBBBBBSH....",
            ".....HHHSS......",
            ".......SS.......",
            "......SS........",
            ".....SS.........",
            "....SS..........",
            "...SS...........",
            "..SS............",
            ".SS.............",
            "SS..............",
            "................",
        ]

    if kind == "dia_pick":
        pal = {"H": (12, 86, 108, 255), "B": (38, 232, 248, 255), "W": (210, 255, 255, 255), "S": (124, 84, 44, 255)}
        glow = (55, 248, 255)
    elif kind == "neth_pick":
        pal = {"H": (30, 22, 36, 255), "B": (92, 74, 98, 255), "W": (182, 148, 206, 255), "S": (108, 72, 40, 255)}
        glow = (175, 115, 255)
    else:
        pal = {"H": (28, 22, 36, 255), "B": (110, 86, 122, 255), "W": (210, 170, 238, 255), "S": (118, 80, 44, 255)}
        glow = (190, 125, 255)

    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = im.load()
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch in pal:
                px[x, y] = pal[ch]
    big = im.resize((size, size), Image.NEAREST)
    # Soft outer enchanted glow aura
    alpha = big.split()[3]
    halo = Image.new("RGBA", (size, size), (*glow, 0))
    halo.putalpha(alpha.filter(ImageFilter.GaussianBlur(radius=14)))
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out = Image.alpha_composite(out, halo)
    out = Image.alpha_composite(out, big)
    return out


def make_diamond_item(size=58):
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
    pal = {"c": (16, 118, 142, 255), "w": (210, 255, 255, 255), "b": (38, 232, 248, 255), "B": (115, 255, 255, 255)}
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


def make_heart(size=34):
    grid = [".rr.rr.", "rWrrRrr", "rrrrrrr", "rrrrrrr", ".rrrrr.", "..rrr..", "...r..."]
    pal = {"r": (232, 28, 38, 255), "R": (168, 12, 24, 255), "W": (255, 200, 205, 255)}
    im = Image.new("RGBA", (7, 7), (0, 0, 0, 0))
    px = im.load()
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch in pal:
                px[x, y] = pal[ch]
    return im.resize((size, size), Image.NEAREST)


def make_hunger(size=34):
    grid = ["..bbb..", ".bBBBb.", ".bBWBb.", "..bbbs.", "....ss.", "...sS..", "..ss..."]
    pal = {"b": (128, 64, 22, 255), "B": (200, 114, 46, 255), "W": (240, 174, 96, 255), "s": (228, 218, 198, 255), "S": (165, 155, 140, 255)}
    im = Image.new("RGBA", (7, 7), (0, 0, 0, 0))
    px = im.load()
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch in pal:
                px[x, y] = pal[ch]
    return im.resize((size, size), Image.NEAREST)


def draw_top_pill(d, text, accent=(0, 242, 255)):
    tw = d.textlength(text, font=F_BADGE)
    pw = int(tw + 66)
    x0 = (W - pw) // 2
    y0 = 96
    d.rounded_rectangle([x0, y0, x0 + pw, y0 + 60], radius=30, fill=(8, 12, 22, 222), outline=(*accent, 240), width=3)
    d.ellipse([x0 + 22, y0 + 22, x0 + 38, y0 + 38], fill=(*accent, 255))
    d.text((x0 + 48, y0 + 13), text, font=F_BADGE, fill=(246, 252, 255, 255))


def draw_caption(d, l1, l2="", accent=(0, 245, 255)):
    cy = 1318
    lines = [l1] + ([l2] if l2 else [])
    mw = max(d.textlength(ln, font=F_CAP) for ln in lines)
    bh = 62 * len(lines) + 28
    x0 = int((W - mw) / 2 - 36)
    x1 = int((W + mw) / 2 + 36)
    d.rounded_rectangle([x0, cy - 14, x1, cy + bh - 14], radius=24, fill=(6, 10, 18, 212), outline=(*accent, 210), width=3)
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=F_CAP)
        tx, ty = (W - tw) / 2, cy + i * 60
        d.text((tx + 3, ty + 3), ln, font=F_CAP, fill=(0, 0, 0, 230))
        d.text((tx, ty), ln, font=F_CAP, fill=(255, 255, 255, 255) if i == 0 else (*accent, 255))


def draw_mc_hud(im, d, dia_cnt, log_cnt, xp_lvl, xp_frac, active_slot, heart, hunger, dia_spr, log_spr, action_text, accent, show_crosshair=True):
    if show_crosshair:
        cx, cy = W // 2, H // 2 - 40
        d.rectangle([cx - 24, cy - 4, cx + 24, cy + 4], fill=(0, 0, 0, 110))
        d.rectangle([cx - 4, cy - 24, cx + 4, cy + 24], fill=(0, 0, 0, 110))
        d.rectangle([cx - 21, cy - 2, cx + 21, cy + 2], fill=(255, 255, 255, 230))
        d.rectangle([cx - 2, cy - 21, cx + 2, cy + 21], fill=(255, 255, 255, 230))

    # Action bar above hearts
    tw = d.textlength(action_text, font=F_HUD)
    x0 = int((W - tw) / 2 - 28)
    x1 = int((W + tw) / 2 + 28)
    d.rounded_rectangle([x0, 1522, x1, 1578], radius=14, fill=(8, 12, 18, 215), outline=(*accent, 195), width=2)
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

    # XP bar
    d.rectangle([hx0, hy0 - 30, hx0 + total_w, hy0 - 14], fill=(14, 20, 14, 225), outline=(0, 0, 0, 230), width=2)
    fw = max(4, int((total_w - 4) * xp_frac))
    d.rectangle([hx0 + 2, hy0 - 28, hx0 + 2 + fw, hy0 - 16], fill=(128, 255, 62, 255))
    lv_s = str(xp_lvl)
    lvw = d.textlength(lv_s, font=F_XP)
    d.text(((W - lvw) / 2 + 2, hy0 - 56), lv_s, font=F_XP, fill=(0, 0, 0, 255))
    d.text(((W - lvw) / 2, hy0 - 58), lv_s, font=F_XP, fill=(138, 255, 72, 255))

    # Translucent Minecraft hotbar
    d.rounded_rectangle([hx0 - 10, hy0 - 10, hx0 + total_w + 10, hy0 + sw + 10], radius=14, fill=(14, 16, 22, 218), outline=(128, 136, 156, 220), width=3)
    for i in range(slots):
        sx = hx0 + i * (sw + gap)
        sel = i == active_slot
        d.rounded_rectangle([sx, hy0, sx + sw, hy0 + sw], radius=8,
                            fill=(62, 68, 84, 225) if sel else (28, 32, 42, 208),
                            outline=(248, 252, 255, 255) if sel else (82, 88, 106, 195),
                            width=4 if sel else 2)
        if i == 0 and dia_cnt > 0:
            im.paste(dia_spr, (sx + 19, hy0 + 16), dia_spr)
            s = str(dia_cnt)
            d.text((sx + sw - d.textlength(s, font=F_SLOT) - 9, hy0 + sw - 31), s, font=F_SLOT, fill=(255, 255, 255, 255))
        elif i == 1 and log_cnt > 0:
            im.paste(log_spr, (sx + 21, hy0 + 18), log_spr)
            s = str(log_cnt)
            d.text((sx + sw - d.textlength(s, font=F_SLOT) - 9, hy0 + sw - 31), s, font=F_SLOT, fill=(255, 255, 255, 255))


def vignette_overlay():
    """Smooth radial cinematic edge vignette for true shader film look."""
    v = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(v)
    for i in range(14):
        pad = i * 24
        a = max(0, int((14 - i) * 5.2))
        d.rectangle([pad, pad, W - pad, H - pad], outline=(4, 6, 14, a), width=26)
    return v.filter(ImageFilter.GaussianBlur(radius=14))


def main():
    t0 = time.time()
    print("Loading RTX-shader plates...")
    p_cave = load_plate(PLATES["cave"], 1.24)
    p_burst = load_plate(PLATES["burst"], 1.26)
    p_forest = load_plate(PLATES["forest"], 1.24)
    p_replant = load_plate(PLATES["replant"], 1.24)

    # Pre-blurred dark backdrops for Durability Guard & End-Card
    bg_guard = p_burst.crop((120, 200, 120 + W, 200 + H)).filter(ImageFilter.GaussianBlur(radius=10)).convert("RGBA")
    bg_guard = Image.alpha_composite(bg_guard, Image.new("RGBA", (W, H), (5, 9, 18, 152)))
    bg_cta = p_cave.crop((110, 200, 110 + W, 200 + H)).filter(ImageFilter.GaussianBlur(radius=12)).convert("RGBA")
    bg_cta = Image.alpha_composite(bg_cta, Image.new("RGBA", (W, H), (4, 8, 18, 172)))

    pick_dia = make_tool_16("dia_pick", 560)
    pick_neth_card = make_tool_16("neth_pick", 280)
    axe_neth = make_tool_16("neth_axe", 540)
    heart = make_heart(32)
    hunger = make_hunger(32)
    dia_spr = make_diamond_item(58)
    log_spr = make_log_item(54)
    vig = vignette_overlay()

    raw_icon = Image.open(ICON_PATH).convert("RGBA").resize((440, 440), Image.Resampling.LANCZOS)
    mask = Image.new("L", (440, 440), 0)
    ImageDraw.Draw(mask).ellipse([12, 12, 428, 428], fill=255)
    mod_icon = Image.new("RGBA", (440, 440), (0, 0, 0, 0))
    mod_icon.paste(raw_icon, (0, 0), mask)

    # Ambient embers / pollen dust motes
    embers = [(RNG.uniform(60, W - 60), RNG.uniform(0, H), RNG.uniform(90, 210), RNG.uniform(5, 13)) for _ in range(42)]
    motes = [(RNG.uniform(40, W - 40), RNG.uniform(0, H), RNG.uniform(28, 70), RNG.uniform(4, 10)) for _ in range(34)]

    total_frames = int(TOTAL_DUR * FPS)
    print(f"Rendering {total_frames} frames ({TOTAL_DUR:.2f}s @ {FPS}fps, 1080x1920 RTX cinematic)...")

    ff = subprocess.Popen(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "rawvideo", "-vcodec", "rawvideo",
            "-s", f"{W}x{H}", "-pix_fmt", "rgb24", "-r", str(FPS),
            "-i", "-",
            "-i", str(MIXED_WAV),
            "-c:v", "libx264", "-preset", "medium", "-crf", "22",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart",
            "-c:a", "aac", "-b:a", "128k",
            "-shortest",
            str(OUT_MP4),
        ],
        stdin=subprocess.PIPE,
    )

    qa_idx = {
        int((S1_T + 1.8) * FPS): "s1_cave",
        int((S2_HIT + 1.4) * FPS): "s2_burst",
        int((S3_T + 1.2) * FPS): "s3_forest",
        int((SAPLING_T + 1.1) * FPS): "s3_replant",
        int((GUARD_T + 1.8) * FPS): "s4_guard",
        int((S5_T + 1.2) * FPS): "s5_cta",
    }
    qa_imgs = {}

    for fidx in range(total_frames):
        t = fidx / FPS
        dia_cnt = sum(1 for dt_i in DIAMOND_TIMES if t >= dt_i + 0.30)
        log_cnt = min(16, sum(1 for tt in TREE_TIMES if t >= tt + 0.25))
        xp_total = 14.2 + dia_cnt * 0.22
        xp_lvl = int(xp_total)
        xp_frac = xp_total - xp_lvl

        # ---- SCENE 1: DRAMATIC RTX CAVE + DIAMOND VEIN HOOK ----
        if t < S2_T:
            u = t / S_DURS["s1"]
            zoom = 1.02 + u * 0.14
            pan_x = math.sin(t * 0.7) * 24
            pan_y = math.sin(t * 1.4) * 14 - u * 22
            im = sample_camera(p_cave, zoom, pan_x, pan_y)
            im = Image.alpha_composite(im, vig)
            d = ImageDraw.Draw(im)

            # Rising blazing molten lava embers!
            for ex, ey0, espd, esz in embers:
                ey = (ey0 - t * espd) % H
                ex_w = ex + math.sin(t * 2.5 + ey0 * 0.02) * 18
                if ey > 920:
                    a = int(220 * min(1.0, (ey - 920) / 380))
                    d.ellipse([ex_w - esz, ey - esz, ex_w + esz, ey + esz], fill=(255, 165, 50, a))

            # Subtle pulsing cyan glow over the diamond vein
            pulse = 0.5 + 0.5 * math.sin(t * 6.5)
            d.ellipse([360, 820, 740, 1200], outline=(80, 250, 255, int(65 * pulse)), width=6)

            # First-person Diamond Pickaxe gently breathing
            rot = 10 + math.sin(t * 2.6) * 3.5
            vm = pick_dia.rotate(rot, resample=Image.NEAREST, expand=True)
            im.paste(vm, (625, 1175 + int(math.sin(t * 4.2) * 14)), vm)

            draw_top_pill(d, "APEXVEIN v1.0.0  ·  FABRIC", (45, 245, 255))
            draw_caption(d, "1 DIAMOND TODO...", "POORI VEIN GAYAB!", (75, 250, 255))
            draw_mc_hud(im, d, 0, 0, 14, 0.2, 0, heart, hunger, dia_spr, log_spr, "Hold SHIFT + Break 1 Ore", (120, 242, 255))

        # ---- SCENE 2: RTX DIAMOND VEIN SHATTER + FLYING AUTO-PICKUP ----
        elif t < S3_T:
            local = t - S2_T
            u = local / S_DURS["s2"]
            # Impact camera shake synchronized to every chime pop!
            shx = shy = 0.0
            for dt_i in DIAMOND_TIMES:
                age = t - dt_i
                if 0 <= age < 0.10:
                    m = (1.0 - age / 0.10) * 18.0
                    shx += math.sin(fidx * 2.9) * m
                    shy += math.cos(fidx * 3.3) * m

            im = sample_camera(p_burst, 1.03 + u * 0.14, shx + math.sin(local * 0.8) * 16, shy - u * 18)
            im = Image.alpha_composite(im, vig)
            d = ImageDraw.Draw(im)

            # Rising lava embers + electric cyan sparks
            for ex, ey0, espd, esz in embers:
                ey = (ey0 - t * espd * 1.25) % H
                ex_w = ex + math.sin(t * 3.0 + ey0 * 0.02) * 24
                col = (95, 250, 255) if ey < 1180 else (255, 165, 50)
                d.ellipse([ex_w - esz, ey - esz, ex_w + esz, ey + esz], fill=(*col, 195))

            # Expanding shockwave rings + flying diamonds straight to hotbar Slot 1!
            for idx, dt_i in enumerate(DIAMOND_TIMES):
                age = t - dt_i
                if 0 <= age < 0.34:
                    k = age / 0.34
                    r = int(55 + 290 * k)
                    d.ellipse([540 - r, 890 - r, 540 + r, 890 + r], outline=(105, 252, 255, int(225 * (1 - k))), width=7)
                if 0 <= age < 0.40:
                    uu = age / 0.40
                    eu = uu * uu * (3 - 2 * uu)
                    rng = random.Random(50 + idx)
                    ox = 540 + rng.uniform(-160, 160)
                    oy = 880 + rng.uniform(-150, 150)
                    fx = ox + (245 - ox) * eu
                    fy = oy + (1735 - oy) * eu - math.sin(uu * math.pi) * 160
                    # Glowing cyan motion trail
                    pu = max(0, uu - 0.14)
                    peu = pu * pu * (3 - 2 * pu)
                    pfx = ox + (245 - ox) * peu
                    pfy = oy + (1735 - oy) * peu - math.sin(pu * math.pi) * 160
                    d.line([(pfx, pfy), (fx, fy)], fill=(80, 250, 255, 200), width=10)
                    im.paste(dia_spr, (int(fx - 29), int(fy - 29)), dia_spr)

            # Fast swinging enchanted Diamond Pickaxe
            swing = math.sin(local * 18.0) if t < DIAMOND_TIMES[-1] + 0.5 else 0.0
            vm = pick_dia.rotate(14 - swing * 32, resample=Image.NEAREST, expand=True)
            im.paste(vm, (605 - int(swing * 68), 1140 + int(abs(swing) * 52)), vm)

            # Cyan flash right on transition into explosion
            if local < 0.25:
                fa = int(205 * (1 - local / 0.25))
                im = Image.alpha_composite(im, Image.new("RGBA", (W, H), (140, 250, 255, fa)))
                d = ImageDraw.Draw(im)

            mined = sum(1 for dt_i in DIAMOND_TIMES if t >= dt_i)
            draw_top_pill(d, "APEXVEIN v1.0.0  ·  AUTO-PICKUP", (45, 245, 255))
            d.rounded_rectangle([62, 198, 300, 260], radius=14, fill=(8, 28, 38, 232), outline=(55, 248, 255, 255), width=4)
            d.text((88, 213), "SHIFT: ON", font=F_BADGE, fill=(120, 255, 255, 255))
            draw_caption(d, "LAVA SAFE AUTO-PICKUP", f"RISING CHIME WAVE! ({mined}/16)", (85, 255, 195))
            draw_mc_hud(im, d, dia_cnt, 0, xp_lvl, xp_frac, 0, heart, hunger, dia_spr, log_spr, f"ApexVein » {mined}x Diamond Vein | Auto-Pickup", (85, 255, 195))

        # ---- SCENE 3A & 3B: RTX SUNNY FOREST -> SAPLING AUTO-REPLANT ----
        elif t < S4_T:
            local = t - S3_T
            in_replant = t >= SAPLING_T
            if not in_replant:
                u = local / max(0.1, SAPLING_T - S3_T)
                shx = shy = 0.0
                for tt in TREE_TIMES:
                    age = t - tt
                    if 0 <= age < 0.08:
                        m = (1.0 - age / 0.08) * 12.0
                        shx += math.sin(fidx * 2.5) * m
                        shy += math.cos(fidx * 3.1) * m
                im = sample_camera(p_forest, 1.02 + u * 0.14, shx + math.sin(local) * 18, shy - u * 24)
            else:
                u = (t - SAPLING_T) / max(0.1, S4_T - SAPLING_T)
                im = sample_camera(p_replant, 1.03 + u * 0.12, math.sin(local * 0.9) * 16, 18 - u * 28)

            im = Image.alpha_composite(im, vig)
            d = ImageDraw.Draw(im)

            # Golden sunlit floating motes & drifting green leaves
            for mx, my0, mspd, msz in motes:
                my = (my0 + t * mspd) % H
                mx_w = mx + math.sin(t * 2.0 + my0 * 0.03) * 32
                col = (255, 244, 175) if not in_replant else (125, 255, 125)
                d.ellipse([mx_w - msz, my - msz, mx_w + msz, my + msz], fill=(*col, 170))

            # Flying oak logs into Slot 2 during chop
            if not in_replant:
                for idx, tt in enumerate(TREE_TIMES[:16]):
                    age = t - tt
                    if 0 <= age < 0.36:
                        uu = age / 0.36
                        eu = uu * uu * (3 - 2 * uu)
                        rng = random.Random(200 + idx)
                        ox = 540 + rng.uniform(-140, 140)
                        oy = 900 + rng.uniform(-220, 80)
                        fx = ox + (347 - ox) * eu
                        fy = oy + (1735 - oy) * eu - math.sin(uu * math.pi) * 130
                        im.paste(log_spr, (int(fx - 27), int(fy - 27)), log_spr)
            else:
                age = t - SAPLING_T
                if age < 0.35:
                    fa = int(215 * (1 - age / 0.35))
                    im = Image.alpha_composite(im, Image.new("RGBA", (W, H), (225, 255, 200, fa)))
                    d = ImageDraw.Draw(im)

            # Right-hand swinging Netherite Axe
            swing = math.sin(local * 16.0) if not in_replant else 0.0
            vm = axe_neth.rotate(12 - swing * 32, resample=Image.NEAREST, expand=True)
            im.paste(vm, (625 - int(swing * 60), 1165 + int(abs(swing) * 44)), vm)

            chopped = min(52, int(52 * min(1.0, local / max(0.1, SAPLING_T - S3_T))))
            draw_top_pill(d, "TREE CHOPPER + AUTO-REPLANT", (95, 248, 120))
            draw_caption(d, "1 AXE HIT = POORA PED!", "SAPLING AUTO-REPLANT!", (115, 255, 132))
            st = "Sapling Replanted!" if in_replant else "Chopping..."
            draw_mc_hud(im, d, dia_cnt, log_cnt, xp_lvl, xp_frac, 1, heart, hunger, dia_spr, log_spr, f"ApexVein » {chopped}/52 Oak Tree | {st}", (125, 255, 135))

        # ---- SCENE 4: BLURRED RTX CAVE + DURABILITY GUARD (NO CROSSHAIR!) ----
        elif t < S5_T:
            im = bg_guard.copy()
            d = ImageDraw.Draw(im)

            local = (t - S4_T) / max(0.1, S_DURS["s4"])
            drop_u = min(1.0, local / 0.40)
            dur_val = max(2, int(2031 - drop_u * 2029))
            locked = dur_val <= 2

            draw_top_pill(d, "SMART DURABILITY GUARD", (85, 255, 170) if locked else (255, 200, 75))
            border = (85, 255, 170, 255) if locked else (255, 105, 85, 255)
            d.rounded_rectangle([96, 485, 984, 1185], radius=38, fill=(10, 16, 28, 234), outline=border, width=6)
            im.paste(pick_neth_card, (W // 2 - 140, 540), pick_neth_card)

            lbl = "NETHERITE PICKAXE"
            d.text(((W - d.textlength(lbl, font=F_MED)) / 2, 838), lbl, font=F_MED, fill=(244, 250, 255, 255))

            bx0, by0, bx1, by1 = 180, 918, 900, 976
            d.rounded_rectangle([bx0, by0, bx1, by1], radius=18, fill=(24, 30, 44, 255), outline=(108, 124, 150, 255), width=3)
            frac = dur_val / 2031.0
            fill_w = max(20, int((bx1 - bx0 - 8) * frac))
            bcol = (70, 245, 130, 255) if frac > 0.35 else ((255, 205, 65, 255) if frac > 0.12 else (255, 72, 72, 255))
            d.rounded_rectangle([bx0 + 4, by0 + 4, bx0 + 4 + fill_w, by1 - 4], radius=13, fill=bcol)

            dt_txt = f"{dur_val} / 2031 DURABILITY"
            d.text(((W - d.textlength(dt_txt, font=F_HUD)) / 2, 1004), dt_txt, font=F_HUD, fill=(245, 250, 255, 255))
            if locked:
                bt = "PAUSED SAFELY AT 2 — TOOL SAVED! ✓"
                bw = d.textlength(bt, font=F_SMALL) + 64
                d.rounded_rectangle([(W - bw) / 2, 1072, (W + bw) / 2, 1136], radius=24, fill=(12, 56, 44, 248), outline=(85, 255, 170, 255), width=3)
                d.text(((W - d.textlength(bt, font=F_SMALL)) / 2, 1086), bt, font=F_SMALL, fill=(140, 255, 208, 255))

            draw_caption(d, "DURABILITY GUARD: ON", "TOOL KABHI TOOTEGA NAHI!", (255, 212, 82))
            draw_mc_hud(im, d, dia_cnt, log_cnt, xp_lvl, xp_frac, 0, heart, hunger, dia_spr, log_spr,
                        "ApexVein Paused » Low Durability (2 Left)" if locked else "Mining safely...",
                        (255, 212, 90) if locked else (120, 240, 255),
                        show_crosshair=False)

        # ---- SCENE 5: CINEMATIC RTX END-CARD ----
        else:
            im = bg_cta.copy()
            d = ImageDraw.Draw(im)
            local = min(1.0, (t - S5_T) / 0.45)
            zoom = 0.86 + 0.14 * math.sin(local * math.pi * 0.5)
            pulse = 1.0 + 0.025 * math.sin((t - S5_T) * 6.0)
            sz = int(440 * zoom * pulse)
            ico = mod_icon.resize((sz, sz), Image.Resampling.LANCZOS)

            gr = int(288 * zoom * pulse)
            d.ellipse([W // 2 - gr, 640 - gr, W // 2 + gr, 640 + gr], outline=(45, 245, 255, 155), width=8)
            d.ellipse([W // 2 - gr + 26, 640 - gr + 26, W // 2 + gr - 26, 640 + gr - 26], fill=(12, 48, 66, 130))
            im.paste(ico, (W // 2 - sz // 2, 640 - sz // 2), ico)

            t1 = "APEXVEIN"
            d.text(((W - d.textlength(t1, font=F_TITLE)) / 2, 922), t1, font=F_TITLE, fill=(248, 253, 255, 255))
            t2 = "by Apex Abhi  ·  Fabric"
            d.text(((W - d.textlength(t2, font=F_MED)) / 2, 1022), t2, font=F_MED, fill=(85, 248, 255, 255))
            t3 = "MC 1.21.8 – 1.21.11  &  26.1 – 26.4.1"
            d.text(((W - d.textlength(t3, font=F_SMALL)) / 2, 1094), t3, font=F_SMALL, fill=(210, 232, 248, 255))

            d.rounded_rectangle([135, 1192, 945, 1306], radius=57, fill=(240, 110, 35, 255), outline=(255, 224, 165, 255), width=5)
            ct = "DOWNLOAD ON CURSEFORGE"
            d.text(((W - d.textlength(ct, font=F_MED)) / 2, 1226), ct, font=F_MED, fill=(255, 255, 255, 255))

            tags = "Zero Mixins  ·  Auto-Pickup  ·  Press V"
            d.text(((W - d.textlength(tags, font=F_SMALL)) / 2, 1358), tags, font=F_SMALL, fill=(145, 255, 200, 255))
            pid = "Project ID: 1927636"
            d.text(((W - d.textlength(pid, font=F_HUD)) / 2, 1434), pid, font=F_HUD, fill=(182, 208, 232, 255))

        rgb = im.convert("RGB")
        if fidx in qa_idx:
            qa_imgs[qa_idx[fidx]] = rgb.copy()
        ff.stdin.write(rgb.tobytes())

    ff.stdin.close()
    rc = ff.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg failed rc={rc}")

    order = ["s1_cave", "s2_burst", "s3_forest", "s3_replant", "s4_guard", "s5_cta"]
    sheet = Image.new("RGB", (320 * len(order), 569))
    for i, k in enumerate(order):
        if k in qa_imgs:
            sheet.paste(qa_imgs[k].resize((320, 569), Image.Resampling.LANCZOS), (i * 320, 0))
    sheet.save(QA_PATH, "JPEG", quality=92)

    mb = OUT_MP4.stat().st_size / (1024 * 1024)
    print(f"DONE v3: {OUT_MP4} ({mb:.2f} MB, {TOTAL_DUR:.2f}s, {total_frames} frames in {time.time()-t0:.1f}s)")
    print(f"QA SHEET: {QA_PATH}")


if __name__ == "__main__":
    main()
