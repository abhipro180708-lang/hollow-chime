#!/usr/bin/env python3
"""ApexVein v4 — Ultra-Cool Real-Time 3D-Tool RTX Cinematic Short (1080x1920 @ 30 FPS).
Upgrades v3 with:
  - True 3D-rendered enchanted Diamond Pickaxe, Netherite Battle Axe & Netherite Pickaxe
  - Ghosted motion-blur swing trail + diagonal energy slash arcs + blade-tip sparks
  - Dynamic camera Dutch roll tilt & zoom punch synced to every amethyst chime hit
  - Radial speedlines during diamond shatter explosion
  - Floating '+1 DIAMOND', '+5 XP', 'COMBO x16!', '+1 LOG', 'REPLANTED!' loot popups
  - Glowing XP orbs arcing smoothly straight into the live XP bar
  - Sweeping shimmer glint across the Durability Guard Netherite Pickaxe & CTA button
  - Sleek bottom retention progress bar across full Short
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
TOOL_DIA_PATH = WORK / "tool_pick_dia_3d.png"
TOOL_AXE_PATH = WORK / "tool_axe_neth_3d.png"
TOOL_NETH_PATH = WORK / "tool_pick_neth_3d.png"
ICON_PATH = ROOT / "apexvein-dist" / "apexvein_icon_512.png"
MIXED_WAV = WORK / "mixed_audio.wav"
OUT_MP4 = WORK / "ApexVein_V4_Ultra_Short_1080x1920.mp4"
QA_PATH = WORK / "apexvein_v4_qa.jpg"

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

F_TITLE = ImageFont.truetype(FONT_BOLD, 70)
F_MED = ImageFont.truetype(FONT_BOLD, 40)
F_CAP = ImageFont.truetype(FONT_BOLD, 43)
F_POP = ImageFont.truetype(FONT_BOLD, 34)
F_BADGE = ImageFont.truetype(FONT_BOLD, 28)
F_HUD = ImageFont.truetype(FONT_MONO, 29)
F_SLOT = ImageFont.truetype(FONT_MONO, 26)
F_SMALL = ImageFont.truetype(FONT_BOLD, 28)
F_XP = ImageFont.truetype(FONT_MONO, 27)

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
    im = ImageEnhance.Contrast(im).enhance(1.08)
    im = ImageEnhance.Color(im).enhance(1.13)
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
    if abs(roll_deg) > 0.12:
        # Tiny overscan zoom prevents corner gaps during Dutch roll
        rot = crop.rotate(roll_deg, resample=Image.Resampling.BILINEAR, expand=False)
        crop = rot
    return crop.convert("RGBA")


def make_tool_scaled(path, max_dim=610):
    im = Image.open(path).convert("RGBA")
    im.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
    return im


def paste_swinging_tool(canvas, tool_spr, swing_val, base_x, base_y, slash_col=(90, 250, 255), with_ghost=True, t_now=0.0):
    """Render first-person 3D tool with smooth motion-blur ghost trail + blade shimmer."""
    def pose(sv):
        ang = 14.0 - sv * 36.0
        px = base_x - int(sv * 88)
        py = base_y + int(abs(sv) * 58) - int(sv * 42)
        return ang, px, py

    if with_ghost and abs(swing_val) > 0.15:
        for lag, alpha_mult in ((0.22, 0.22), (0.11, 0.40)):
            lag_sv = math.sin(math.asin(max(-1.0, min(1.0, swing_val))) - lag * 1.4)
            ang, px, py = pose(lag_sv)
            rt = tool_spr.rotate(ang, resample=Image.Resampling.BILINEAR, expand=True)
            a = rt.split()[3].point(lambda v: int(v * alpha_mult))
            ghost = Image.new("RGBA", rt.size, (*slash_col, 0))
            ghost.putalpha(a)
            canvas.paste(ghost, (px - rt.width // 2, py - rt.height // 2), ghost)

    ang, px, py = pose(swing_val)
    rt = tool_spr.rotate(ang, resample=Image.Resampling.BILINEAR, expand=True)
    canvas.paste(rt, (px - rt.width // 2, py - rt.height // 2), rt)
    return px - 120, py - 180  # Approximate blade tip


def apply_shimmer_band(sprite, u, col=(255, 255, 255)):
    """Diagonal glossy shimmer sweep clipped strictly to sprite alpha."""
    w, h = sprite.size
    glint = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(glint)
    pos = -w * 0.4 + u * (w * 1.8)
    d.polygon([(pos, 0), (pos + w * 0.20, 0), (pos - w * 0.25, h), (pos - w * 0.45, h)], fill=(*col, 115))
    mask = sprite.split()[3]
    out = sprite.copy()
    g_masked = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    g_masked.paste(glint, (0, 0), mask)
    return Image.alpha_composite(out, g_masked)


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


def make_xp_orb(size=28):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([0, 0, size - 1, size - 1], fill=(120, 255, 65, 110))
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


def draw_speedlines(d, t, intensity=1.0, col=(140, 250, 255)):
    """Dynamic trailer radial focus speedlines around screen edges."""
    if intensity <= 0.05:
        return
    cx, cy = W // 2, int(H * 0.46)
    rng = random.Random(int(t * 15) + 77)
    for _ in range(18):
        ang = rng.uniform(0, math.pi * 2)
        r0 = rng.uniform(340, 470)
        r1 = rng.uniform(760, 1080)
        a = int(rng.uniform(45, 125) * intensity)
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
    r = int(130 + 165 * k)
    d.arc([cx - r, cy - r, cx + r, cy + r], start=205, end=330, fill=(*col, a), width=max(2, int(22 * (1 - k))))


def draw_floating_popup(d, text, x, y, age, max_age=0.85, col=(110, 255, 255)):
    if not (0 <= age < max_age):
        return
    u = age / max_age
    py = y - u * 130
    alpha = int(255 * (1.0 - max(0.0, (u - 0.55) / 0.45)))
    tw = d.textlength(text, font=F_POP)
    d.text((x - tw / 2 + 3, py + 3), text, font=F_POP, fill=(0, 0, 0, min(220, alpha)))
    d.text((x - tw / 2, py), text, font=F_POP, fill=(*col, alpha))


def draw_top_pill(d, text, accent=(0, 242, 255)):
    tw = d.textlength(text, font=F_BADGE)
    pw = int(tw + 66)
    x0 = (W - pw) // 2
    y0 = 96
    d.rounded_rectangle([x0, y0, x0 + pw, y0 + 60], radius=30, fill=(8, 12, 22, 224), outline=(*accent, 245), width=3)
    d.ellipse([x0 + 22, y0 + 22, x0 + 38, y0 + 38], fill=(*accent, 255))
    d.text((x0 + 48, y0 + 13), text, font=F_BADGE, fill=(246, 252, 255, 255))


def draw_caption(d, l1, l2="", accent=(0, 245, 255)):
    cy = 1324
    lines = [l1] + ([l2] if l2 else [])
    mw = max(d.textlength(ln, font=F_CAP) for ln in lines)
    bh = 62 * len(lines) + 28
    x0 = int((W - mw) / 2 - 36)
    x1 = int((W + mw) / 2 + 36)
    d.rounded_rectangle([x0, cy - 14, x1, cy + bh - 14], radius=24, fill=(6, 10, 18, 214), outline=(*accent, 215), width=3)
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=F_CAP)
        tx, ty = (W - tw) / 2, cy + i * 60
        d.text((tx + 3, ty + 3), ln, font=F_CAP, fill=(0, 0, 0, 230))
        d.text((tx, ty), ln, font=F_CAP, fill=(255, 255, 255, 255) if i == 0 else (*accent, 255))


def draw_mc_hud(im, d, dia_cnt, log_cnt, xp_lvl, xp_frac, active_slot, heart, hunger, dia_spr, log_spr, action_text, accent, show_crosshair=True, progress=0.0):
    if show_crosshair:
        cx, cy = W // 2, H // 2 - 40
        d.rectangle([cx - 24, cy - 4, cx + 24, cy + 4], fill=(0, 0, 0, 115))
        d.rectangle([cx - 4, cy - 24, cx + 4, cy + 24], fill=(0, 0, 0, 115))
        d.rectangle([cx - 21, cy - 2, cx + 21, cy + 2], fill=(255, 255, 255, 235))
        d.rectangle([cx - 2, cy - 21, cx + 2, cy + 21], fill=(255, 255, 255, 235))

    tw = d.textlength(action_text, font=F_HUD)
    x0 = int((W - tw) / 2 - 28)
    x1 = int((W + tw) / 2 + 28)
    d.rounded_rectangle([x0, 1522, x1, 1578], radius=14, fill=(8, 12, 18, 218), outline=(*accent, 200), width=2)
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

    # Bottom viral Shorts retention progress bar
    pw = int(W * max(0.0, min(1.0, progress)))
    d.rectangle([0, H - 10, W, H], fill=(15, 20, 30, 190))
    if pw > 0:
        d.rectangle([0, H - 10, pw, H], fill=(55, 248, 210, 255))


def vignette_overlay():
    v = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(v)
    for i in range(14):
        pad = i * 24
        a = max(0, int((14 - i) * 5.0))
        d.rectangle([pad, pad, W - pad, H - pad], outline=(4, 6, 14, a), width=26)
    return v.filter(ImageFilter.GaussianBlur(radius=14))


def main():
    t0 = time.time()
    print("Loading RTX plates & 3D tool renders...")
    p_cave = load_plate(PLATES["cave"], 1.28)
    p_burst = load_plate(PLATES["burst"], 1.28)
    p_forest = load_plate(PLATES["forest"], 1.28)
    p_replant = load_plate(PLATES["replant"], 1.28)

    bg_guard = p_burst.crop((140, 220, 140 + W, 220 + H)).filter(ImageFilter.GaussianBlur(radius=10)).convert("RGBA")
    bg_guard = Image.alpha_composite(bg_guard, Image.new("RGBA", (W, H), (5, 9, 18, 152)))
    bg_cta = p_cave.crop((130, 220, 130 + W, 220 + H)).filter(ImageFilter.GaussianBlur(radius=12)).convert("RGBA")
    bg_cta = Image.alpha_composite(bg_cta, Image.new("RGBA", (W, H), (4, 8, 18, 174)))

    pick_dia = make_tool_scaled(TOOL_DIA_PATH, 660)
    axe_neth = make_tool_scaled(TOOL_AXE_PATH, 640)
    pick_neth_card = make_tool_scaled(TOOL_NETH_PATH, 320)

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

    embers = [(RNG.uniform(60, W - 60), RNG.uniform(0, H), RNG.uniform(110, 240), RNG.uniform(5, 13)) for _ in range(48)]
    motes = [(RNG.uniform(40, W - 40), RNG.uniform(0, H), RNG.uniform(35, 80), RNG.uniform(4, 11)) for _ in range(38)]

    total_frames = int(TOTAL_DUR * FPS)
    print(f"Rendering {total_frames} frames ({TOTAL_DUR:.2f}s @ {FPS}fps, ApexVein v4 Ultra)...")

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
        int((S2_HIT + 1.45) * FPS): "s2_burst",
        int((S3_T + 1.15) * FPS): "s3_forest",
        int((SAPLING_T + 1.10) * FPS): "s3_replant",
        int((GUARD_T + 1.80) * FPS): "s4_guard",
        int((S5_T + 1.25) * FPS): "s5_cta",
    }
    qa_imgs = {}

    for fidx in range(total_frames):
        t = fidx / FPS
        prog = t / TOTAL_DUR
        dia_cnt = sum(1 for dt_i in DIAMOND_TIMES if t >= dt_i + 0.30)
        log_cnt = min(16, sum(1 for tt in TREE_TIMES if t >= tt + 0.25))
        xp_total = 14.2 + dia_cnt * 0.22
        xp_lvl = int(xp_total)
        xp_frac = xp_total - xp_lvl

        # ---- SCENE 1: REAL-TIME 3D PICKAXE + RTX CAVE HOOK ----
        if t < S2_T:
            u = t / S_DURS["s1"]
            im = sample_camera(p_cave, 1.03 + u * 0.14, math.sin(t * 0.75) * 26, math.sin(t * 1.4) * 14 - u * 24, roll_deg=math.sin(t * 0.6) * 0.8)
            im = Image.alpha_composite(im, vig)
            d = ImageDraw.Draw(im)

            for ex, ey0, espd, esz in embers:
                ey = (ey0 - t * espd) % H
                ex_w = ex + math.sin(t * 2.5 + ey0 * 0.02) * 20
                if ey > 880:
                    a = int(225 * min(1.0, (ey - 880) / 360))
                    d.ellipse([ex_w - esz, ey - esz, ex_w + esz, ey + esz], fill=(255, 165, 50, a))

            pulse = 0.5 + 0.5 * math.sin(t * 6.5)
            d.ellipse([365, 820, 735, 1190], outline=(85, 252, 255, int(85 * pulse)), width=6)

            # Real-time 3D Diamond Pickaxe gently breathing with diagonal shimmer
            shim_u = (t * 0.7) % 1.4
            pick_s = apply_shimmer_band(pick_dia, shim_u, (165, 255, 255)) if shim_u <= 1.0 else pick_dia
            sw = math.sin(t * 2.8) * 0.09
            paste_swinging_tool(im, pick_s, sw, 825, 1290 + int(math.sin(t * 4.5) * 14), with_ghost=False)

            draw_top_pill(d, "APEXVEIN v1.0.0  ·  FABRIC", (45, 245, 255))
            draw_caption(d, "1 DIAMOND TODO...", "POORI VEIN GAYAB!", (75, 250, 255))
            draw_mc_hud(im, d, 0, 0, 14, 0.2, 0, heart, hunger, dia_spr, log_spr, "Hold SHIFT + Break 1 Ore", (120, 242, 255), progress=prog)

        # ---- SCENE 2: REAL-TIME SHATTER + GHOST SWING + SPEEDLINES + POPUPS ----
        elif t < S3_T:
            local = t - S2_T
            u = local / S_DURS["s2"]
            shx = shy = roll = zoom_kick = 0.0
            for dt_i in DIAMOND_TIMES:
                age = t - dt_i
                if 0 <= age < 0.11:
                    k = 1.0 - age / 0.11
                    shx += math.sin(fidx * 2.9) * k * 20.0
                    shy += math.cos(fidx * 3.3) * k * 18.0
                    roll += math.sin(fidx * 1.9) * k * 1.5
                    zoom_kick += k * 0.045

            im = sample_camera(p_burst, 1.04 + u * 0.13 + zoom_kick, shx + math.sin(local * 0.8) * 16, shy - u * 16, roll_deg=roll)
            im = Image.alpha_composite(im, vig)
            d = ImageDraw.Draw(im)

            # Dynamic radial trailer speedlines!
            sl_int = 0.75 if t < DIAMOND_TIMES[-1] + 0.5 else 0.25
            draw_speedlines(d, t, intensity=sl_int, col=(125, 252, 255))

            for ex, ey0, espd, esz in embers:
                ey = (ey0 - t * espd * 1.3) % H
                ex_w = ex + math.sin(t * 3.0 + ey0 * 0.02) * 24
                col = (95, 252, 255) if ey < 1180 else (255, 165, 50)
                d.ellipse([ex_w - esz, ey - esz, ex_w + esz, ey + esz], fill=(*col, 200))

            # Expanding shockwaves, slash arcs, flying diamonds, XP orbs & popups!
            for idx, dt_i in enumerate(DIAMOND_TIMES):
                age = t - dt_i
                if 0 <= age < 0.34:
                    k = age / 0.34
                    r = int(55 + 310 * k)
                    d.ellipse([540 - r, 880 - r, 540 + r, 880 + r], outline=(105, 252, 255, int(230 * (1 - k))), width=7)
                if idx % 2 == 0 and 0 <= age < 0.22:
                    draw_slash_arc(d, 545, 885, age, 0.22, (130, 255, 255))
                if 0 <= age < 0.40:
                    uu = age / 0.40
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
                    d.line([(pfx, pfy), (fx, fy)], fill=(85, 252, 255, 215), width=11)
                    im.paste(dia_spr, (int(fx - 29), int(fy - 29)), dia_spr)
                if idx % 2 == 1 and 0 <= age < 0.46:
                    uu = age / 0.46
                    eu = uu * uu * (3 - 2 * uu)
                    ox = 540 + (idx % 3 - 1) * 90
                    oy = 860
                    ex_p = ox + (540 - ox) * eu
                    ey_p = oy + (1655 - oy) * eu - math.sin(uu * math.pi) * 110
                    im.paste(xp_orb, (int(ex_p - 15), int(ey_p - 15)), xp_orb)
                if idx in (0, 4, 8, 12, 15) and 0 <= age < 0.78:
                    label = "+1 DIAMOND" if idx < 15 else "COMBO x16!"
                    px_pop = 540 + ((idx % 3) - 1) * 140
                    draw_floating_popup(d, label, px_pop, 760, age, 0.78, (115, 255, 255) if idx < 15 else (255, 225, 85))

            # Ghost-trailed 3D Diamond Pickaxe swinging rapidly!
            swing = math.sin(local * 17.5) if t < DIAMOND_TIMES[-1] + 0.5 else 0.0
            paste_swinging_tool(im, pick_dia, swing, 835, 1285, slash_col=(85, 252, 255), with_ghost=True)

            if local < 0.24:
                fa = int(215 * (1 - local / 0.24))
                im = Image.alpha_composite(im, Image.new("RGBA", (W, H), (145, 252, 255, fa)))
                d = ImageDraw.Draw(im)

            mined = sum(1 for dt_i in DIAMOND_TIMES if t >= dt_i)
            draw_top_pill(d, "APEXVEIN v1.0.0  ·  AUTO-PICKUP", (45, 245, 255))
            d.rounded_rectangle([62, 198, 300, 260], radius=14, fill=(8, 28, 38, 232), outline=(55, 248, 255, 255), width=4)
            d.text((88, 213), "SHIFT: ON", font=F_BADGE, fill=(120, 255, 255, 255))
            draw_caption(d, "LAVA SAFE AUTO-PICKUP", f"RISING CHIME WAVE! ({mined}/16)", (85, 255, 195))
            draw_mc_hud(im, d, dia_cnt, 0, xp_lvl, xp_frac, 0, heart, hunger, dia_spr, log_spr, f"ApexVein » {mined}x Diamond Vein | Auto-Pickup", (85, 255, 195), progress=prog)

        # ---- SCENE 3: RTX FOREST + 3D NETHERITE AXE + AUTO-REPLANT ----
        elif t < S4_T:
            local = t - S3_T
            in_replant = t >= SAPLING_T
            if not in_replant:
                u = local / max(0.1, SAPLING_T - S3_T)
                shx = shy = roll = 0.0
                for tt in TREE_TIMES:
                    age = t - tt
                    if 0 <= age < 0.08:
                        k = 1.0 - age / 0.08
                        shx += math.sin(fidx * 2.5) * k * 14.0
                        shy += math.cos(fidx * 3.1) * k * 12.0
                        roll += math.cos(fidx * 1.8) * k * 1.1
                im = sample_camera(p_forest, 1.03 + u * 0.14, shx + math.sin(local) * 18, shy - u * 22, roll_deg=roll)
            else:
                u = (t - SAPLING_T) / max(0.1, S4_T - SAPLING_T)
                im = sample_camera(p_replant, 1.04 + u * 0.12, math.sin(local * 0.9) * 16, 18 - u * 28, roll_deg=math.sin(local * 0.7) * 0.5)

            im = Image.alpha_composite(im, vig)
            d = ImageDraw.Draw(im)

            for mx, my0, mspd, msz in motes:
                my = (my0 + t * mspd) % H
                mx_w = mx + math.sin(t * 2.1 + my0 * 0.03) * 34
                col = (255, 245, 175) if not in_replant else (125, 255, 125)
                d.ellipse([mx_w - msz, my - msz, mx_w + msz, my + msz], fill=(*col, 175))

            if not in_replant:
                draw_speedlines(d, t, intensity=0.35, col=(140, 255, 145))
                for idx, tt in enumerate(TREE_TIMES[:16]):
                    age = t - tt
                    if idx % 3 == 0 and 0 <= age < 0.22:
                        draw_slash_arc(d, 520, 900, age, 0.22, (195, 130, 255))
                    if 0 <= age < 0.36:
                        uu = age / 0.36
                        eu = uu * uu * (3 - 2 * uu)
                        rng = random.Random(200 + idx)
                        ox = 540 + rng.uniform(-140, 140)
                        oy = 900 + rng.uniform(-220, 80)
                        fx = ox + (347 - ox) * eu
                        fy = oy + (1735 - oy) * eu - math.sin(uu * math.pi) * 135
                        im.paste(log_spr, (int(fx - 27), int(fy - 27)), log_spr)
                    if idx in (0, 6, 12) and 0 <= age < 0.72:
                        draw_floating_popup(d, "+1 OAK LOG", 460 + (idx % 3) * 90, 780, age, 0.72, (255, 232, 130))
            else:
                age = t - SAPLING_T
                if age < 0.35:
                    fa = int(215 * (1 - age / 0.35))
                    im = Image.alpha_composite(im, Image.new("RGBA", (W, H), (225, 255, 200, fa)))
                    d = ImageDraw.Draw(im)
                if age < 1.3:
                    draw_floating_popup(d, "SAPLING REPLANTED!", 540, 940, age, 1.3, (125, 255, 135))

            swing = math.sin(local * 16.0) if not in_replant else math.sin(local * 2.5) * 0.08
            paste_swinging_tool(im, axe_neth, swing, 835, 1300, slash_col=(190, 125, 255), with_ghost=not in_replant)

            chopped = min(52, int(52 * min(1.0, local / max(0.1, SAPLING_T - S3_T))))
            draw_top_pill(d, "TREE CHOPPER + AUTO-REPLANT", (95, 248, 120))
            draw_caption(d, "1 AXE HIT = POORA PED!", "SAPLING AUTO-REPLANT!", (115, 255, 132))
            st = "Sapling Replanted!" if in_replant else "Chopping..."
            draw_mc_hud(im, d, dia_cnt, log_cnt, xp_lvl, xp_frac, 1, heart, hunger, dia_spr, log_spr, f"ApexVein » {chopped}/52 Oak Tree | {st}", (125, 255, 135), progress=prog)

        # ---- SCENE 4: BLURRED RTX CAVE + SHIMMERING 3D NETHERITE PICKAXE GUARD ----
        elif t < S5_T:
            im = bg_guard.copy()
            d = ImageDraw.Draw(im)

            local = (t - S4_T) / max(0.1, S_DURS["s4"])
            drop_u = min(1.0, local / 0.40)
            dur_val = max(2, int(2031 - drop_u * 2029))
            locked = dur_val <= 2

            draw_top_pill(d, "SMART DURABILITY GUARD", (85, 255, 170) if locked else (255, 200, 75))
            border = (85, 255, 170, 255) if locked else (255, 105, 85, 255)
            d.rounded_rectangle([96, 470, 984, 1195], radius=38, fill=(10, 16, 28, 236), outline=border, width=6)

            shim_u = ((t - S4_T) * 0.9) % 1.3
            card_pick = apply_shimmer_band(pick_neth_card, shim_u, (230, 185, 255)) if shim_u <= 1.0 else pick_neth_card
            bob_p = int(math.sin(t * 3.8) * 10)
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

            draw_caption(d, "DURABILITY GUARD: ON", "TOOL KABHI TOOTEGA NAHI!", (255, 212, 82))
            draw_mc_hud(im, d, dia_cnt, log_cnt, xp_lvl, xp_frac, 0, heart, hunger, dia_spr, log_spr,
                        "ApexVein Paused » Low Durability (2 Left)" if locked else "Mining safely...",
                        (255, 212, 90) if locked else (120, 240, 255),
                        show_crosshair=False, progress=prog)

        # ---- SCENE 5: AUDIO-REACTIVE END-CARD + SHIMMERING CTA BUTTON ----
        else:
            im = bg_cta.copy()
            d = ImageDraw.Draw(im)
            local = min(1.0, (t - S5_T) / 0.45)
            zoom = 0.86 + 0.14 * math.sin(local * math.pi * 0.5)
            beat_p = 1.0 + 0.032 * max(0.0, math.sin((t - S5_T) * 13.4))  # ~128 BPM pulse!
            sz = int(440 * zoom * beat_p)
            ico = mod_icon.resize((sz, sz), Image.Resampling.LANCZOS)

            gr = int(288 * zoom * beat_p)
            d.ellipse([W // 2 - gr, 640 - gr, W // 2 + gr, 640 + gr], outline=(45, 245, 255, 165), width=9)
            d.ellipse([W // 2 - gr + 26, 640 - gr + 26, W // 2 + gr - 26, 640 + gr - 26], fill=(12, 52, 70, 130))
            im.paste(ico, (W // 2 - sz // 2, 640 - sz // 2), ico)

            t1 = "APEXVEIN"
            d.text(((W - d.textlength(t1, font=F_TITLE)) / 2, 922), t1, font=F_TITLE, fill=(248, 253, 255, 255))
            t2 = "by Apex Abhi  ·  Fabric"
            d.text(((W - d.textlength(t2, font=F_MED)) / 2, 1022), t2, font=F_MED, fill=(85, 248, 255, 255))
            t3 = "MC 1.21.8 – 1.21.11  &  26.1 – 26.4.1"
            d.text(((W - d.textlength(t3, font=F_SMALL)) / 2, 1094), t3, font=F_SMALL, fill=(210, 232, 248, 255))

            # Glowing CTA button with sweeping diagonal shimmer!
            btn = Image.new("RGBA", (810, 114), (0, 0, 0, 0))
            bd = ImageDraw.Draw(btn)
            bd.rounded_rectangle([0, 0, 809, 113], radius=57, fill=(242, 112, 34, 255), outline=(255, 224, 165, 255), width=5)
            ct = "DOWNLOAD ON CURSEFORGE"
            bd.text(((810 - bd.textlength(ct, font=F_MED)) / 2, 34), ct, font=F_MED, fill=(255, 255, 255, 255))
            su = ((t - S5_T) * 0.65) % 1.4
            if su <= 1.0:
                btn = apply_shimmer_band(btn, su, (255, 250, 220))
            im.paste(btn, (135, 1192), btn)

            tags = "Zero Mixins  ·  Auto-Pickup  ·  Press V"
            d.text(((W - d.textlength(tags, font=F_SMALL)) / 2, 1358), tags, font=F_SMALL, fill=(145, 255, 200, 255))
            pid = "Project ID: 1927636"
            d.text(((W - d.textlength(pid, font=F_HUD)) / 2, 1434), pid, font=F_HUD, fill=(182, 208, 232, 255))

            # Bottom progress bar on End-Card too
            d.rectangle([0, H - 10, W, H], fill=(15, 20, 30, 190))
            d.rectangle([0, H - 10, int(W * prog), H], fill=(55, 248, 210, 255))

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
    print(f"DONE v4: {OUT_MP4} ({mb:.2f} MB, {TOTAL_DUR:.2f}s, {total_frames} frames in {time.time()-t0:.1f}s)")
    print(f"QA SHEET: {QA_PATH}")


if __name__ == "__main__":
    main()
