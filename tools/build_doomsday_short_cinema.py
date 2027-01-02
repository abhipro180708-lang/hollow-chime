#!/usr/bin/env python3
"""Doomsday Menu Short — Cinematic Before-vs-After Reveal Format (1080x1920 @ 30 FPS).

Deliberately distinct visual format from ApexVein (action-shatter) & ApexBoost (preset deck):
  - Serif movie-trailer typography (no chunky neon pill boxes, no gaming hotbar, no orange bar)
  - Moody dark-emerald atmosphere & slow floating emerald spores
  - Classic vanilla -> Doomsday emerald laser-wipe reveal using REAL mod preview artwork
  - Top/bottom Java Fabric + Bedrock .mcpack split showcase
  - Subtle bottom cinema fade subtitles synced to Abhi's close-mic expressive voiceover
  - 100% copyright-safe (zero Marvel / Avengers / Doctor Doom / MCU references)
"""
import argparse
import json
import math
import random
import subprocess
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

W, H = 1080, 1920
FPS = 30

ROOT = Path("/home/antigravity/hollow-chime")
WORK = ROOT / "shorts" / "doomsday"
ART = Path("/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/86ea8178-76aa-4e9e-ba29-27cb380e2294")

VANILLA_IMG = ART / "doomsday_s1_vanilla_1798881453480.jpg"
KNIGHT_BG = ART / "doomsday_bg_art_1798623256828.jpg"
JAVA_PREVIEW = ROOT / "doomsday-menu-26" / "preview" / "doomsday_menu_preview.png"
BEDROCK_PREVIEW = ROOT / "bedrock" / "doomsday-menu" / "doomsday_bedrock_preview.png"
ICON_PATH = Path("/home/antigravity/upload/doomsday_menu_icon_512.png")

TIMINGS_JSON = WORK / "dm_abhi_timings.json"
MIXED_WAV = WORK / "dm_abhi_mixed.wav"
OUT_MP4 = WORK / "DoomsdayMenu_CinemaReveal_ABHI_1080x1920.mp4"
QA_PATH = WORK / "doomsday_cinema_qa.jpg"

FONT_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONT_SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

F_EPIC = ImageFont.truetype(FONT_SERIF, 82)
F_HEAD = ImageFont.truetype(FONT_SERIF, 48)
F_SUB_T = ImageFont.truetype(FONT_SANS, 28)
F_CAP = ImageFont.truetype(FONT_SANS, 44)
F_CARD = ImageFont.truetype(FONT_SANS, 30)
F_SMALL = ImageFont.truetype(FONT_SANS, 25)
F_MONO = ImageFont.truetype(FONT_MONO, 24)

EMERALD = (62, 242, 148)
EMERALD_SOFT = (158, 255, 202)
RNG = random.Random(1919466)

