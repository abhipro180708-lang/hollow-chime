#!/usr/bin/env python3
"""ApexShade v1.0.0 — Interactive Split-Screen Slider Short (1080x1920 @ 30 FPS).

4th DISTINCT FORMAT (format rotation for YouTube YPP originality):
  - ApexVein: Action-shatter + mining HUD + kinetic pills (132 BPM)
  - ApexBoost: Heavy load card + F8 preset deck (136 BPM)
  - Doomsday Menu: Serif movie-trailer + emerald horizontal laser wipe (96 BPM)
  - ApexShade (THIS): Pixel-aligned vertical < | > draggable split-screen slider
    (OFF / DEFAULT vs ON / APEXSHADE) + warm sunlit golden-hour palette + 3-column
    Potato/Balanced/High comparison cards + 106 BPM warm chill-hop groove!
"""
import argparse
import json
import math
import random
import subprocess
import time
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

W, H = 1080, 1920
FPS = 30

ROOT = Path("/home/antigravity/hollow-chime")
WORK = ROOT / "shorts" / "apexshade"
ART = Path("/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/86ea8178-76aa-4e9e-ba29-27cb380e2294")

RIVER_ON = ART / "apexshade_river_on_1798888776666.jpg"
CAVE_ON = ART / "apexvein_s1_cave_1798827152411.jpg"
FOREST_ON = ART / "apexvein_s3_forest_1798827152124.jpg"
BANNER_ON = ROOT / "apexshade-dist" / "apexshade_banner.jpg"
ICON_PATH = ROOT / "apexshade-dist" / "apexshade_icon_512.png"

TIMINGS_JSON = WORK / "as_abhi_timings.json"
MIXED_WAV = WORK / "as_abhi_mixed.wav"
OUT_MP4 = WORK / "ApexShade_SplitCompare_ABHI_1080x1920.mp4"
QA_PATH = WORK / "apexshade_split_qa.jpg"

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

F_TITLE = ImageFont.truetype(FONT_BOLD, 74)
F_HEAD = ImageFont.truetype(FONT_BOLD, 44)
F_SUB = ImageFont.truetype(FONT_BOLD, 34)
F_CAP = ImageFont.truetype(FONT_BOLD, 46)
F_BADGE = ImageFont.truetype(FONT_BOLD, 28)
F_SMALL = ImageFont.truetype(FONT_BOLD, 25)
F_MONO = ImageFont.truetype(FONT_MONO, 24)

GOLD = (255, 206, 86)
AMBER = (255, 162, 54)
AQUA = (92, 232, 242)
CREAM = (255, 248, 232)
RNG = random.Random(1930211)

CAPTIONS = {
    "as_s1": ("LOW PC PAR BHI", "RTX JAISA LOOK CHAHIYE?"),
    "as_s2": ("LEFT: OFF  ·  RIGHT: APEXSHADE", "GOLDEN RTX LITE!"),
    "as_s3": ("WARM TORCHLIGHT · WATER", "SOFT 4-TAP SHADOWS!"),
    "as_s4": ("POTATO · BALANCED · HIGH", "IRIS & OPTIFINE READY!"),
    "as_s5": ("ABHI CURSEFORGE SE", "DOWNLOAD KARO!"),
}


