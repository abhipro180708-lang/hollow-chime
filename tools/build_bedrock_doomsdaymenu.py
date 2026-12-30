#!/usr/bin/env python3
"""Build Doomsday Menu Bedrock v1.0.0 (.mcpack) Resource Pack.
100% original copyright-safe dark-emerald multiverse theme:
- Full 6-face title screen panorama (textures/ui/panorama_0..5.png)
- Custom metallic DOOMSDAY title logo (textures/ui/title.png)
- Original synthesized ambient menu drone (sounds/music/menu/menu1.ogg + sound_definitions.json)
- Sleek dark-obsidian + emerald 9-slice UI button textures
- Realm & Achievement friendly (pure Resource Pack, format_version: 2, min_engine_version: [1, 20, 0])
- pack_icon.png (256x256), avatar_512.png (512x512), doomsday_bedrock_preview.png (960x540)
"""
import json
import zipfile
from io import BytesIO
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO = Path("/home/antigravity/hollow-chime")
JAVA_ASSETS = REPO / "doomsday-menu-26/src/main/resources/assets/doomsdaymenu"
OUT_DIR = REPO / "bedrock/doomsday-menu"
OUT_DIR.mkdir(parents=True, exist_ok=True)
PACK_PATH = OUT_DIR / "DoomsdayMenu-Bedrock-1.0.0.mcpack"

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"


def png_bytes(im):
    buf = BytesIO()
    im.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def make_panorama_faces():
    bg = Image.open(JAVA_ASSETS / "textures/gui/doomsday_bg.png").convert("RGBA")
    S = 1024
    # Front face (panorama_0): square framing of the dramatic hooded iron visor + glowing emerald eye
    sw, sh = bg.size
    crop_w = int(sh * 1.15)
    x0 = max(0, min(sw - crop_w, int(sw * 0.04)))
    p0 = bg.crop((x0, 0, x0 + crop_w, sh)).resize((S, S), Image.LANCZOS)

    # Dark obsidian-emerald storm canvas for side/back/top/bottom faces
    def dark_storm(glow_pos=None, bottom=False):
        im = Image.new("RGBA", (S, S), (4, 9, 9, 255))
        d = ImageDraw.Draw(im)
        for y in range(S):
            t = y / S
            g = int(12 + (24 * (1 - abs(t - 0.52) * 2) if not bottom else 6))
            b = int(10 + (16 * (1 - abs(t - 0.52) * 2) if not bottom else 6))
            d.line([(0, y), (S, y)], fill=(4, g, b, 255))
        if glow_pos:
            gx, gy, gr, ga = glow_pos
            gl = Image.new("RGBA", (S, S), (0, 0, 0, 0))
            gd = ImageDraw.Draw(gl)
            gd.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], fill=(24, 175, 96, ga))
            gl = gl.filter(ImageFilter.GaussianBlur(radius=95))
            im = Image.alpha_composite(im, gl)
        if bottom:
            for k in range(0, S, 128):
                d.line([(k, 0), (k, S)], fill=(20, 92, 56, 48), width=2)
                d.line([(0, k), (S, k)], fill=(20, 92, 56, 48), width=2)
        return im

    p1 = dark_storm((120, 480, 420, 52))
    p2 = dark_storm((512, 500, 460, 40))
    p3 = dark_storm((904, 480, 420, 52))
    p4 = dark_storm((512, 512, 360, 28))
    p5 = dark_storm(None, bottom=True)

    # Blend subtle vertical seam match on p0 right/left edges so camera pan feels smooth
    fade = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fade)
    for x in range(120):
        a = int(235 * (1 - x / 120))
        fd.line([(x, 0), (x, S)], fill=(4, 10, 10, a))
        fd.line([(S - 1 - x, 0), (S - 1 - x, S)], fill=(4, 10, 10, a))
    p0 = Image.alpha_composite(p0, fade)

    return [p0, p1, p2, p3, p4, p5]


