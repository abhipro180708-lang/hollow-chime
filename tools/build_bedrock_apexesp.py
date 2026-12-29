#!/usr/bin/env python3
"""Build 100% original ApexESP Bedrock v1.0.0 (.mcpack) with 2 subpacks,
crisp procedural pixel-art pack_icon.png (256x256), avatar_512.png (512x512),
and apexesp_bedrock_preview.png.
"""
import json
import os
import zipfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path("/home/antigravity/hollow-chime/bedrock/apexesp")
OUT_DIR.mkdir(parents=True, exist_ok=True)
PACK_PATH = OUT_DIR / "ApexESP-Bedrock-1.0.0.mcpack"

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

# Exact colors matching ApexESPState.java
COLORS = {
    "chest": (255, 69, 0, 255),        # #FF4500 Orange-Red
    "trapped": (255, 30, 30, 255),     # Crimson Trapped Chest
    "ender": (186, 85, 211, 255),      # #BA55D3 Orchid Purple
    "barrel": (210, 105, 30, 255),     # #D2691E Bronze-Amber
    "shulker": (255, 20, 147, 255),    # #FF1493 Hot Pink
    "spawner": (255, 0, 85, 255),      # #FF0055 Neon Magenta-Red
    "player": (0, 229, 255, 255),      # #00E5FF Cyan
    "hostile": (255, 51, 51, 255),     # #FF3333 Red
    "passive": (52, 255, 51, 255),     # #34FF33 Green
}

SHULKER_FILLS = {
    "undyed": (148, 103, 148),
    "white": (228, 228, 228),
    "orange": (234, 126, 53),
    "magenta": (189, 78, 180),
    "light_blue": (66, 175, 218),
    "yellow": (245, 204, 48),
    "lime": (122, 198, 42),
    "pink": (242, 138, 172),
    "gray": (72, 76, 82),
    "silver": (150, 150, 146),
    "cyan": (26, 136, 146),
    "purple": (118, 42, 162),
    "blue": (50, 62, 156),
    "brown": (116, 74, 42),
    "green": (82, 108, 42),
    "red": (156, 38, 36),
    "black": (34, 34, 42),
}


def draw_bordered_block(base_rgb, border_rgba, inner_accent=None, pattern="solid", size=16):
    im = Image.new("RGBA", (size, size), (*base_rgb, 235))
    px = im.load()
    br, bg, bb, ba = border_rgba
    for y in range(size):
        for x in range(size):
            # Subtle pixel texture inside
            n = ((x * 37 + y * 17) % 15) - 7
            px[x, y] = (
                max(0, min(255, base_rgb[0] + n)),
                max(0, min(255, base_rgb[1] + n)),
                max(0, min(255, base_rgb[2] + n)),
                245,
            )
            if pattern == "planks" and y in (4, 8, 12):
                px[x, y] = (max(0, base_rgb[0] - 25), max(0, base_rgb[1] - 25), max(0, base_rgb[2] - 25), 255)
            elif pattern == "grid":
                if x % 4 == 0 or y % 4 == 0:
                    px[x, y] = (br, bg, bb, 255)
            # Crisp 2px glowing frame
            if x in (0, size - 1) or y in (0, size - 1):
                px[x, y] = (br, bg, bb, ba)
            elif x in (1, size - 2) or y in (1, size - 2):
                px[x, y] = (min(255, br + 30), min(255, bg + 30), min(255, bb + 30), 220)
    if inner_accent:
        d = ImageDraw.Draw(im)
        for rx0, ry0, rx1, ry1, col in inner_accent:
            d.rectangle([rx0, ry0, rx1, ry1], fill=col)
    return im


def make_spawner_tex(size=16):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = im.load()
    neon = COLORS["spawner"]
    bright = (255, 130, 175, 255)
    for y in range(size):
        for x in range(size):
            edge = x in (0, 1, size - 2, size - 1) or y in (0, 1, size - 2, size - 1)
            bars = (x in (5, 10) or y in (5, 10)) and (1 < x < size - 2 and 1 < y < size - 2)
            if edge:
                px[x, y] = bright if (x in (0, size - 1) and y in (0, size - 1)) else neon
            elif bars:
                px[x, y] = (255, 50, 120, 235)
    # Glowing core diamond
    d = ImageDraw.Draw(im)
    d.rectangle([6, 6, 9, 9], fill=(255, 220, 235, 235))
    return im


