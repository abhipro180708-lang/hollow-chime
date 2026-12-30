#!/usr/bin/env python3
"""Prepare Doomsday Menu mod assets from our 100% original generated widescreen hero art,
plus custom metallic DOOMSDAY logo, 512x512 icon, synthesized cinematic .ogg drone,
and a 1280x720 Minecraft Title Screen preview mockup.
"""
import math
import struct
import subprocess
import wave
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERO_JPG = Path("/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/86ea8178-76aa-4e9e-ba29-27cb380e2294/doomsday_bg_art_1798623256828.jpg")
OUT = Path("/home/antigravity/hollow-chime/doomsday-menu-26/src/main/resources/assets/doomsdaymenu")
TEX = OUT / "textures/gui"
SND = OUT / "sounds"
PREVIEW_DIR = Path("/home/antigravity/hollow-chime/doomsday-menu-26/preview")
TEX.mkdir(parents=True, exist_ok=True)
SND.mkdir(parents=True, exist_ok=True)
PREVIEW_DIR.mkdir(parents=True, exist_ok=True)

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"


def build_background():
    src = Image.open(HERO_JPG).convert("RGBA")
    W, H = 1920, 1080
    # Center-crop/cover to exact 16:9 1920x1080
    sw, sh = src.size
    scale = max(W / sw, H / sh)
    nw, nh = int(sw * scale), int(sh * scale)
    src = src.resize((nw, nh), Image.LANCZOS)
    x0 = (nw - W) // 2
    y0 = (nh - H) // 2
    bg = src.crop((x0, y0, x0 + W, y0 + H))

    # Subtle contrast polish + faint atmospheric emerald mist on right panel behind buttons
    bg = ImageEnhance.Contrast(bg).enhance(1.06)
    mist = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    md = ImageDraw.Draw(mist)
    md.ellipse([980, 120, 2100, 1040], fill=(16, 98, 56, 46))
    md.ellipse([1160, 260, 1860, 880], fill=(32, 168, 92, 28))
    mist = mist.filter(ImageFilter.GaussianBlur(radius=90))
    bg = Image.alpha_composite(bg, mist)

    # Subtle dark bottom/edge vignette
    vig = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    for y in range(180):
        a = int(125 * (1 - y / 180))
        vd.line([(0, H - 1 - y), (W, H - 1 - y)], fill=(0, 4, 3, a))
    bg = Image.alpha_composite(bg, vig)

    # Save as crisp RGBA PNG (small/fast load in Minecraft TextureManager)
    bg.convert("RGB").save(TEX / "doomsday_bg.png", optimize=True)
    print("Saved doomsday_bg.png", (TEX / "doomsday_bg.png").stat().st_size, "bytes")
    return bg