def make_ui_button(fill_rgba, border_rgba, accent=False, size=(32, 32)):
    w, h = size
    im = Image.new("RGBA", (w, h), fill_rgba)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, w - 1, h - 1], outline=border_rgba, width=2)
    if accent:
        d.rectangle([2, 3, 4, h - 4], fill=(114, 255, 180, 255))
    return im


def make_preview(icon_512, out_path):
    W, H = 960, 540
    bg_preview = Image.open(REPO / "doomsday-menu-26/preview/doomsday_menu_preview.png").convert("RGBA")
    im = Image.new("RGBA", (W, H), (8, 12, 12, 255))
    d = ImageDraw.Draw(im)
    # Header
    d.rectangle([0, 0, W, 92], fill=(10, 20, 16, 255))
    d.line([(0, 92), (W, 92)], fill=(58, 232, 138, 255), width=3)
    f_title = ImageFont.truetype(FONT_BOLD, 32)
    f_sub = ImageFont.truetype(FONT_BOLD, 15)
    f_lbl = ImageFont.truetype(FONT_MONO, 14)
    f_note = ImageFont.truetype(FONT_BOLD, 13)

    im.paste(icon_512.resize((68, 68), Image.LANCZOS), (24, 12))
    d.text((108, 18), "DOOMSDAY MENU BEDROCK v1.0.0", font=f_title, fill=(238, 252, 244, 255))
    d.text((108, 58), "Dark-Emerald Multiverse Home Screen Pack (.mcpack)  -  Realm & Achievement Friendly", font=f_sub, fill=(92, 248, 162, 255))

    # Show scaled hero shot inside crisp emerald frame
    shot = bg_preview.resize((576, 324), Image.LANCZOS)
    sd = ImageDraw.Draw(shot)
    sd.rectangle([420, 304, 574, 323], fill=(4, 10, 9, 240))
    sd.text((436, 307), "Bedrock Edition Preview", font=ImageFont.truetype(FONT_BOLD, 10), fill=(110, 255, 176, 245))
    d.rounded_rectangle([32, 118, 616, 450], radius=10, fill=(14, 24, 20, 255), outline=(58, 232, 138, 255), width=2)
    im.paste(shot, (36, 122))

    # Feature checklist card on right
    d.rounded_rectangle([640, 118, 928, 450], radius=10, fill=(11, 20, 17, 255), outline=(46, 188, 110, 220), width=2)
    d.text((660, 138), "INCLUDED IN .MCPACK", font=f_lbl, fill=(242, 215, 128, 255))
    items = [
        "6-Face Rotating Panorama",
        "  (Hooded Steel Knight Art)",
        "Custom DOOMSDAY Title Logo",
        "  (replaces classic banner)",
        "Dark-Emerald Glass Buttons",
        "  (normal + hover states)",
        "Original Ambient Menu Drone",
        "  (16s synthesized .ogg)",
        "Pure Resource Pack (.mcpack)",
        "  Realm & Achievement Safe!",
        "Min Engine: Bedrock 1.20+",
    ]
    for i, line in enumerate(items):
        col = (110, 255, 176, 255) if not line.startswith(" ") else (188, 214, 198, 255)
        prefix = "- " if not line.startswith(" ") else ""
        d.text((656, 172 + i * 24), prefix + line, font=f_note, fill=col)

    d.text((34, 476), "Note: Classic Bedrock UI applies panorama + logo + buttons. Newer OreUI screens may show partial styling.", font=f_note, fill=(156, 188, 170, 255))
    d.text((34, 502), "100% Original Audio & Code by Apex Abhi  -  AI-assisted hero art (copyright-safe, no trademarks).", font=f_note, fill=(132, 158, 144, 255))
    im.convert("RGB").save(out_path, optimize=True)