def make_chest_atlas(base_rgb, border_rgba, latch_rgba, is_double=False):
    # Standard Bedrock chest atlas: 64x64 (single) or 128x64 (double)
    w = 128 if is_double else 64
    im = Image.new("RGBA", (w, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    br, bg, bb, ba = border_rgba
    inner = (*base_rgb, 255)
    # Paint the entire lid & base UV regions cleanly with glowing borders
    rects = (
        [(14, 0, 74, 19), (0, 14, 88, 33), (0, 33, 88, 43)]
        if is_double
        else [(14, 0, 42, 14), (0, 14, 56, 19), (14, 19, 42, 33), (0, 33, 56, 43)]
    )
    for r in rects:
        d.rectangle(r, fill=inner, outline=(br, bg, bb, ba), width=2)
    # Sub-panel borders for crisp front/back/side faces
    face_w = 30 if is_double else 14
    for fx in (0, face_w, face_w * 2, face_w * 3):
        if fx + face_w <= w:
            d.rectangle([fx, 14, fx + face_w - 1, 18], outline=(br, bg, bb, 255))
            d.rectangle([fx, 33, fx + face_w - 1, 42], outline=(br, bg, bb, 255))
    # Bright clasp / latch
    d.rectangle([1, 0, 5, 4], fill=latch_rgba, outline=(255, 255, 255, 255))
    return im


def make_transparent_filler(border_rgba=(60, 70, 90, 65), size=16):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, size - 1, size - 1], outline=border_rgba)
    return im


def make_pack_icon(size=256):
    # Crisp procedural radar/ESP icon on dark slate canvas (16x16 pixel grid scaled nearest)
    g = 32
    im = Image.new("RGBA", (g, g), (10, 13, 22, 255))
    d = ImageDraw.Draw(im)
    # Subtle grid lines
    for i in range(0, g, 4):
        d.line([(i, 0), (i, g)], fill=(20, 30, 48, 255))
        d.line([(0, i), (g, i)], fill=(20, 30, 48, 255))
    # Outer cyan frame
    d.rectangle([0, 0, g - 1, g - 1], outline=(0, 229, 255, 255), width=2)
    # 3D wireframe ESP boxes (orange chest, red hostile, green passive, cyan player)
    d.rectangle([4, 15, 13, 25], fill=(40, 18, 8, 230), outline=(255, 69, 0, 255), width=2)     # Chest
    d.rectangle([6, 19, 11, 20], fill=(255, 215, 90, 255))
    d.rectangle([18, 6, 26, 16], fill=(42, 10, 16, 230), outline=(255, 51, 51, 255), width=2)   # Hostile
    d.rectangle([20, 9, 21, 10], fill=(255, 240, 240, 255))
    d.rectangle([23, 9, 24, 10], fill=(255, 240, 240, 255))
    d.rectangle([17, 19, 27, 27], fill=(32, 10, 42, 230), outline=(186, 85, 211, 255), width=2) # Ender
    # Tracer lines converging to bottom-center reticle
    cx, cy = 16, 14
    d.line([(cx, cy), (8, 20)], fill=(255, 120, 40, 220))
    d.line([(cx, cy), (22, 11)], fill=(255, 80, 80, 220))
    d.line([(cx, cy), (22, 23)], fill=(210, 120, 255, 220))
    # Bright cyan crosshair in center
    d.rectangle([cx - 1, cy - 1, cx + 1, cy + 1], fill=(0, 229, 255, 255))
    return im.resize((size, size), Image.NEAREST)