CAPTIONS = {
    "dm_s1": [
        "Wahi purana boring",
        "Minecraft Home Screen?",
    ],
    "dm_s2": [
        "Ab dekho...",
        "DOOMSDAY MENU!",
    ],
    "dm_s3": [
        "Dark Emerald Vibe · Ambient Audio",
        "1-Click Theme ON / OFF",
    ],
    "dm_s4": [
        "Java Fabric + Bedrock .mcpack",
        "Dono Editions Ready!",
    ],
    "dm_s5": [
        "Abhi CurseForge se",
        "Download karo!",
    ],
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


def fit_contain_card(im, cw, ch):
    src = im.convert("RGB")
    sw, sh = src.size
    scale = min(cw / sw, ch / sh)
    nw, nh = int(sw * scale), int(sh * scale)
    return src.resize((nw, nh), Image.Resampling.LANCZOS)


def draw_tracked(d, text, y, font, fill, tracking=6):
    widths = [d.textlength(ch, font=font) for ch in text]
    tw = sum(widths) + tracking * max(0, len(text) - 1)
    x = (W - tw) / 2
    for ch, cw in zip(text, widths):
        d.text((x + 2, y + 2), ch, font=font, fill=(0, 0, 0, 195))
        d.text((x, y), ch, font=font, fill=fill)
        x += cw + tracking


def draw_cinema_frame(d, accent=EMERALD):
    # Thin elegant letterbox cinema accents top & bottom
    d.rectangle([0, 0, W, 118], fill=(4, 9, 7, 238))
    d.rectangle([0, H - 118, W, H], fill=(4, 9, 7, 238))
    d.line([(96, 118), (W - 96, 118)], fill=(*accent, 155), width=2)
    d.line([(96, H - 118), (W - 96, H - 118)], fill=(*accent, 155), width=2)


def draw_cinema_subtitle(d, lines, alpha=1.0):
    a = int(255 * max(0.0, min(1.0, alpha)))
    # Soft gradient dark backing strip above bottom letterbox
    y0 = 1495
    d.rounded_rectangle([74, y0, W - 74, y0 + 188], radius=22, fill=(5, 11, 8, int(192 * alpha)), outline=(*EMERALD, int(90 * alpha)), width=2)
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=F_CAP)
        ty = y0 + (34 if len(lines) == 2 else 66) + i * 62
        col = (242, 250, 245, a) if i == 0 else (*EMERALD_SOFT, a)
        d.text(((W - tw) / 2 + 2, ty + 3), ln, font=F_CAP, fill=(0, 0, 0, int(215 * alpha)))
        d.text(((W - tw) / 2, ty), ln, font=F_CAP, fill=col)


def draw_vanilla_menu_ui(d, alpha=1.0):
    a = int(255 * alpha)
    title = "MINECRAFT"
    tw = d.textlength(title, font=F_EPIC)
    d.text(((W - tw) / 2 + 4, 495), title, font=F_EPIC, fill=(45, 45, 45, int(210 * alpha)))
    d.text(((W - tw) / 2, 490), title, font=F_EPIC, fill=(224, 224, 224, a))
    for i, lbl in enumerate(("Singleplayer", "Multiplayer", "Minecraft Realms", "Options...")):
        by = 710 + i * 98
        d.rectangle([240, by, W - 240, by + 74], fill=(118, 118, 118, int(215 * alpha)), outline=(40, 40, 40, a), width=3)
        d.line([(243, by + 3), (W - 243, by + 3)], fill=(185, 185, 185, int(220 * alpha)), width=3)
        lw = d.textlength(lbl, font=F_CARD)
        d.text(((W - lw) / 2, by + 20), lbl, font=F_CARD, fill=(246, 246, 246, a))
    tag = "BEFORE  ·  DEFAULT VANILLA MENU"
    tw2 = d.textlength(tag, font=F_SUB_T)
    d.rounded_rectangle([(W - tw2) / 2 - 28, 220, (W + tw2) / 2 + 28, 276], radius=10, fill=(24, 26, 28, int(215 * alpha)), outline=(195, 200, 205, int(200 * alpha)), width=2)
    d.text(((W - tw2) / 2, 232), tag, font=F_SUB_T, fill=(232, 236, 240, a))


def build_doomsday_backdrop(knight_src):
    bg = fit_cover(knight_src.convert("RGB"), W, H)
    bg = bg.filter(ImageFilter.GaussianBlur(radius=16))
    bg = ImageEnhance.Brightness(bg).enhance(0.42)
    return bg.convert("RGBA")