def fit_cover(im, tw, th):
    sw, sh = im.size
    tar, car = tw / th, sw / sh
    if car > tar:
        nw = int(sh * tar)
        im = im.crop(((sw - nw) // 2, 0, (sw - nw) // 2 + nw, sh))
    else:
        nh = int(sw / tar)
        im = im.crop((0, (sh - nh) // 2, sw, (sh - nh) // 2 + nh))
    return im.resize((tw, th), Image.Resampling.LANCZOS)


def make_flat_vanilla_pair(on_img: Image.Image) -> Image.Image:
    """Pixel-aligned flat/neutral 'BEFORE' simulation (strips golden warmth, bloom & contrast)."""
    arr = np.asarray(on_img.convert("RGB"), dtype=np.float32) / 255.0
    # Pull warm golden highlights down toward neutral pale daylight
    luma = (0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2])[:, :, None]
    desat = arr * 0.58 + luma * 0.42
    # Slightly cool, flatter dynamic range (no RTX golden warmth / contrast)
    flat = (desat - 0.5) * 0.78 + 0.50
    flat[:, :, 0] *= 0.90  # remove golden-amber cast
    flat[:, :, 1] *= 0.96
    flat[:, :, 2] *= 1.08  # cooler plain vanilla daylight
    flat = np.clip(flat * 255.0, 0, 255).astype(np.uint8)
    out = Image.fromarray(flat, mode="RGB")
    return ImageEnhance.Sharpness(out).enhance(0.75)


def draw_slider_line(d, sx, y0=0, y1=H):
    """Crisp glowing vertical draggable-style < | > slider bar."""
    d.rectangle([sx - 10, y0, sx + 10, y1], fill=(255, 212, 102, 70))
    d.rectangle([sx - 3, y0, sx + 3, y1], fill=(255, 248, 224, 248))
    cy = int((y0 + y1) * 0.46)
    d.ellipse([sx - 46, cy - 46, sx + 46, cy + 46], fill=(20, 16, 10, 232), outline=(*GOLD, 255), width=5)
    d.text((sx - 30, cy - 18), "‹  ›", font=F_SUB, fill=(255, 245, 215, 255))


def draw_side_tags(d, left_txt="OFF", right_txt="APEXSHADE"):
    # Clean corner badges — zero center clutter
    lw = d.textlength(left_txt, font=F_BADGE) + 44
    d.rounded_rectangle([42, 110, 42 + lw, 168], radius=14, fill=(18, 22, 28, 218), outline=(190, 200, 212, 215), width=2)
    d.text((64, 123), left_txt, font=F_BADGE, fill=(224, 232, 242, 255))

    rw = d.textlength(right_txt, font=F_BADGE) + 44
    d.rounded_rectangle([W - 42 - rw, 110, W - 42, 168], radius=14, fill=(32, 20, 8, 225), outline=(*GOLD, 245), width=3)
    d.text((W - 20 - rw, 123), right_txt, font=F_BADGE, fill=(*GOLD, 255))


def draw_clean_caption(d, l1, l2, col=GOLD):
    # Airy warm floating bottom text (NO chunky neon pill boxes!)
    y_base = 1615
    for i, (txt, c) in enumerate(((l1, CREAM), (l2, col))):
        tw = d.textlength(txt, font=F_CAP)
        ty = y_base + i * 62
        d.text(((W - tw) / 2, ty), txt, font=F_CAP, fill=(*c, 255), stroke_width=6, stroke_fill=(14, 10, 6, 245))


def draw_progress(d, prog):
    d.rectangle([0, H - 10, W, H], fill=(16, 12, 8, 185))
    pw = int(W * max(0.0, min(1.0, prog)))
    if pw > 0:
        d.rectangle([0, H - 10, pw, H], fill=(*GOLD, 255))


def draw_demo_note(d):
    nt = "Stylized Concept Comparison · Test in Iris/OptiFine"
    tw = d.textlength(nt, font=F_MONO)
    d.rounded_rectangle([(W - tw) / 2 - 20, 1768, (W + tw) / 2 + 20, 1806], radius=10, fill=(14, 12, 10, 175))
    d.text(((W - tw) / 2, 1775), nt, font=F_MONO, fill=(235, 222, 198, 220))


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
    S1_T = sc["as_s1"]["start"]
    S2_T = sc["as_s2"]["start"]
    S3_T = sc["as_s3"]["start"]
    S4_T = sc["as_s4"]["start"]
    S5_T = sc["as_s5"]["start"]
    TOTAL = tm["total_dur"]

    print(f"Loaded ApexShade timings: TOTAL={TOTAL:.2f}s | {tm['engine']}")

    # Matched pixel-aligned ON / OFF pairs!
    river_on = fit_cover(Image.open(RIVER_ON).convert("RGB"), W, H)
    river_off = make_flat_vanilla_pair(river_on)

    cave_on = fit_cover(Image.open(CAVE_ON).convert("RGB"), W, H)
    cave_off = make_flat_vanilla_pair(cave_on)

    forest_on = fit_cover(Image.open(FOREST_ON).convert("RGB"), W, H)
    forest_off = make_flat_vanilla_pair(forest_on)

    bg_profiles = river_on.filter(ImageFilter.GaussianBlur(radius=14)).convert("RGBA")
    bg_profiles = Image.alpha_composite(bg_profiles, Image.new("RGBA", (W, H), (14, 10, 6, 158)))

    bg_cta = cave_on.filter(ImageFilter.GaussianBlur(radius=15)).convert("RGBA")
    bg_cta = Image.alpha_composite(bg_cta, Image.new("RGBA", (W, H), (12, 10, 8, 170)))

    # Hexagonal icon scaled cleanly (preserve hexagon silhouette cleanly with soft alpha rounded frame)
    raw_ico = Image.open(ICON_PATH).convert("RGBA").resize((410, 410), Image.Resampling.LANCZOS)
    mask = Image.new("L", (410, 410), 0)
    ImageDraw.Draw(mask).rounded_rectangle([8, 8, 402, 402], radius=68, fill=255)
    mod_icon = Image.new("RGBA", (410, 410), (0, 0, 0, 0))
    mod_icon.paste(raw_ico, (0, 0), mask)

    # Golden dust motes floating softly upward
    motes = [(RNG.uniform(40, W - 40), RNG.uniform(0, H), RNG.uniform(30, 85), RNG.uniform(4, 11)) for _ in range(42)]

    total_frames = int(TOTAL * FPS)
    print(f"Rendering {total_frames} frames ({TOTAL:.2f}s @ {FPS}fps, ApexShade Split-Screen)...")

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
        int((S1_T + sc["as_s1"]["dur"] * 0.50) * FPS): "s1_hook",
        int((S2_T + sc["as_s2"]["dur"] * 0.42) * FPS): "s2_slider",
        int((S2_T + sc["as_s2"]["dur"] * 0.85) * FPS): "s2_full_on",
        int((S3_T + sc["as_s3"]["dur"] * 0.50) * FPS): "s3_dual_split",
        int((S4_T + sc["as_s4"]["dur"] * 0.55) * FPS): "s4_profiles",
        int((S5_T + 0.85) * FPS): "s5_cta",
    }
    qa_imgs = {}
    first_rgb = None
    loop_fade = 0.40

    for fidx in range(total_frames):
        t = fidx / FPS
        prog = t / TOTAL

        # ---- SCENE 1: 50/50 HOOK (FLAT VANILLA vs GOLDEN RTX LITE) ----
        if t < S2_T:
            local = t - S1_T
            # Gentle breathing slider near center
            sx = int(W * (0.50 + 0.08 * math.sin(local * 2.2)))
            im = river_off.copy()
            im.paste(river_on.crop((sx, 0, W, H)), (sx, 0))
            im = im.convert("RGBA")
            d = ImageDraw.Draw(im)
            for mx, my0, mspd, msz in motes:
                my = (my0 - t * mspd) % H
                if mx > sx:
                    d.ellipse([mx - msz, my - msz, mx + msz, my + msz], fill=(*GOLD, 165))
            draw_slider_line(d, sx)
            draw_side_tags(d, "OFF", "APEXSHADE")
            draw_clean_caption(d, *CAPTIONS["as_s1"])
            draw_demo_note(d)
            draw_progress(d, prog)

        # ---- SCENE 2: FULL SWEEPING SLIDER REVEAL (LEFT -> RIGHT -> LEFT) ----
        elif t < S3_T:
            local = t - S2_T
            u = local / sc["as_s2"]["dur"]
            # Sweep smoothly from 82% -> 14% -> 46% showing dramatic live difference!
            if u < 0.48:
                k = u / 0.48
                e = k * k * (3 - 2 * k)
                frac = 0.82 - 0.68 * e
            elif u < 0.82:
                k = (u - 0.48) / 0.34
                e = k * k * (3 - 2 * k)
                frac = 0.14 + 0.56 * e
            else:
                k = (u - 0.82) / 0.18
                e = k * k * (3 - 2 * k)
                frac = 0.70 - 0.60 * e
            sx = max(4, min(W - 4, int(W * frac)))
            im = river_off.copy()
            im.paste(river_on.crop((sx, 0, W, H)), (sx, 0))
            im = im.convert("RGBA")
            d = ImageDraw.Draw(im)
            for mx, my0, mspd, msz in motes:
                my = (my0 - t * mspd) % H
                if mx > sx:
                    d.ellipse([mx - msz, my - msz, mx + msz, my + msz], fill=(*GOLD, 185))
            draw_slider_line(d, sx)
            draw_side_tags(d, "VANILLA", "GOLDEN RTX")
            draw_clean_caption(d, *CAPTIONS["as_s2"])
            draw_demo_note(d)
            draw_progress(d, prog)

        # ---- SCENE 3: DUAL TOP/BOTTOM SPLIT (WARM CAVE TORCH + SUNLIT SHADOWS) ----
        elif t < S4_T:
            local = t - S3_T
            u = local / sc["as_s3"]["dur"]
            sx = int(W * (0.50 - 0.34 * math.sin(u * math.pi)))
            im = Image.new("RGBA", (W, H), (0, 0, 0, 255))

            # Top half: Cave warm torchlight
            top_h = H // 2
            t_off = cave_off.crop((0, 320, W, 320 + top_h))
            t_on = cave_on.crop((0, 320, W, 320 + top_h))
            top = t_off.copy()
            top.paste(t_on.crop((sx, 0, W, top_h)), (sx, 0))
            im.paste(top, (0, 0))

            # Bottom half: Sunlit forest waving shadows
            b_off = forest_off.crop((0, 360, W, 360 + top_h))
            b_on = forest_on.crop((0, 360, W, 360 + top_h))
            bot = b_off.copy()
            bot.paste(b_on.crop((W - sx, 0, W, top_h)), (W - sx, 0))
            im.paste(bot, (0, top_h))

            d = ImageDraw.Draw(im)
            d.rectangle([0, top_h - 4, W, top_h + 4], fill=(*GOLD, 255))
            d.rectangle([sx - 3, 0, sx + 3, top_h], fill=(255, 245, 215, 240))
            d.rectangle([W - sx - 3, top_h, W - sx + 3, H], fill=(255, 245, 215, 240))

            d.rounded_rectangle([36, 98, 415, 152], radius=12, fill=(22, 16, 10, 224), outline=(*AMBER, 240), width=2)
            d.text((58, 110), "WARM TORCHLIGHT", font=F_BADGE, fill=(*GOLD, 255))
            d.rounded_rectangle([36, top_h + 32, 405, top_h + 86], radius=12, fill=(22, 16, 10, 224), outline=(*AQUA, 240), width=2)
            d.text((58, top_h + 44), "SOFT PCF SHADOWS", font=F_BADGE, fill=(*AQUA, 255))

            draw_clean_caption(d, *CAPTIONS["as_s3"], col=AQUA)
            draw_demo_note(d)
            draw_progress(d, prog)

        # ---- SCENE 4: 3-COLUMN PROFILE CARDS (POTATO / BALANCED / HIGH) ----
        elif t < S5_T:
            local = t - S4_T
            im = bg_profiles.copy()
            d = ImageDraw.Draw(im)

            hdr = "3 BUILT-IN PROFILES"
            d.text(((W - d.textlength(hdr, font=F_HEAD)) / 2, 235), hdr, font=F_HEAD, fill=(*CREAM, 255))
            d.line([(290, 304), (W - 290, 304)], fill=(*GOLD, 230), width=3)

            cards = [
                ("POTATO", "Ultra Fast", "512 Shadows Off\nBloom & Rays Off\nMax Low-End FPS", (155, 242, 155), 0.10),
                ("BALANCED", "Default", "1024 Soft Shadows\nWaving Flora\nWater Ripples", GOLD, 0.55),
                ("HIGH", "RTX Lite", "2048 Crisp Shadows\nSun Rays + Bloom\nACES Filmic", (255, 148, 72), 1.00),
            ]
            cw = 304
            gap = 24
            sx0 = (W - (3 * cw + 2 * gap)) // 2
            active = min(2, int(local / max(0.7, sc["as_s4"]["dur"] / 3.0)))

            for i, (name, sub, desc, col, dly) in enumerate(cards):
                x0 = sx0 + i * (cw + gap)
                sel = (i == active)
                y0 = 400 - (26 if sel else 0)
                h = 540 + (32 if sel else 0)
                d.rounded_rectangle([x0, y0, x0 + cw, y0 + h], radius=26,
                                    fill=(28, 22, 14, 240 if sel else 198),
                                    outline=(*col, 255 if sel else 150),
                                    width=6 if sel else 3)
                d.text((x0 + (cw - d.textlength(name, font=F_SUB)) / 2, y0 + 48), name, font=F_SUB, fill=(*col, 255))
                d.rounded_rectangle([x0 + 42, y0 + 108, x0 + cw - 42, y0 + 150], radius=12, fill=(*col, 48), outline=(*col, 200), width=2)
                d.text((x0 + (cw - d.textlength(sub, font=F_MONO)) / 2, y0 + 116), sub, font=F_MONO, fill=(*CREAM, 255))
                for li, line in enumerate(desc.split("\n")):
                    d.text((x0 + (cw - d.textlength(line, font=F_SMALL)) / 2, y0 + 218 + li * 62), line, font=F_SMALL, fill=(238, 232, 220, 245))
                if sel:
                    dot = "● ACTIVE"
                    d.text((x0 + (cw - d.textlength(dot, font=F_MONO)) / 2, y0 + h - 68), dot, font=F_MONO, fill=(*col, 255))

            badge = "Iris Shaders  ·  OptiFine  ·  MC 1.20 – 26.4.1"
            d.rounded_rectangle([(W - d.textlength(badge, font=F_SMALL) - 56) / 2, 1085, (W + d.textlength(badge, font=F_SMALL) + 56) / 2, 1148], radius=20, fill=(26, 20, 12, 228), outline=(*GOLD, 210), width=2)
            d.text(((W - d.textlength(badge, font=F_SMALL)) / 2, 1102), badge, font=F_SMALL, fill=(*CREAM, 255))

            draw_clean_caption(d, *CAPTIONS["as_s4"])
            draw_progress(d, prog)

        # ---- SCENE 5: WARM GOLDEN END-CARD (106 BPM PULSE) ----
        else:
            local = t - S5_T
            im = bg_cta.copy()
            d = ImageDraw.Draw(im)

            for mx, my0, mspd, msz in motes:
                my = (my0 - t * mspd * 0.7) % H
                d.ellipse([mx - msz, my - msz, mx + msz, my + msz], fill=(*GOLD, 165))

            pulse = 1.0 + 0.025 * math.sin(local * math.pi * 2 * (106.0 / 60.0))
            sz = int(410 * pulse)
            ico = mod_icon.resize((sz, sz), Image.Resampling.LANCZOS)
            gr = int(252 * pulse)
            d.ellipse([W // 2 - gr, 580 - gr, W // 2 + gr, 580 + gr], outline=(*GOLD, 165), width=6)
            im.paste(ico, (W // 2 - sz // 2, 580 - sz // 2), ico)

            t1 = "APEXSHADE"
            d.text(((W - d.textlength(t1, font=F_TITLE)) / 2, 882), t1, font=F_TITLE, fill=(*CREAM, 255), stroke_width=4, stroke_fill=(14, 10, 6, 220))
            t2 = "Ultra-Lite Golden RTX Shaders"
            d.text(((W - d.textlength(t2, font=F_SUB)) / 2, 982), t2, font=F_SUB, fill=(*GOLD, 255))
            t3 = "by Apex Abhi  ·  Iris & OptiFine  ·  1.20 – 26.4.1"
            d.text(((W - d.textlength(t3, font=F_SMALL)) / 2, 1048), t3, font=F_SMALL, fill=(232, 222, 206, 245))

            # Golden outline glass CTA button (distinct from orange ApexVein & emerald Doomsday!)
            d.rounded_rectangle([145, 1148, W - 145, 1264], radius=58, fill=(*GOLD, 255), outline=(255, 250, 232, 255), width=4)
            ct = "GET ON CURSEFORGE"
            d.text(((W - d.textlength(ct, font=F_HEAD)) / 2, 1179), ct, font=F_HEAD, fill=(28, 18, 6, 255))

            pid = "CurseForge Shaders · Project ID: 1930211"
            d.text(((W - d.textlength(pid, font=F_MONO)) / 2, 1308), pid, font=F_MONO, fill=(242, 226, 194, 240))

            draw_clean_caption(d, *CAPTIONS["as_s5"])
            draw_progress(d, prog)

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

    order = ["s1_hook", "s2_slider", "s2_full_on", "s3_dual_split", "s4_profiles", "s5_cta"]
    sheet = Image.new("RGB", (320 * len(order), 569))
    for i, k in enumerate(order):
        if k in qa_imgs:
            sheet.paste(qa_imgs[k].resize((320, 569), Image.Resampling.LANCZOS), (i * 320, 0))
    sheet.save(args.qa, "JPEG", quality=92)

    mb = args.out.stat().st_size / (1024 * 1024)
    print(f"DONE APEXSHADE SPLIT: {args.out} ({mb:.2f} MB, {TOTAL:.2f}s, {total_frames} frames in {time.time()-t0:.1f}s)")
    print(f"QA SHEET: {args.qa}")


if __name__ == "__main__":
    main()