def make_preview(out_path):
    W, H = 960, 540
    im = Image.new("RGBA", (W, H), (11, 14, 24, 255))
    d = ImageDraw.Draw(im)
    # Header bar
    d.rectangle([0, 0, W, 92], fill=(16, 22, 38, 255))
    d.line([(0, 92), (W, 92)], fill=(0, 229, 255, 255), width=3)
    f_title = ImageFont.truetype(FONT_BOLD, 34)
    f_sub = ImageFont.truetype(FONT_BOLD, 17)
    f_lbl = ImageFont.truetype(FONT_MONO, 15)
    f_note = ImageFont.truetype(FONT_BOLD, 14)

    icon = make_pack_icon(68)
    im.paste(icon, (24, 12))
    d.text((108, 18), "APEXESP BEDROCK v1.0.0", font=f_title, fill=(235, 250, 255, 255))
    d.text((108, 58), "High-Contrast Storage & Spawner Outlines  -  Realm & Achievement Friendly (.mcpack)", font=f_sub, fill=(0, 229, 255, 255))

    # Showcase 6 highlighted blocks
    items = [
        ("CHEST", draw_bordered_block((142, 86, 36), COLORS["chest"], [(6, 6, 9, 9, (255, 225, 110, 255))], "planks"), "#FF4500"),
        ("TRAPPED", draw_bordered_block((138, 72, 32), COLORS["trapped"], [(6, 6, 9, 9, (255, 80, 60, 255))], "planks"), "#FF1E1E"),
        ("ENDER", draw_bordered_block((28, 38, 42), COLORS["ender"], [(5, 6, 10, 9, (220, 140, 255, 255))]), "#BA55D3"),
        ("BARREL", draw_bordered_block((118, 82, 46), COLORS["barrel"], [(4, 5, 11, 6, (255, 175, 90, 255)), (4, 10, 11, 11, (255, 175, 90, 255))], "planks"), "#D2691E"),
        ("SHULKER", draw_bordered_block((148, 103, 148), COLORS["shulker"]), "#FF1493"),
        ("SPAWNER", make_spawner_tex(), "#FF0055"),
    ]
    start_x = 46
    gap = 148
    for i, (name, tex, hexcol) in enumerate(items):
        bx = start_x + i * gap
        by = 140
        d.rounded_rectangle([bx - 10, by - 10, bx + 114, by + 165], radius=10, fill=(18, 25, 42, 255), outline=(45, 62, 92, 255), width=2)
        im.paste(tex.resize((104, 104), Image.NEAREST), (bx, by), tex.resize((104, 104), Image.NEAREST))
        d.text((bx + 6, by + 114), name, font=f_lbl, fill=(240, 245, 255, 255))
        d.text((bx + 6, by + 136), hexcol, font=f_lbl, fill=COLORS[name.lower()])

    # Two subpack mode cards
    cards = [
        (46, 340, 464, 488, (0, 229, 255, 255), "SUBPACK 1 (DEFAULT): GLOW OUTLINES",
         ["Crisp neon frames on Chests, Barrels, Ender", "Chests, all 16 Shulkers & Mob Spawners.", "Natural terrain - zero visual clutter."]),
        (496, 340, 914, 488, (255, 0, 85, 255), "SUBPACK 2: STORAGE X-RAY ASSIST",
         ["Adds faint transparent wireframe stone,", "deepslate, dirt & netherrack textures so", "hidden bases & spawners stand out fast."]),
    ]
    for x0, y0, x1, y1, col, title, lines in cards:
        d.rounded_rectangle([x0, y0, x1, y1], radius=12, fill=(17, 23, 38, 255), outline=col, width=2)
        d.text((x0 + 18, y0 + 18), title, font=f_lbl, fill=col)
        for li, line in enumerate(lines):
            d.text((x0 + 18, y0 + 52 + li * 26), "- " + line, font=f_note, fill=(215, 225, 240, 255))

    d.text((46, 505), "100% Original Pixel Art - By Apex Abhi - Pure Bedrock .mcpack (no Java 3D wall-piercing tracer lines).", font=ImageFont.truetype(FONT_BOLD, 13), fill=(140, 160, 190, 255))
    im.save(out_path)


def png_bytes(im):
    from io import BytesIO
    buf = BytesIO()
    im.save(buf, format="PNG")
    return buf.getvalue()