def build_doomsday_screen_frame(java_prev, backdrop):
    """Compose clean full-height vertical showcase of the real Doomsday Java Menu preview."""
    base = backdrop.copy()
    card = fit_contain_card(java_prev, 1004, 620)
    cx = (W - card.width) // 2
    cy = 570
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.rounded_rectangle([cx - 10, cy - 10, cx + card.width + 10, cy + card.height + 10], radius=22, outline=(*EMERALD, 150), width=16)
    glow = glow.filter(ImageFilter.GaussianBlur(radius=18))
    base = Image.alpha_composite(base, glow)
    base.paste(card, (cx, cy))
    d = ImageDraw.Draw(base)
    d.rounded_rectangle([cx - 3, cy - 3, cx + card.width + 3, cy + card.height + 3], radius=16, outline=(*EMERALD, 255), width=4)
    draw_tracked(d, "AFTER  ·  DOOMSDAY MENU", 232, F_SUB_T, (*EMERALD_SOFT, 255), tracking=5)
    draw_tracked(d, "THE EMERALD REIGN", 1255, F_HEAD, (242, 252, 246, 255), tracking=6)
    d.line([(290, 1326), (W - 290, 1326)], fill=(*EMERALD, 210), width=3)
    draw_tracked(d, "CUSTOM TITLE SCREEN · AUDIO · GLASS UI", 1352, F_SMALL, (*EMERALD_SOFT, 235), tracking=3)
    return base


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
    S1_T = sc["dm_s1"]["start"]
    S2_T = sc["dm_s2"]["start"]
    S3_T = sc["dm_s3"]["start"]
    S4_T = sc["dm_s4"]["start"]
    S5_T = sc["dm_s5"]["start"]
    WIPE_T = tm["wipe_t"]
    TOTAL = tm["total_dur"]

    print(f"Loaded Doomsday timings: TOTAL={TOTAL:.2f}s | {tm['engine']}")

    vanilla_src = fit_cover(Image.open(VANILLA_IMG).convert("RGB"), int(W * 1.18), int(H * 1.18))
    vanilla_src = ImageEnhance.Color(vanilla_src).enhance(0.84)
    knight_raw = Image.open(KNIGHT_BG).convert("RGB")
    java_prev = Image.open(JAVA_PREVIEW).convert("RGB")
    bed_full = Image.open(BEDROCK_PREVIEW).convert("RGB")
    # Crop just the clean preview window inside the Bedrock overview sheet!
    bw, bh = bed_full.size
    bed_prev = bed_full.crop((int(bw * 0.03), int(bh * 0.21), int(bw * 0.65), int(bh * 0.84)))

    backdrop = build_doomsday_backdrop(knight_raw)
    after_frame = build_doomsday_screen_frame(java_prev, backdrop)

    # Pre-scale knight art for heroic close-up Ken Burns pan
    knight_tall = fit_cover(knight_raw.crop((0, 0, int(knight_raw.width * 0.60), knight_raw.height)), int(W * 1.24), int(H * 1.24))

    raw_icon = Image.open(ICON_PATH).convert("RGBA").resize((420, 420), Image.Resampling.LANCZOS)
    mask = Image.new("L", (420, 420), 0)
    ImageDraw.Draw(mask).ellipse([10, 10, 410, 410], fill=255)
    mod_icon = Image.new("RGBA", (420, 420), (0, 0, 0, 0))
    mod_icon.paste(raw_icon, (0, 0), mask)

    spores = [(RNG.uniform(40, W - 40), RNG.uniform(120, H - 120), RNG.uniform(28, 72), RNG.uniform(3, 9), RNG.uniform(0.4, 1.0)) for _ in range(54)]

    total_frames = int(TOTAL * FPS)
    print(f"Rendering {total_frames} frames ({TOTAL:.2f}s @ {FPS}fps, Doomsday Cinema Reveal)...")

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
        int((S1_T + sc["dm_s1"]["dur"] * 0.45) * FPS): "s1_vanilla",
        int((WIPE_T + 0.30) * FPS): "s2_wipe",
        int((S2_T + sc["dm_s2"]["dur"] * 0.72) * FPS): "s2_after",
        int((S3_T + sc["dm_s3"]["dur"] * 0.55) * FPS): "s3_knight",
        int((S4_T + sc["dm_s4"]["dur"] * 0.55) * FPS): "s4_split",
        int((S5_T + 0.90) * FPS): "s5_cta",
    }
    qa_imgs = {}
    first_rgb = None
    loop_fade = 0.45

    for fidx in range(total_frames):
        t = fidx / FPS
        prog = t / TOTAL

        # ---- SCENE 1: CLASSIC BORING VANILLA HOME SCREEN ----
        if t < S2_T:
            local = t - S1_T
            u = local / sc["dm_s1"]["dur"]
            ox = int((vanilla_src.width - W) * (0.35 + u * 0.25))
            oy = int((vanilla_src.height - H) * 0.42)
            im = vanilla_src.crop((ox, oy, ox + W, oy + H)).convert("RGBA")
            im = Image.alpha_composite(im, Image.new("RGBA", (W, H), (10, 14, 18, 42)))
            d = ImageDraw.Draw(im)
            draw_vanilla_menu_ui(d, 0.96)
            draw_cinema_frame(d, (165, 178, 175))
            draw_cinema_subtitle(d, CAPTIONS["dm_s1"], min(1.0, local / 0.35))

        # ---- SCENE 2: EMERALD LASER WIPE REVEAL ----
        elif t < S3_T:
            local = t - S2_T
            ox = int((vanilla_src.width - W) * 0.62)
            oy = int((vanilla_src.height - H) * 0.42)
            van_im = vanilla_src.crop((ox, oy, ox + W, oy + H)).convert("RGBA")
            van_d = ImageDraw.Draw(van_im)
            draw_vanilla_menu_ui(van_d, 0.90)

            w_dur = 0.65
            wu = max(0.0, min(1.0, (t - WIPE_T) / w_dur))
            ease = wu * wu * (3 - 2 * wu)
            wipe_y = int(ease * H)

            im = van_im.copy()
            if wipe_y > 0:
                slice_after = after_frame.crop((0, 0, W, wipe_y))
                im.paste(slice_after, (0, 0))

            d = ImageDraw.Draw(im)
            for sx, sy0, sspd, ssz, sa in spores:
                sy = (sy0 - t * sspd) % H
                if sy < wipe_y:
                    d.ellipse([sx - ssz, sy - ssz, sx + ssz, sy + ssz], fill=(*EMERALD, int(170 * sa)))

            if 0.0 < wu < 1.0:
                # Glowing horizontal emerald laser beam sweeping down
                d.rectangle([0, wipe_y - 18, W, wipe_y + 18], fill=(*EMERALD, 95))
                d.rectangle([0, wipe_y - 5, W, wipe_y + 5], fill=(215, 255, 232, 245))

            if 0 <= t - WIPE_T < 0.25:
                fa = int(95 * (1 - (t - WIPE_T) / 0.25))
                im = Image.alpha_composite(im, Image.new("RGBA", (W, H), (*EMERALD, fa)))
                d = ImageDraw.Draw(im)

            draw_cinema_frame(d)
            draw_cinema_subtitle(d, CAPTIONS["dm_s2"], min(1.0, local / 0.30))

        # ---- SCENE 3: CLOSE-UP KNIGHT PAN + FEATURE STRIPS ----
        elif t < S4_T:
            local = t - S3_T
            u = local / sc["dm_s3"]["dur"]
            ox = int((knight_tall.width - W) * (0.28 + u * 0.22))
            oy = int((knight_tall.height - H) * (0.14 + u * 0.16))
            im = knight_tall.crop((ox, oy, ox + W, oy + H)).convert("RGBA")
            im = Image.alpha_composite(im, Image.new("RGBA", (W, H), (4, 10, 7, 88)))
            d = ImageDraw.Draw(im)

            for sx, sy0, sspd, ssz, sa in spores:
                sy = (sy0 - t * sspd) % H
                sx_w = sx + math.sin(t * 1.4 + sy0 * 0.02) * 18
                d.ellipse([sx_w - ssz, sy - ssz, sx_w + ssz, sy + ssz], fill=(*EMERALD, int(185 * sa)))

            draw_tracked(d, "KEY FEATURES", 205, F_SUB_T, (*EMERALD_SOFT, 255), tracking=8)
            d.line([(360, 252), (W - 360, 252)], fill=(*EMERALD, 190), width=2)

            feats = [
                (0.20, "DARK EMERALD THEME", "1-click Theme ON / OFF toggle", 965),
                (0.95, "ORIGINAL AMBIENT AUDIO", "Built-in Audio ON / OFF button", 1120),
                (1.70, "100% COPYRIGHT-SAFE", "Original art, sound & clean code", 1275),
            ]
            for delay, title, sub, yy in feats:
                fa = max(0.0, min(1.0, (local - delay) / 0.35))
                if fa > 0:
                    slide = int((1 - fa) * 32)
                    d.rounded_rectangle([88, yy + slide, W - 88, yy + 124 + slide], radius=16, fill=(6, 16, 12, int(218 * fa)), outline=(*EMERALD, int(225 * fa)), width=3)
                    d.rectangle([88, yy + 22 + slide, 98, yy + 102 + slide], fill=(*EMERALD, int(255 * fa)))
                    d.text((130, yy + 22 + slide), title, font=F_CARD, fill=(242, 252, 246, int(255 * fa)))
                    d.text((130, yy + 68 + slide), sub, font=F_SMALL, fill=(*EMERALD_SOFT, int(225 * fa)))

            draw_cinema_frame(d)
            draw_cinema_subtitle(d, CAPTIONS["dm_s3"], min(1.0, local / 0.32))

        # ---- SCENE 4: JAVA FABRIC + BEDROCK .MCPACK SPLIT SHOWCASE ----
        elif t < S5_T:
            local = t - S4_T
            im = backdrop.copy()
            d = ImageDraw.Draw(im)

            for sx, sy0, sspd, ssz, sa in spores[:30]:
                sy = (sy0 - t * sspd) % H
                d.ellipse([sx - ssz, sy - ssz, sx + ssz, sy + ssz], fill=(*EMERALD, int(140 * sa)))

            draw_tracked(d, "DUAL EDITION RELEASE", 174, F_SUB_T, (*EMERALD_SOFT, 255), tracking=6)

            # Top panel: Java Fabric
            j_card = fit_contain_card(java_prev, 932, 470)
            jx, jy = (W - j_card.width) // 2, 285
            im.paste(j_card, (jx, jy))
            d.rounded_rectangle([jx - 3, jy - 3, jx + j_card.width + 3, jy + j_card.height + 3], radius=14, outline=(*EMERALD, 255), width=4)
            jtag = "JAVA FABRIC  ·  MC 1.21.8 – 26.4.1"
            d.rounded_rectangle([jx + 18, jy - 44, jx + d.textlength(jtag, font=F_MONO) + 52, jy - 6], radius=10, fill=(6, 26, 18, 245), outline=(*EMERALD, 245), width=2)
            d.text((jx + 35, jy - 39), jtag, font=F_MONO, fill=(*EMERALD_SOFT, 255))

            # Bottom panel: Bedrock .mcpack
            b_card = fit_contain_card(bed_prev, 932, 470)
            bx, by = (W - b_card.width) // 2, 875
            im.paste(b_card, (bx, by))
            d.rounded_rectangle([bx - 3, by - 3, bx + b_card.width + 3, by + b_card.height + 3], radius=14, outline=(*EMERALD, 255), width=4)
            btag = "BEDROCK .MCPACK  ·  REALM & ACHIEVEMENT SAFE"
            d.rounded_rectangle([bx + 18, by - 44, bx + d.textlength(btag, font=F_MONO) + 52, by - 6], radius=10, fill=(6, 26, 18, 245), outline=(*EMERALD, 245), width=2)
            d.text((bx + 35, by - 39), btag, font=F_MONO, fill=(*EMERALD_SOFT, 255))

            draw_cinema_frame(d)
            draw_cinema_subtitle(d, CAPTIONS["dm_s4"], min(1.0, local / 0.30))

        # ---- SCENE 5: MOODY EMERALD TRAILER END-CARD ----
        else:
            local = t - S5_T
            im = backdrop.copy()
            d = ImageDraw.Draw(im)

            for sx, sy0, sspd, ssz, sa in spores:
                sy = (sy0 - t * sspd * 0.8) % H
                d.ellipse([sx - ssz, sy - ssz, sx + ssz, sy + ssz], fill=(*EMERALD, int(175 * sa)))

            pulse = 1.0 + 0.025 * math.sin(local * math.pi * 2 * (96.0 / 60.0))
            sz = int(410 * pulse)
            ico = mod_icon.resize((sz, sz), Image.Resampling.LANCZOS)
            gr = int(260 * pulse)
            d.ellipse([W // 2 - gr, 560 - gr, W // 2 + gr, 560 + gr], outline=(*EMERALD, 170), width=6)
            d.ellipse([W // 2 - gr + 24, 560 - gr + 24, W // 2 + gr - 24, 560 + gr - 24], fill=(8, 36, 24, 130))
            im.paste(ico, (W // 2 - sz // 2, 560 - sz // 2), ico)

            draw_tracked(d, "DOOMSDAY", 870, F_EPIC, (244, 252, 247, 255), tracking=12)
            d.line([(230, 976), (W - 230, 976)], fill=(*EMERALD, 225), width=3)
            draw_tracked(d, "THE EMERALD REIGN", 1002, F_SUB_T, (*EMERALD_SOFT, 255), tracking=8)
            by = "by Apex Abhi  ·  Java & Bedrock"
            d.text(((W - d.textlength(by, font=F_SMALL)) / 2, 1072), by, font=F_SMALL, fill=(205, 225, 214, 255))

            # Dark-emerald glass CTA button (distinct from orange pills!)
            d.rounded_rectangle([165, 1170, W - 165, 1280], radius=18, fill=(10, 48, 32, 245), outline=(*EMERALD, 255), width=4)
            ct = "GET ON CURSEFORGE"
            d.text(((W - d.textlength(ct, font=F_HEAD)) / 2, 1196), ct, font=F_HEAD, fill=(242, 255, 248, 255))

            ids = "Java ID: 1919466   ·   Bedrock ID: 1919501"
            d.text(((W - d.textlength(ids, font=F_MONO)) / 2, 1326), ids, font=F_MONO, fill=(176, 214, 194, 255))

            draw_cinema_frame(d)
            draw_cinema_subtitle(d, CAPTIONS["dm_s5"], min(1.0, local / 0.30))

        # Subtle bottom emerald timeline hairline
        pw = int(W * max(0.0, min(1.0, prog)))
        d.rectangle([0, H - 6, pw, H], fill=(*EMERALD, 255))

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

    order = ["s1_vanilla", "s2_wipe", "s2_after", "s3_knight", "s4_split", "s5_cta"]
    sheet = Image.new("RGB", (320 * len(order), 569))
    for i, k in enumerate(order):
        if k in qa_imgs:
            sheet.paste(qa_imgs[k].resize((320, 569), Image.Resampling.LANCZOS), (i * 320, 0))
    sheet.save(args.qa, "JPEG", quality=92)

    mb = args.out.stat().st_size / (1024 * 1024)
    print(f"DONE DOOMSDAY CINEMA: {args.out} ({mb:.2f} MB, {TOTAL:.2f}s, {total_frames} frames in {time.time()-t0:.1f}s)")
    print(f"QA SHEET: {args.qa}")


if __name__ == "__main__":
    main()