def build_icon():
    src = Image.open(HERO_JPG).convert("RGBA")
    sw, sh = src.size
    # Tight dramatic square crop centered on the hooded iron visor & glowing emerald eye
    side = int(sh * 0.88)
    cx = int(sw * 0.31)
    cy = int(sh * 0.45)
    x0 = max(0, min(sw - side, cx - side // 2))
    y0 = max(0, min(sh - side, cy - side // 2))
    crop = src.crop((x0, y0, x0 + side, y0 + side)).resize((512, 512), Image.LANCZOS)
    crop = ImageEnhance.Contrast(crop).enhance(1.12)

    # Subtle emerald rim glow + sleek metallic frame
    frame = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    fd = ImageDraw.Draw(frame)
    fd.rectangle([0, 0, 511, 511], outline=(42, 228, 128, 255), width=14)
    fd.rectangle([16, 16, 495, 495], outline=(230, 204, 118, 210), width=4)
    # Corner accent ticks
    for x, y, dx, dy in [(28, 28, 1, 1), (483, 28, -1, 1), (28, 483, 1, -1), (483, 483, -1, -1)]:
        fd.line([(x, y), (x + dx * 36, y)], fill=(120, 255, 180, 240), width=5)
        fd.line([(x, y), (x, y + dy * 36)], fill=(120, 255, 180, 240), width=5)
    icon = Image.alpha_composite(crop, frame)
    icon.save(OUT / "icon.png", optimize=True)
    print("Saved icon.png", (OUT / "icon.png").stat().st_size, "bytes")
    return icon


def build_logo():
    W, H = 1024, 240
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    f_main = ImageFont.truetype(FONT_SERIF_BOLD, 122)
    f_sub = ImageFont.truetype(FONT_BOLD, 24)

    title = "DOOMSDAY"
    tb = d.textbbox((0, 0), title, font=f_main)
    tw = tb[2] - tb[0]
    tx = (W - tw) // 2
    ty = 26

    # Glowing emerald halo behind letters
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.text((tx, ty), title, font=f_main, fill=(28, 245, 130, 220), stroke_width=9, stroke_fill=(16, 205, 108, 210))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=14))
    im = Image.alpha_composite(im, glow)

    # Dark metallic extrusion + crisp brushed-silver face + emerald bevel outline
    d = ImageDraw.Draw(im)
    for off in range(7, 0, -1):
        d.text((tx + off, ty + off), title, font=f_main, fill=(6, 16, 13, 235))
    d.text((tx, ty), title, font=f_main, fill=(236, 244, 240, 255), stroke_width=3, stroke_fill=(38, 210, 120, 255))

    # Subtle top-half steel gleam sheen
    gleam = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gld = ImageDraw.Draw(gleam)
    gld.rectangle([tx, ty + 40, tx + tw, ty + 52], fill=(210, 255, 225, 48))
    im = Image.alpha_composite(im, gleam)

    # Subtitle bar with emerald hairlines
    d = ImageDraw.Draw(im)
    sub = "T H E   E M E R A L D   R E I G N"
    sb = d.textbbox((0, 0), sub, font=f_sub)
    sw = sb[2] - sb[0]
    sx = (W - sw) // 2
    sy = 178
    d.line([(92, sy + 14), (sx - 24, sy + 14)], fill=(58, 232, 138, 225), width=3)
    d.line([(sx + sw + 24, sy + 14), (W - 92, sy + 14)], fill=(58, 232, 138, 225), width=3)
    d.text((sx + 2, sy + 2), sub, font=f_sub, fill=(4, 12, 10, 240))
    d.text((sx, sy), sub, font=f_sub, fill=(236, 208, 122, 255))

    im.save(TEX / "doomsday_logo.png", optimize=True)
    print("Saved doomsday_logo.png", (TEX / "doomsday_logo.png").stat().st_size, "bytes")
    return im


def build_theme_ogg():
    """Synthesize a seamless 16s dark cinematic D-minor ambient drone."""
    sr = 22050
    dur = 16.0
    n = int(sr * dur)
    wav_path = SND / "_tmp_theme.wav"
    ogg_path = SND / "doomsday_theme.ogg"

    chords = [
        (73.42, 146.83, 220.00, 261.63),  # Dm
        (58.27, 116.54, 174.61, 233.08),  # Bb
        (49.00, 146.83, 196.00, 233.08),  # Gm
        (55.00, 110.00, 164.81, 207.65),  # A
    ]
    samples = bytearray()
    for i in range(n):
        t = i / sr
        seg = int(t // 4.0) % 4
        lt = t % 4.0
        env = 0.85 + 0.15 * math.sin(math.tau * t / 8.0)
        if lt < 0.35:
            prev = chords[(seg - 1) % 4]
            w = lt / 0.35
            freqs = [prev[k] * (1 - w) + chords[seg][k] for k in range(4)]
        else:
            freqs = chords[seg]
        v = (
            0.38 * math.sin(math.tau * freqs[0] * t)
            + 0.18 * math.sin(math.tau * freqs[1] * t)
            + 0.14 * math.sin(math.tau * (freqs[2] * 1.003) * t)
            + 0.12 * math.sin(math.tau * (freqs[2] * 0.997) * t)
            + 0.08 * math.sin(math.tau * freqs[3] * t)
        )
        pt = t % 2.0
        pulse = math.exp(-pt * 4.2) * 0.20 * math.sin(math.tau * 55.0 * t)
        bt = t % 8.0
        bell = math.exp(-bt * 0.85) * 0.11 * (math.sin(math.tau * 587.33 * t) + 0.5 * math.sin(math.tau * 880.0 * t))
        edge = min(1.0, t / 0.45, (dur - t) / 0.45)
        sample = max(-0.92, min(0.92, (v * env * 0.44 + pulse + bell) * edge))
        samples.extend(struct.pack("<h", int(sample * 32767)))

    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(bytes(samples))

    subprocess.run(["oggenc", "-Q", "-q", "4", "-o", str(ogg_path), str(wav_path)], check=True)
    wav_path.unlink(missing_ok=True)
    print("Saved doomsday_theme.ogg", ogg_path.stat().st_size, "bytes")


def build_mockup(bg, logo):
    W, H = 1280, 720
    shot = bg.resize((W, H), Image.LANCZOS).convert("RGBA")
    d = ImageDraw.Draw(shot)

    # Paste DOOMSDAY logo cleanly over the dark right half!
    lw = 540
    lh = int(lw * logo.height / logo.width)
    logo_r = logo.resize((lw, lh), Image.LANCZOS)
    rx = 665
    shot.paste(logo_r, (rx, 92), logo_r)

    # Subtle glowing emerald splash badge
    f_splash = ImageFont.truetype(FONT_MONO, 16)
    f_btn = ImageFont.truetype(FONT_BOLD, 18)
    f_small = ImageFont.truetype(FONT_BOLD, 13)
    d.text((rx + 150, 234), "THE EMERALD REIGN BEGINS", font=f_splash, fill=(104, 255, 172, 235))

    # Draw sleek right-aligned dark obsidian + emerald-bordered Minecraft menu buttons
    bx, bw, bh, gap = 755, 360, 48, 14
    by0 = 290
    labels = ["Singleplayer", "Multiplayer", "Minecraft Realms"]
    for i, text in enumerate(labels):
        y = by0 + i * (bh + gap)
        hover = i == 0
        fill = (16, 48, 32, 215) if hover else (8, 16, 15, 195)
        outline = (92, 255, 168, 255) if hover else (46, 188, 110, 200)
        d.rounded_rectangle([bx, y, bx + bw, y + bh], radius=6, fill=fill, outline=outline, width=2)
        if hover:
            d.rectangle([bx + 4, y + 6, bx + 9, y + bh - 6], fill=(110, 255, 176, 255))
        tb = d.textbbox((0, 0), text, font=f_btn)
        d.text((bx + (bw - (tb[2] - tb[0])) // 2, y + 13), text, font=f_btn, fill=(238, 252, 244, 255))

    # Bottom row: Options / Quit Game
    y_bot = by0 + 3 * (bh + gap) + 12
    for j, text in enumerate(["Options...", "Quit Game"]):
        sx = bx + j * (bw // 2 + 7)
        sw = bw // 2 - 7
        d.rounded_rectangle([sx, y_bot, sx + sw, y_bot + bh], radius=6, fill=(8, 16, 15, 195), outline=(46, 188, 110, 190), width=2)
        tb = d.textbbox((0, 0), text, font=f_btn)
        d.text((sx + (sw - (tb[2] - tb[0])) // 2, y_bot + 13), text, font=f_btn, fill=(230, 245, 236, 255))

    # Top-right compact Theme & Audio toggle chips
    d.rounded_rectangle([W - 246, 18, W - 132, 46], radius=5, fill=(8, 20, 16, 205), outline=(58, 224, 132, 210), width=1)
    d.text((W - 230, 24), "Theme: ON", font=f_small, fill=(110, 255, 178, 255))
    d.rounded_rectangle([W - 122, 18, W - 18, 46], radius=5, fill=(8, 20, 16, 205), outline=(58, 224, 132, 210), width=1)
    d.text((W - 108, 24), "Audio: ON", font=f_small, fill=(110, 255, 178, 255))

    # Subtle bottom-left / bottom-right footer text
    d.text((18, H - 28), "Doomsday Menu v1.0.0  •  By Apex Abhi", font=f_small, fill=(140, 220, 174, 210))
    d.text((W - 285, H - 28), "Minecraft 26.x  •  Fabric Client Mod", font=f_small, fill=(160, 182, 170, 200))

    out_p = PREVIEW_DIR / "doomsday_menu_preview.png"
    shot.convert("RGB").save(out_p, optimize=True)
    print("Saved preview mockup", out_p.stat().st_size, "bytes")


if __name__ == "__main__":
    bg = build_background()
    build_icon()
    logo = build_logo()
    build_theme_ogg()
    build_mockup(bg, logo)