def main():
    icon_256 = make_pack_icon(256)
    avatar_512 = make_pack_icon(512)
    icon_256.save(OUT_DIR / "pack_icon.png")
    avatar_512.save(OUT_DIR / "avatar_512.png")
    make_preview(OUT_DIR / "apexesp_bedrock_preview.png")

    manifest = {
        "format_version": 2,
        "header": {
            "name": "ApexESP Bedrock v1.0.0",
            "description": "High-contrast neon outlines on Chests, Barrels, Ender Chests, all Shulkers & Mob Spawners + optional Storage X-Ray subpack! Realm & Achievement friendly. By Apex Abhi.",
            "uuid": "5b7c1a94-3e2d-4c8f-9a1b-7d6e4f2c8031",
            "version": [1, 0, 0],
            "min_engine_version": [1, 20, 0],
        },
        "modules": [
            {
                "type": "resources",
                "uuid": "c41e82d0-7a93-4b51-8f2c-1e9d4b6a7052",
                "version": [1, 0, 0],
            }
        ],
        "subpacks": [
            {
                "folder_name": "glow_outlines",
                "name": "Glow Outlines (Safe Default)",
                "memory_tier": 1,
            },
            {
                "folder_name": "storage_xray",
                "name": "Storage X-Ray Assist (Transparent Terrain)",
                "memory_tier": 1,
            },
        ],
        "metadata": {
            "authors": ["Apex Abhi"],
            "license": "MIT",
        },
    }

    # Build core glowing container & spawner textures (apply in both subpacks)
    files = {
        "manifest.json": json.dumps(manifest, indent=2).encode(),
        "pack_icon.png": png_bytes(icon_256),
        # Chests (Bedrock entity texture atlas)
        "textures/entity/chest/normal.png": png_bytes(make_chest_atlas((142, 86, 36), COLORS["chest"], (255, 225, 110, 255), False)),
        "textures/entity/chest/double_normal.png": png_bytes(make_chest_atlas((142, 86, 36), COLORS["chest"], (255, 225, 110, 255), True)),
        "textures/entity/chest/trapped.png": png_bytes(make_chest_atlas((138, 72, 32), COLORS["trapped"], (255, 90, 70, 255), False)),
        "textures/entity/chest/trapped_double.png": png_bytes(make_chest_atlas((138, 72, 32), COLORS["trapped"], (255, 90, 70, 255), True)),
        "textures/entity/chest/ender.png": png_bytes(make_chest_atlas((28, 38, 42), COLORS["ender"], (220, 140, 255, 255), False)),
        # Barrels
        "textures/blocks/barrel_side.png": png_bytes(draw_bordered_block((118, 82, 46), COLORS["barrel"], [(0, 4, 15, 5, (255, 175, 90, 255)), (0, 11, 15, 12, (255, 175, 90, 255))], "planks")),
        "textures/blocks/barrel_top.png": png_bytes(draw_bordered_block((126, 88, 50), COLORS["barrel"], [(6, 6, 9, 9, (255, 195, 110, 255))], "planks")),
        "textures/blocks/barrel_top_open.png": png_bytes(draw_bordered_block((60, 42, 24), COLORS["barrel"], [(3, 3, 12, 12, (40, 28, 16, 255))])),
        "textures/blocks/barrel_bottom.png": png_bytes(draw_bordered_block((108, 74, 40), COLORS["barrel"], pattern="planks")),
        # Mob spawner
        "textures/blocks/mob_spawner.png": png_bytes(make_spawner_tex()),
        # Subtle glow hint inside glow_outlines subpack README
        "subpacks/glow_outlines/README.txt": b"Default safe mode: keeps terrain vanilla while outlining Chests, Barrels, Ender Chests, all Shulkers & Mob Spawners.\n",
    }

    # All 17 shulker box top textures
    for name, rgb in SHULKER_FILLS.items():
        shulker_tex = png_bytes(draw_bordered_block(rgb, COLORS["shulker"]))
        files[f"textures/blocks/shulker_top_{name}.png"] = shulker_tex

    # Subpack 2: transparent wireframe terrain for spotting hidden bases/spawners
    filler_blocks = [
        "stone", "cobblestone", "stone_granite", "stone_diorite", "stone_andesite",
        "deepslate/deepslate", "deepslate/cobbled_deepslate", "deepslate/tuff",
        "dirt", "coarse_dirt", "grass_side_carried", "grass_top", "sand", "gravel",
        "netherrack", "basalt_side", "basalt_top", "blackstone", "end_stone",
        "sandstone_normal", "sandstone_top", "sandstone_bottom", "clay",
        "soul_sand", "soul_soil", "dripstone_block", "calcite",
    ]
    wire = png_bytes(make_transparent_filler((60, 120, 150, 58)))
    for b in filler_blocks:
        files[f"subpacks/storage_xray/textures/blocks/{b}.png"] = wire

    with zipfile.ZipFile(PACK_PATH, "w", zipfile.ZIP_DEFLATED) as zf:
        for rel, data in sorted(files.items()):
            zf.writestr(rel, data)

    print(f"Built {PACK_PATH} ({PACK_PATH.stat().st_size} bytes, {len(files)} files)")


if __name__ == "__main__":
    main()