def main():
    icon_512 = Image.open(JAVA_ASSETS / "icon.png").convert("RGBA").resize((512, 512), Image.LANCZOS)
    icon_256 = icon_512.resize((256, 256), Image.LANCZOS)
    icon_256.save(OUT_DIR / "pack_icon.png", optimize=True)
    icon_512.save(OUT_DIR / "avatar_512.png", optimize=True)
    make_preview(icon_512, OUT_DIR / "doomsday_bedrock_preview.png")

    logo = Image.open(JAVA_ASSETS / "textures/gui/doomsday_logo.png").convert("RGBA")
    theme_ogg = (JAVA_ASSETS / "sounds/doomsday_theme.ogg").read_bytes()

    manifest = {
        "format_version": 2,
        "header": {
            "name": "Doomsday Menu Bedrock v1.0.0",
            "description": "Dark-emerald multiverse Title Screen panorama, metallic DOOMSDAY logo, sleek emerald buttons & original ambient drone! Realm & Achievement friendly. By Apex Abhi.",
            "uuid": "8c2f4a19-7d3e-4b65-a190-5e7c2d8f9041",
            "version": [1, 0, 0],
            "min_engine_version": [1, 20, 0],
        },
        "modules": [
            {
                "type": "resources",
                "uuid": "3f9a1d62-4e80-4c27-9b53-6a1e8c4d9042",
                "version": [1, 0, 0],
            }
        ],
        "metadata": {
            "authors": ["Apex Abhi"],
            "license": "MIT",
        },
    }

    sound_defs = {
        "format_version": "1.14.0",
        "sound_definitions": {
            "music.menu": {
                "category": "music",
                "sounds": [
                    {
                        "name": "sounds/music/menu/doomsday_theme",
                        "stream": True,
                        "volume": 0.45,
                        "load_on_low_memory": True,
                    }
                ],
            }
        },
    }

    btn_normal = png_bytes(make_ui_button((8, 18, 16, 210), (46, 188, 110, 220), accent=False))
    btn_hover = png_bytes(make_ui_button((18, 54, 36, 232), (100, 255, 173, 255), accent=True))
    btn_pressed = png_bytes(make_ui_button((10, 34, 24, 240), (140, 255, 195, 255), accent=True))
    nineslice = json.dumps({"nineslice_size": 4, "base_size": [32, 32]}, indent=2).encode()

    files = {
        "manifest.json": json.dumps(manifest, indent=2).encode(),
        "pack_icon.png": png_bytes(icon_256),
        "textures/ui/title.png": png_bytes(logo),
        "textures/ui/button_borderless_dark.png": btn_normal,
        "textures/ui/button_borderless_dark.json": nineslice,
        "textures/ui/button_borderless_darkhover.png": btn_hover,
        "textures/ui/button_borderless_darkhover.json": nineslice,
        "textures/ui/button_borderless_darkpressed.png": btn_pressed,
        "textures/ui/button_borderless_darkpressed.json": nineslice,
        "textures/ui/button_borderless_light.png": btn_normal,
        "textures/ui/button_borderless_light.json": nineslice,
        "textures/ui/button_borderless_lighthover.png": btn_hover,
        "textures/ui/button_borderless_lighthover.json": nineslice,
        "textures/ui/button_borderless_lightpressed.png": btn_pressed,
        "textures/ui/button_borderless_lightpressed.json": nineslice,
        "sounds/sound_definitions.json": json.dumps(sound_defs, indent=2).encode(),
        "sounds/music/menu/doomsday_theme.ogg": theme_ogg,
    }

    faces = make_panorama_faces()
    for idx, face in enumerate(faces):
        files[f"textures/ui/panorama_{idx}.png"] = png_bytes(face.convert("RGB"))

    with zipfile.ZipFile(PACK_PATH, "w", zipfile.ZIP_DEFLATED) as zf:
        for rel, data in sorted(files.items()):
            zf.writestr(rel, data)

    print(f"Built {PACK_PATH} ({PACK_PATH.stat().st_size} bytes, {len(files)} files)")


if __name__ == "__main__":
    main()
