#!/usr/bin/env python3
"""ApexBoost v5 Short — ~25s Abhi Expressive Voice Edition (1080x1920 @ 30 FPS).

Showcases 100% real ApexBoost features (no fabricated FPS claims):
  - Smart distance culling (entities, block entities, particles)
  - F8 presets: OFF (vanilla restore) / BALANCED / TURBO / POTATO
  - F7 compact live FPS + 1% low + RAM% + Saved/s overlay (clearly labeled demo preview)
  - F9 manual RAM trim
  - Kinetic pop captions, RGB glitch pulse, radial speedlines, foreground blurred depth streaks,
    shimmering CTA button, 136 BPM beat-reactive logo, progress bar & seamless loop ending.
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
WORK = ROOT / "shorts" / "apexboost"
ART = Path("/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/86ea8178-76aa-4e9e-ba29-27cb380e2294")

PLATES = {
    "lag": ART / "apexboost_s1_lag_1798879701918.jpg",
    "turbo": ART / "apexboost_s2_turbo_1798879704752.jpg",
    "presets": ART / "apexboost_s3_presets_1798879711184.jpg",
    "core": ART / "apexboost_s4_core_1798879703903.jpg",
}
ICON_PATH = ROOT / "apexboost-dist" / "apexboost_icon_512.png"
TIMINGS_JSON = WORK / "ab_abhi_timings.json"
MIXED_WAV = WORK / "ab_abhi_mixed.wav"
OUT_MP4 = WORK / "ApexBoost_V5_ABHI_Short_1080x1920.mp4"
QA_PATH = WORK / "apexboost_v5_abhi_qa.jpg"

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

F_TITLE = ImageFont.truetype(FONT_BOLD, 70)
F_BIG = ImageFont.truetype(FONT_BOLD, 48)
F_MED = ImageFont.truetype(FONT_BOLD, 38)
F_POP = ImageFont.truetype(FONT_BOLD, 32)
F_BADGE = ImageFont.truetype(FONT_BOLD, 28)
F_HUD = ImageFont.truetype(FONT_MONO, 27)
F_SMALL = ImageFont.truetype(FONT_BOLD, 26)
F_TINY = ImageFont.truetype(FONT_MONO, 22)

_KIN_FONTS = {}


def kin_font(sz):
    sz = max(34, min(112, int(sz)))
    if sz not in _KIN_FONTS:
        _KIN_FONTS[sz] = ImageFont.truetype(FONT_BOLD, sz)
    return _KIN_FONTS[sz]


KINETIC = {
    "ab_s1": [
        [("LAG", (255, 92, 92)), ("SE", (255, 255, 255))],
        [("PARESHAN?", (255, 224, 90))],
        [("LOW", (255, 165, 65)), ("PC", (255, 255, 255))],
        [("STUTTER!", (255, 92, 92))],
    ],
    "ab_s2": [
        [("APEXBOOST", (85, 252, 255))],
        [("LAGAO!", (85, 255, 175))],
        [("SMART", (255, 224, 90)), ("CULLING!", (85, 252, 255))],
        [("MOBS &", (255, 255, 255)), ("CHESTS", (255, 224, 90))],
        [("TRIMMED!", (85, 255, 175))],
    ],
    "ab_s3": [
        [("F8", (255, 224, 90)), ("DABAO!", (255, 255, 255))],
        [("BALANCED", (85, 255, 155))],
        [("TURBO!", (85, 252, 255))],
        [("POTATO!", (255, 214, 78))],
        [("1-TAP", (255, 224, 90)), ("SMOOTH!", (85, 255, 175))],
    ],
    "ab_s4": [
        [("F7", (85, 252, 255)), ("LIVE HUD!", (255, 255, 255))],
        [("1% LOW +", (255, 224, 90)), ("RAM%", (85, 252, 255))],
        [("F9", (85, 255, 175)), ("SE", (255, 255, 255))],
        [("RAM TRIM!", (85, 255, 175))],
    ],
    "ab_s5": [
        [("LIVE", (85, 255, 195)), ("NOW!", (255, 224, 90))],
        [("1.21.8", (255, 224, 90)), ("– 26.4.1", (85, 255, 195))],
        [("CURSEFORGE", (255, 155, 70))],
        [("DOWNLOAD!", (255, 224, 90))],
    ],
}

RNG = random.Random(1927497)


def load_plate(path, overscan=1.26):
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
    im = ImageEnhance.Color(im).enhance(1.14)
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


def rgb_glitch(img, shift_px=12):
    if shift_px <= 0:
        return img
    r, g, b, a = img.split()
    r = ImageChops.offset(r, int(shift_px), 0)
    b = ImageChops.offset(b, -int(shift_px), 0)
    return Image.merge("RGBA", (r, g, b, a))


def shimmer_band(sprite, u, col=(255, 255, 255)):
    w, h = sprite.size
    glint = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(glint)
    pos = -w * 0.4 + u * (w * 1.8)
    d.polygon([(pos, 0), (pos + w * 0.22, 0), (pos - w * 0.25, h), (pos - w * 0.47, h)], fill=(*col, 128))
    out = sprite.copy()
    gm = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gm.paste(glint, (0, 0), sprite.split()[3])
    return Image.alpha_composite(out, gm)


def make_fg_bolt(size=96, col=(70, 248, 255)):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = size // 2
    d.polygon([(c - 10, 10), (c + 18, c - 4), (c + 2, c + 4), (c + 14, size - 10), (c - 18, c + 6), (c - 2, c - 2)], fill=(*col, 200))
    return im.filter(ImageFilter.GaussianBlur(radius=5))


def paste_fg(im, spr, items, t, speed=1.0):
    for x0, y0, vx, vy, sz, r0, rsp in items:
        px = (x0 + t * vx * speed) % (W + 240) - 120
        py = (y0 + t * vy * speed) % (H + 240) - 120
        if 230 < px < W - 230 and 420 < py < 1260:
            continue
        sp = spr.resize((sz, sz), Image.Resampling.BILINEAR).rotate(r0 + t * rsp, resample=Image.Resampling.BILINEAR, expand=True)
        im.paste(sp, (int(px - sp.width // 2), int(py - sp.height // 2)), sp)


def draw_speedlines(d, t, intensity=1.0, col=(85, 248, 255)):
    if intensity <= 0.05:
        return
    cx, cy = W // 2, int(H * 0.48)
    rng = random.Random(int(t * 20) + 91)
    for _ in range(20):
        ang = rng.uniform(0, math.pi * 2)
        r0 = rng.uniform(320, 460)
        r1 = rng.uniform(760, 1080)
        a = int(rng.uniform(48, 128) * intensity)
        d.line([(cx + math.cos(ang) * r0, cy + math.sin(ang) * r0),
                (cx + math.cos(ang) * r1, cy + math.sin(ang) * r1)],
               fill=(*col, a), width=rng.randint(3, 6))


def draw_top_pill(d, text, accent=(60, 245, 255)):
    tw = d.textlength(text, font=F_BADGE)
    pw = int(tw + 66)
    x0 = (W - pw) // 2
    y0 = 96
    d.rounded_rectangle([x0, y0, x0 + pw, y0 + 60], radius=30, fill=(8, 12, 22, 226), outline=(*accent, 245), width=3)
    d.ellipse([x0 + 22, y0 + 22, x0 + 38, y0 + 38], fill=(*accent, 255))
    d.text((x0 + 48, y0 + 13), text, font=F_BADGE, fill=(246, 252, 255, 255))


def draw_key_badge(d, label, accent=(85, 252, 255)):
    tw = d.textlength(label, font=F_BADGE)
    d.rounded_rectangle([62, 194, 62 + tw + 46, 256], radius=14, fill=(8, 22, 34, 232), outline=(*accent, 255), width=4)
    d.text((85, 209), label, font=F_BADGE, fill=(*accent, 255))


def draw_kinetic(d, key, local_t, voice_dur, y_center=1385):
    chunks = KINETIC[key]
    span = max(0.5, voice_dur) / len(chunks)
    idx = min(len(chunks) - 1, max(0, int(local_t / span)))
    u = (local_t - idx * span) / span
    if u < 0.16:
        s = 0.72 + (u / 0.16) * 0.52
    elif u < 0.30:
        s = 1.24 - ((u - 0.16) / 0.14) * 0.28
    elif u < 0.40:
        s = 0.96 + ((u - 0.30) / 0.10) * 0.04
    else:
        s = 1.0
    font = kin_font(72 * s)
    words = chunks[idx]
    sw = d.textlength(" ", font=font)
    ws = [d.textlength(w, font=font) for w, _ in words]
    tw = sum(ws) + sw * (len(words) - 1)
    d.rounded_rectangle([(W - tw) / 2 - 28, y_center - 52 * s, (W + tw) / 2 + 28, y_center + 54 * s], radius=24, fill=(4, 8, 16, 162))
    x = (W - tw) / 2
    ty = y_center - 44 * s
    for (word, col), ww in zip(words, ws):
        d.text((x + 4, ty + 6), word, font=font, fill=(0, 0, 0, 180))
        d.text((x, ty), word, font=font, fill=(*col, 255), stroke_width=max(5, int(8 * s)), stroke_fill=(4, 6, 12, 255))
        x += ww + sw


def draw_bottom_bar(d, prog, col=(65, 248, 220)):
    d.rectangle([0, H - 12, W, H], fill=(12, 18, 28, 200))
    pw = int(W * max(0.0, min(1.0, prog)))
    if pw > 0:
        d.rectangle([0, H - 12, pw, H], fill=(*col, 255))


def vignette():
    v = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(v)
    for i in range(14):
        pad = i * 24
        a = max(0, int((14 - i) * 5.2))
        d.rectangle([pad, pad, W - pad, H - pad], outline=(4, 6, 14, a), width=26)
    return v.filter(ImageFilter.GaussianBlur(radius=14))


def draw_feature_chip(d, text, sub, x, y, w, accent, alpha=1.0):
    a = int(238 * alpha)
    d.rounded_rectangle([x, y, x + w, y + 102], radius=22, fill=(8, 14, 26, int(222 * alpha)), outline=(*accent, a), width=4)
    d.ellipse([x + 24, y + 36, x + 54, y + 66], fill=(*accent, a))
    d.text((x + 74, y + 18), text, font=F_HUD, fill=(246, 252, 255, a))
    d.text((x + 74, y + 54), sub, font=F_TINY, fill=(*accent, a))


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
    S1_T = sc["ab_s1"]["start"]
    S2_T = sc["ab_s2"]["start"]
    S3_T = sc["ab_s3"]["start"]
    S4_T = sc["ab_s4"]["start"]
    S5_T = sc["ab_s5"]["start"]
    TOTAL = tm["total_dur"]
    S2_BOOST = tm["s2_boost"]
    PRESET_TIMES = tm["preset_times"]
    HUD_T = tm["hud_t"]
    TRIM_T = tm["trim_t"]

    print(f"Loaded ApexBoost timings: TOTAL={TOTAL:.2f}s | {tm['engine']}")

    p_lag = load_plate(PLATES["lag"], 1.26)
    p_turbo = load_plate(PLATES["turbo"], 1.26)
    p_presets = load_plate(PLATES["presets"], 1.26)
    p_core = load_plate(PLATES["core"], 1.26)

    bg_hud = p_core.crop((120, 200, 120 + W, 200 + H)).filter(ImageFilter.GaussianBlur(radius=9)).convert("RGBA")
    bg_hud = Image.alpha_composite(bg_hud, Image.new("RGBA", (W, H), (4, 8, 18, 152)))
    bg_cta = p_core.crop((140, 220, 140 + W, 220 + H)).filter(ImageFilter.GaussianBlur(radius=12)).convert("RGBA")
    bg_cta = Image.alpha_composite(bg_cta, Image.new("RGBA", (W, H), (4, 8, 18, 172)))

    vig = vignette()
    fg_cyan = make_fg_bolt(96, (75, 250, 255))
    fg_green = make_fg_bolt(90, (90, 255, 165))
    fg_items = [(RNG.uniform(0, W + 200), RNG.uniform(0, H + 200), RNG.uniform(-320, -140), RNG.uniform(-220, -90), RNG.randint(60, 124), RNG.uniform(0, 360), RNG.uniform(-160, 160)) for _ in range(10)]
    embers = [(RNG.uniform(50, W - 50), RNG.uniform(0, H), RNG.uniform(90, 200), RNG.uniform(4, 11)) for _ in range(44)]

    raw_icon = Image.open(ICON_PATH).convert("RGBA").resize((430, 430), Image.Resampling.LANCZOS)
    mask = Image.new("L", (430, 430), 0)
    ImageDraw.Draw(mask).ellipse([12, 12, 418, 418], fill=255)
    mod_icon = Image.new("RGBA", (430, 430), (0, 0, 0, 0))
    mod_icon.paste(raw_icon, (0, 0), mask)

    total_frames = int(TOTAL * FPS)
    print(f"Rendering {total_frames} frames ({TOTAL:.2f}s @ {FPS}fps, ApexBoost v5 Abhi)...")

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
        int((S1_T + sc["ab_s1"]["dur"] * 0.45) * FPS): "s1_lag",
        int((S2_BOOST + 0.06) * FPS): "s2_glitch",
        int((S2_T + sc["ab_s2"]["dur"] * 0.65) * FPS): "s2_turbo",
        int((PRESET_TIMES[1] + 0.35) * FPS): "s3_presets",
        int((TRIM_T + 0.45) * FPS): "s4_hud_ram",
        int((S5_T + 0.85) * FPS): "s5_cta",
    }
    qa_imgs = {}
    first_rgb = None
    loop_fade = 0.40

    for fidx in range(total_frames):
        t = fidx / FPS
        prog = t / TOTAL

        # ---- SCENE 1: LAGGY OVERCROWDED VILLAGE HOOK ----
        if t < S2_T:
            local = t - S1_T
            u = local / sc["ab_s1"]["dur"]
            # Simulated micro-stutter shake for relatable lag feel!
            stut = 14.0 if (fidx % 9 in (0, 1)) else 0.0
            im = sample_camera(p_lag, 1.03 + u * 0.12, math.sin(fidx * 2.1) * stut + math.sin(local) * 16, math.cos(fidx * 2.7) * stut * 0.6 - u * 18, roll_deg=math.sin(local * 1.2) * 0.7)
            im = Image.alpha_composite(im, Image.new("RGBA", (W, H), (255, 55, 35, 28)))
            im = Image.alpha_composite(im, vig)
            d = ImageDraw.Draw(im)

            for ex, ey0, espd, esz in embers:
                ey = (ey0 - t * espd) % H
                d.ellipse([ex - esz, ey - esz, ex + esz, ey + esz], fill=(255, 130, 55, 165))

            # Heavy Load warning card (illustrative visual, honest label)
            pulse = 0.5 + 0.5 * math.sin(t * 11.0)
            d.rounded_rectangle([120, 480, 960, 745], radius=32, fill=(28, 10, 12, 224), outline=(255, 78, 72, int(190 + 65 * pulse)), width=5)
            ht = "HEAVY RENDER LOAD"
            d.text(((W - d.textlength(ht, font=F_BIG)) / 2, 514), ht, font=F_BIG, fill=(255, 108, 96, 255))
            # Jittering red frame-load bar
            bx0, by0, bx1, by1 = 185, 598, 895, 646
            d.rounded_rectangle([bx0, by0, bx1, by1], radius=14, fill=(45, 20, 22, 255), outline=(140, 70, 70, 255), width=2)
            load = 0.72 + 0.24 * abs(math.sin(t * 7.5))
            d.rounded_rectangle([bx0 + 4, by0 + 4, bx0 + 4 + int((bx1 - bx0 - 8) * load), by1 - 4], radius=10, fill=(255, 78, 68, 255))
            sub = "Too Many Mobs · Chests · Particles"
            d.text(((W - d.textlength(sub, font=F_SMALL)) / 2, 676), sub, font=F_SMALL, fill=(255, 212, 198, 255))

            draw_top_pill(d, "APEXBOOST v1.0.0  ·  FABRIC", (255, 110, 88))
            draw_kinetic(d, "ab_s1", local, sc["ab_s1"]["voice_dur"])
            draw_bottom_bar(d, prog, (255, 105, 88))

        # ---- SCENE 2: TURBO CLARITY + SMART CULLING CHIPS + RGB GLITCH ----
        elif t < S3_T:
            local = t - S2_T
            u = local / sc["ab_s2"]["dur"]
            b_age = t - S2_BOOST
            zk = 0.06 * max(0.0, 1.0 - max(0.0, b_age) / 0.28) if b_age >= 0 else 0.0
            im = sample_camera(p_turbo, 1.04 + u * 0.14 + zk, math.sin(local * 1.1) * 20, -u * 24, roll_deg=math.sin(local * 0.8) * 0.6)
            im = Image.alpha_composite(im, vig)
            d = ImageDraw.Draw(im)

            draw_speedlines(d, t, intensity=0.68 if b_age >= 0 else 0.22, col=(90, 252, 255))
            paste_fg(im, fg_cyan, fg_items[:8], t, speed=1.5)

            if 0 <= b_age < 0.26:
                fa = int(195 * (1 - b_age / 0.26))
                im = Image.alpha_composite(im, Image.new("RGBA", (W, H), (140, 255, 255, fa)))

            if 0 <= b_age < 0.14:
                im = rgb_glitch(im, int(18 * (1 - b_age / 0.14)))

            d = ImageDraw.Draw(im)
            chips = [
                (0.28, "MOBS CULLED", "Smart distance cap · Less CPU", (85, 252, 255), 420),
                (1.10, "CHESTS & SIGNS", "Block entity distance cull", (85, 255, 175), 552),
                (1.92, "PARTICLES TRIM", "Cuts dense smoke & lag spikes", (255, 224, 90), 684),
            ]
            for delay, title, sub, acc, yy in chips:
                ca = local - delay
                if ca > 0:
                    k = min(1.0, ca / 0.24)
                    slide = int((1.0 - k) * 90)
                    draw_feature_chip(d, title, sub, 128 - slide, yy, 824, acc, k)

            draw_top_pill(d, "SMART CLIENT-SIDE CULLING", (60, 248, 255))
            draw_kinetic(d, "ab_s2", local, sc["ab_s2"]["voice_dur"])
            draw_bottom_bar(d, prog, (65, 248, 220))

        # ---- SCENE 3: F8 PRESETS DECK (BALANCED -> TURBO -> POTATO) ----
        elif t < S4_T:
            local = t - S3_T
            u = local / sc["ab_s3"]["dur"]
            active_idx = 0
            flash_age = 99.0
            for i, pt in enumerate(PRESET_TIMES):
                if t >= pt:
                    active_idx = i
                    flash_age = t - pt

            zk = 0.04 * max(0.0, 1.0 - flash_age / 0.20)
            im = sample_camera(p_presets, 1.03 + u * 0.12 + zk, math.sin(local) * 18, -u * 20, roll_deg=math.sin(local * 0.9) * 0.5)
            im = Image.alpha_composite(im, vig)
            d = ImageDraw.Draw(im)

            p_cols = [(85, 255, 155), (85, 252, 255), (255, 214, 78)]
            draw_speedlines(d, t, intensity=0.45 if flash_age < 0.35 else 0.18, col=p_cols[active_idx])
            paste_fg(im, fg_green, fg_items[3:], t, speed=1.15)

            presets = [
                ("BALANCED", "64m Mobs  ·  56m Chests  ·  75% Particles", (85, 255, 155)),
                ("TURBO", "40m Mobs  ·  36m Chests  ·  50% Particles", (85, 252, 255)),
                ("POTATO", "26m Mobs  ·  22m Chests  ·  Max Relief", (255, 214, 78)),
            ]
            for i, (pname, pdesc, pcol) in enumerate(presets):
                sel = (i == active_idx)
                y0 = 425 + i * 168
                pad_x = 96 if sel else 132
                fill_c = (10, 22, 34, 240) if sel else (8, 12, 20, 196)
                out_c = (*pcol, 255) if sel else (90, 108, 126, 175)
                d.rounded_rectangle([pad_x, y0, W - pad_x, y0 + 136], radius=28, fill=fill_c, outline=out_c, width=6 if sel else 3)
                if sel:
                    tag = "ACTIVE ✓"
                    tw = d.textlength(tag, font=F_TINY) + 34
                    d.rounded_rectangle([W - pad_x - tw - 24, y0 + 22, W - pad_x - 24, y0 + 58], radius=16, fill=(*pcol, 255))
                    d.text((W - pad_x - tw - 7, y0 + 28), tag, font=F_TINY, fill=(8, 16, 24, 255))
                d.text((pad_x + 38, y0 + 20), pname, font=F_BIG, fill=(*pcol, 255) if sel else (190, 205, 220, 210))
                d.text((pad_x + 40, y0 + 82), pdesc, font=F_SMALL, fill=(232, 242, 250, 255) if sel else (150, 168, 185, 190))

            if flash_age < 0.09:
                im = rgb_glitch(im, 10)
            d = ImageDraw.Draw(im)

            note = "OFF restores your exact vanilla options"
            d.rounded_rectangle([(W - d.textlength(note, font=F_TINY) - 48) / 2, 956, (W + d.textlength(note, font=F_TINY) + 48) / 2, 998], radius=18, fill=(8, 14, 24, 212), outline=(145, 185, 215, 200), width=2)
            d.text(((W - d.textlength(note, font=F_TINY)) / 2, 964), note, font=F_TINY, fill=(220, 236, 250, 255))

            draw_top_pill(d, "F8 PRESET SWITCHER", p_cols[active_idx])
            draw_key_badge(d, "KEY: F8", p_cols[active_idx])
            draw_kinetic(d, "ab_s3", local, sc["ab_s3"]["voice_dur"])
            draw_bottom_bar(d, prog, p_cols[active_idx])

        # ---- SCENE 4: F7 LIVE OVERLAY + F9 MANUAL RAM TRIM ----
        elif t < S5_T:
            local = t - S4_T
            im = bg_hud.copy()
            d = ImageDraw.Draw(im)

            trimmed = t >= TRIM_T
            tr_age = t - TRIM_T
            ram_u = min(1.0, max(0.0, tr_age / 0.55)) if trimmed else 0.0
            ram_pct = int(78 - ram_u * 34)  # Honest illustrative UI bar

            # Top card: F7 Live Overlay Demo
            d.rounded_rectangle([84, 385, 996, 635], radius=32, fill=(8, 16, 28, 236), outline=(85, 252, 255, 255), width=5)
            d.text((130, 418), "F7  ·  COMPACT LIVE HUD", font=F_MED, fill=(85, 252, 255, 255))
            d_tag = "UI DEMO"
            d.rounded_rectangle([790, 418, 954, 458], radius=14, fill=(28, 52, 68, 240), outline=(85, 252, 255, 220), width=2)
            d.text((818, 425), d_tag, font=F_TINY, fill=(175, 250, 255, 255))
            hud_str = f"ApexBoost | FPS (1% low) | RAM {ram_pct}% | Saved/s"
            d.rounded_rectangle([120, 498, 960, 568], radius=16, fill=(12, 22, 36, 255), outline=(65, 245, 200, 210), width=3)
            d.text(((W - d.textlength(hud_str, font=F_TINY)) / 2, 520), hud_str, font=F_TINY, fill=(185, 255, 225, 255))
            sub4 = "Real-time stats — zero heavy menus!"
            d.text(((W - d.textlength(sub4, font=F_TINY)) / 2, 588), sub4, font=F_TINY, fill=(195, 218, 238, 255))

            # Bottom card: F9 Manual RAM Trim
            out4 = (85, 255, 170, 255) if trimmed else (255, 205, 78, 255)
            d.rounded_rectangle([84, 685, 996, 1085], radius=34, fill=(8, 16, 28, 236), outline=out4, width=6)
            t9 = "F9  ·  MANUAL RAM TRIM"
            d.text(((W - d.textlength(t9, font=F_MED)) / 2, 730), t9, font=F_MED, fill=(246, 252, 255, 255))

            bx0, by0, bx1, by1 = 150, 815, 930, 882
            d.rounded_rectangle([bx0, by0, bx1, by1], radius=20, fill=(22, 28, 42, 255), outline=(112, 128, 152, 255), width=3)
            bcol = (72, 248, 148, 255) if ram_pct < 60 else ((255, 205, 72, 255) if ram_pct < 75 else (255, 88, 76, 255))
            d.rounded_rectangle([bx0 + 6, by0 + 6, bx0 + 6 + int((bx1 - bx0 - 12) * ram_pct / 100.0), by1 - 6], radius=14, fill=bcol)

            rt = f"MEMORY USED: {ram_pct}%"
            d.text(((W - d.textlength(rt, font=F_HUD)) / 2, 916), rt, font=F_HUD, fill=(246, 252, 255, 255))
            if trimmed:
                ok_t = "RAM TRIMMED  —  CLEAN & LIGHT ✓"
                ow = d.textlength(ok_t, font=F_SMALL) + 64
                d.rounded_rectangle([(W - ow) / 2, 986, (W + ow) / 2, 1046], radius=24, fill=(12, 56, 44, 248), outline=(85, 255, 170, 255), width=3)
                d.text(((W - d.textlength(ok_t, font=F_SMALL)) / 2, 1001), ok_t, font=F_SMALL, fill=(145, 255, 210, 255))
            else:
                wt = "Press F9 anytime to invoke trim"
                d.text(((W - d.textlength(wt, font=F_SMALL)) / 2, 998), wt, font=F_SMALL, fill=(255, 224, 140, 255))

            if 0 <= tr_age < 0.12:
                im = rgb_glitch(im, int(14 * (1 - tr_age / 0.12)))
                d = ImageDraw.Draw(im)

            draw_top_pill(d, "LIVE HUD  +  RAM TRIM", (85, 255, 175) if trimmed else (85, 252, 255))
            draw_kinetic(d, "ab_s4", local, sc["ab_s4"]["voice_dur"])
            draw_bottom_bar(d, prog, (85, 255, 175))

        # ---- SCENE 5: 136 BPM BEAT-REACTIVE END-CARD ----
        else:
            im = bg_cta.copy()
            d = ImageDraw.Draw(im)
            local = min(1.0, (t - S5_T) / 0.36)
            zoom = 0.86 + 0.14 * math.sin(local * math.pi * 0.5)
            beat_p = 1.0 + 0.036 * max(0.0, math.sin((t - S5_T) * (math.pi * 2 * 136.0 / 60.0)))
            sz = int(430 * zoom * beat_p)
            ico = mod_icon.resize((sz, sz), Image.Resampling.LANCZOS)

            gr = int(282 * zoom * beat_p)
            d.ellipse([W // 2 - gr, 620 - gr, W // 2 + gr, 620 + gr], outline=(55, 248, 255, 180), width=9)
            d.ellipse([W // 2 - gr + 26, 620 - gr + 26, W // 2 + gr - 26, 620 + gr - 26], fill=(10, 44, 66, 130))
            im.paste(ico, (W // 2 - sz // 2, 620 - sz // 2), ico)

            t1 = "APEXBOOST"
            d.text(((W - d.textlength(t1, font=F_TITLE)) / 2, 905), t1, font=F_TITLE, fill=(248, 253, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0, 210))
            t2 = "by Apex Abhi  ·  Fabric"
            d.text(((W - d.textlength(t2, font=F_MED)) / 2, 1002), t2, font=F_MED, fill=(85, 248, 255, 255))
            t3 = "MC 1.21.8 – 1.21.11  &  26.1 – 26.4.1"
            d.text(((W - d.textlength(t3, font=F_SMALL)) / 2, 1072), t3, font=F_SMALL, fill=(210, 232, 248, 255))

            btn = Image.new("RGBA", (810, 114), (0, 0, 0, 0))
            bd = ImageDraw.Draw(btn)
            bd.rounded_rectangle([0, 0, 809, 113], radius=57, fill=(242, 112, 34, 255), outline=(255, 224, 165, 255), width=5)
            ct = "DOWNLOAD ON CURSEFORGE"
            bd.text(((810 - bd.textlength(ct, font=F_MED)) / 2, 34), ct, font=F_MED, fill=(255, 255, 255, 255))
            su = ((t - S5_T) * 0.78) % 1.35
            if su <= 1.0:
                btn = shimmer_band(btn, su, (255, 250, 220))
            im.paste(btn, (135, 1170), btn)

            draw_kinetic(d, "ab_s5", t - S5_T, sc["ab_s5"]["voice_dur"], y_center=1395)
            pid = "F7 HUD · F8 Preset · F9 RAM · CF ID: 1927497"
            d.text(((W - d.textlength(pid, font=F_TINY)) / 2, 1528), pid, font=F_TINY, fill=(182, 208, 232, 255))
            draw_bottom_bar(d, prog, (65, 248, 220))

        rgb = im.convert("RGB")
        if fidx == 0:
            first_rgb = rgb.copy()
        elif TOTAL - t <= loop_fade and first_rgb is not None:
            al = max(0.0, min(1.0, 1.0 - (TOTAL - t) / loop_fade))
            rgb = Image.blend(rgb, first_rgb, al * 0.85)

        if fidx in qa_idx:
            qa_imgs[qa_idx[fidx]] = rgb.copy()
        ff.stdin.write(rgb.tobytes())

    ff.stdin.close()
    rc = ff.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg failed rc={rc}")

    order = ["s1_lag", "s2_glitch", "s2_turbo", "s3_presets", "s4_hud_ram", "s5_cta"]
    sheet = Image.new("RGB", (320 * len(order), 569))
    for i, k in enumerate(order):
        if k in qa_imgs:
            sheet.paste(qa_imgs[k].resize((320, 569), Image.Resampling.LANCZOS), (i * 320, 0))
    sheet.save(args.qa, "JPEG", quality=92)

    mb = args.out.stat().st_size / (1024 * 1024)
    print(f"DONE APEXBOOST v5: {args.out} ({mb:.2f} MB, {TOTAL:.2f}s, {total_frames} frames in {time.time()-t0:.1f}s)")
    print(f"QA SHEET: {args.qa}")


if __name__ == "__main__":
    main()
