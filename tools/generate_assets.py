#!/usr/bin/env python3
"""
Procedural 100% original pixel art generator for Hollow Chime (Fabric 1.21.1).
Generates:
- 16x16 tuning_chime.png (item)
- 16x16 hush_charm.png (item)
- 16x16 cracked_bell.png (block side)
- 16x16 cracked_bell_top.png (block top/bottom)
- 64x64 chime_wraith.png (custom entity skin matching ChimeWraithModel UVs)
- 512x512 icon.png (Modrinth / CurseForge / fabric.mod.json icon)
"""
import math
import os
import random
from PIL import Image, ImageDraw, ImageFilter

ROOT = "/home/antigravity/hollow-chime/src/main/resources/assets/hollowchime"
os.makedirs(f"{ROOT}/textures/item", exist_ok=True)
os.makedirs(f"{ROOT}/textures/block", exist_ok=True)
os.makedirs(f"{ROOT}/textures/entity", exist_ok=True)


def set_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def make_tuning_chime():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    # Palette: dark bronze outline, warm copper body, verdigris accent, glowing amethyst-cyan core
    O = (42, 24, 18, 255)
    C_DK = (118, 56, 32, 255)
    C_MD = (182, 96, 54, 255)
    C_HI = (232, 148, 92, 255)
    V_MD = (68, 138, 122, 255)
    A_DK = (108, 62, 178, 255)
    A_MD = (176, 128, 255, 255)
    A_GL = (224, 246, 255, 255)
    S_TR = (180, 172, 160, 255)

    # Diagonal hanging cord top-right
    for x, y in [(12, 1), (11, 2), (10, 3)]:
        set_px(img, x, y, S_TR)

    # Tuning chime handle (bottom-left to center)
    handle = [(3, 13), (4, 12), (5, 11), (6, 10)]
    for x, y in handle:
        set_px(img, x, y, O)
        set_px(img, x - 1, y, O)
        set_px(img, x, y + 1, O)
    set_px(img, 3, 13, C_DK)
    set_px(img, 4, 12, C_MD)
    set_px(img, 5, 11, C_HI)
    set_px(img, 6, 10, V_MD)
    set_px(img, 2, 14, C_DK)

    # Bell-fork cradle / U-prongs (curved around glowing amethyst clapper)
    prong_l = [(5, 9), (4, 8), (4, 7), (5, 6), (6, 5), (7, 4), (8, 3)]
    prong_r = [(7, 10), (8, 11), (9, 11), (10, 10), (11, 9), (12, 8), (13, 7)]
    for x, y in prong_l + prong_r:
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            if img.getpixel((x + dx, y + dy))[3] == 0:
                set_px(img, x + dx, y + dy, O)

    for i, (x, y) in enumerate(prong_l):
        col = C_HI if i in (2, 3, 5) else (V_MD if i == 4 else C_MD)
        set_px(img, x, y, col)
    for i, (x, y) in enumerate(prong_r):
        col = C_HI if i in (3, 4) else (C_DK if i in (0, 6) else C_MD)
        set_px(img, x, y, col)

    # Base bridge connecting prongs
    set_px(img, 6, 9, C_HI)
    set_px(img, 7, 9, C_MD)
    set_px(img, 7, 10, C_DK)

    # Glowing suspended amethyst-soul clapper orb inside the fork
    for (x, y), col in [
        ((8, 7), A_GL), ((9, 7), A_MD), ((8, 8), A_MD), ((9, 8), A_DK),
        ((7, 7), A_MD), ((8, 6), A_MD), ((10, 7), A_DK), ((9, 6), A_DK),
    ]:
        set_px(img, x, y, col)

    # Subtle glowing halo pixels
    for x, y in [(9, 5), (10, 6), (7, 8)]:
        if img.getpixel((x, y))[3] == 0:
            set_px(img, x, y, (176, 138, 255, 110))

    img.save(f"{ROOT}/textures/item/tuning_chime.png")


def make_hush_charm():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    O = (24, 24, 34, 255)
    W_DK = (58, 60, 78, 255)
    W_MD = (96, 100, 124, 255)
    W_HI = (142, 146, 174, 255)
    SIL = (196, 206, 224, 255)
    CYN = (128, 232, 238, 255)
    CYN_D = (56, 138, 154, 255)
    PUR = (166, 114, 235, 255)

    # Cord loop at top
    for x, y in [(6, 3), (7, 2), (8, 2), (9, 3), (7, 4), (8, 4)]:
        set_px(img, x, y, SIL)
    set_px(img, 7, 1, O)
    set_px(img, 8, 1, O)

    # Woven ash-cloth talisman diamond/pouch
    shape = {
        5: (6, 9),
        6: (5, 10),
        7: (4, 11),
        8: (4, 11),
        9: (5, 10),
        10: (5, 10),
        11: (6, 9),
        12: (6, 9),
    }
    for y, (x0, x1) in shape.items():
        set_px(img, x0 - 1, y, O)
        set_px(img, x1 + 1, y, O)
        for x in range(x0, x1 + 1):
            if y == 5 or (x == x0 and y <= 8):
                col = W_HI
            elif x >= x1 - 1 or y >= 11:
                col = W_DK
            else:
                col = W_MD
            set_px(img, x, y, col)

    # Top and bottom pouch outlines
    for x in range(6, 10):
        set_px(img, x, 4, O)
        set_px(img, x, 13, O)
    # Silver wrap band across waist
    for x in range(5, 11):
        set_px(img, x, 6, SIL)

    # Glowing hush sigil / eye-knot in center
    for (x, y), col in [
        ((7, 8), CYN), ((8, 8), CYN),
        ((7, 9), CYN_D), ((8, 9), PUR),
        ((6, 8), W_DK), ((9, 8), W_DK),
    ]:
        set_px(img, x, y, col)

    # Hanging tassel threads
    for x, y, col in [
        (6, 13, W_MD), (6, 14, W_DK),
        (8, 13, SIL), (8, 14, CYN_D),
        (9, 13, W_MD), (9, 14, W_DK),
    ]:
        set_px(img, x, y, col)

    img.save(f"{ROOT}/textures/item/hush_charm.png")


def make_cracked_bell_block():
    rng = random.Random(42)
    # Side texture: dark weathered bronze casing with verdigris edges & eerie hairline glowing crack
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 255))
    for y in range(16):
        for x in range(16):
            border = x in (0, 15) or y in (0, 15)
            rim = x in (1, 14) or y in (1, 14)
            band = y in (3, 12)
            noise = rng.randint(-10, 10)
            if border:
                r, g, b = 36 + noise // 2, 32 + noise // 2, 28 + noise // 2
            elif rim or band:
                # Subtle verdigris bronze trim
                v = (x + y) % 5 == 0
                if v:
                    r, g, b = 64 + noise, 116 + noise, 104 + noise
                else:
                    r, g, b = 104 + noise, 76 + noise, 50 + noise
            else:
                # Brushed hammered dark bronze
                streak = 6 if (y % 4 == 0 and x % 2 == 0) else 0
                r, g, b = 82 + noise + streak, 62 + noise + streak // 2, 42 + noise
            # Subtle arched bell-relief highlight in center
            if 4 <= x <= 11 and 4 <= y <= 11:
                if (x == 4 and y >= 6) or (x == 11 and y >= 6) or (y == 4 and 5 <= x <= 10):
                    r, g, b = r - 18, g - 16, b - 12
                elif x in (6, 7) and 5 <= y <= 10:
                    r, g, b = r + 14, g + 10, b + 6
            img.putpixel((x, y), (max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b)), 255))

    # Corner rivets
    for rx, ry in [(2, 2), (13, 2), (2, 13), (13, 13)]:
        img.putpixel((rx, ry), (168, 128, 78, 255))

    # Signature glowing hairline crack diagonally down center
    crack = [(8, 4), (8, 5), (7, 6), (7, 7), (8, 8), (9, 9), (8, 10), (8, 11)]
    for cx, cy in crack:
        img.putpixel((cx, cy), (18, 22, 28, 255))
        if 5 <= cy <= 10:
            img.putpixel((cx, cy), (124, 234, 240, 255))
            for dx, dy in [(-1, 0), (1, 0)]:
                px, py = cx + dx, cy + dy
                or_, og, ob, oa = img.getpixel((px, py))
                img.putpixel((px, py), (min(255, or_ + 10), min(255, og + 36), min(255, ob + 40), 255))

    img.save(f"{ROOT}/textures/block/cracked_bell.png")

    # Top texture: circular bronze bell crown with verdigris ring & faint cyan fracture
    top = Image.new("RGBA", (16, 16), (0, 0, 0, 255))
    for y in range(16):
        for x in range(16):
            noise = rng.randint(-8, 8)
            dist = math.hypot(x - 7.5, y - 7.5)
            if dist > 6.8:
                col = (38 + noise // 2, 34 + noise // 2, 30 + noise // 2)
            elif dist > 5.0:
                col = (68 + noise, 112 + noise, 98 + noise)
            elif dist > 2.2:
                col = (102 + noise, 76 + noise, 50 + noise)
            elif dist > 1.2:
                col = (54 + noise // 2, 42 + noise // 2, 32 + noise // 2)
            else:
                col = (132 + noise, 214 + noise, 220 + noise)
            top.putpixel((x, y), tuple(max(0, min(255, c)) for c in col) + (255,))
    for rx, ry in [(2, 2), (13, 2), (2, 13), (13, 13)]:
        top.putpixel((rx, ry), (156, 120, 74, 255))
    top.save(f"{ROOT}/textures/block/cracked_bell_top.png")


def fill_box_uv(img, u, v, w, h, d, fn):
    """Paints Minecraft standard cuboid UV region of size (2*(d+w), d+h) at (u, v)."""
    total_w = 2 * (d + w)
    total_h = d + h
    for py in range(total_h):
        for px in range(total_w):
            img.putpixel((u + px, v + py), fn(px, py, w, h, d))


def make_chime_wraith_skin():
    """
    Original 64x64 texture for ChimeWraithModel:
    - belfry_cage (head): UV (0, 0), size 10x10x10
    - clapper (floating core): UV (40, 0), size 4x6x4
    - cloak_upper: UV (0, 20), size 10x12x8
    - cloak_lower: UV (36, 20), size 12x12x10 (Wait: width=12 -> 2*(10+12)=44; put at (0, 40) to stay in 64x64!)
    - arm_left / arm_right: UV (40, 20), size 3x16x3
    - ribbon_back: UV (52, 20), size 6x14x1 -> put at (44, 40)
    Let's keep all UV regions strictly non-overlapping inside 64x64!
    """
    rng = random.Random(108)
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))

    # 1. Belfry Cage Head: UV (0, 0), box 10x10x10 -> covers x:[0,40), y:[0,20)
    def paint_cage(px, py, w, h, d):
        # Top/bottom cap zone
        if py < d:
            noise = rng.randint(-8, 8)
            return (54 + noise, 66 + noise, 66 + noise, 255)
        # Side faces: iron/verdigris barred cage with hollow dark gaps!
        fy = py - d
        # Local x within its face
        if px < d:
            fx = px
            fw = d
        elif px < d + w:
            fx = px - d
            fw = w
        elif px < 2 * d + w:
            fx = px - (d + w)
            fw = d
        else:
            fx = px - (2 * d + w)
            fw = w
        noise = rng.randint(-7, 7)
        is_rim = fy in (0, 1, h - 1) or fx in (0, fw - 1)
        is_bar = fx in (fw // 2 - 1, fw // 2) if fy in (2, 3, h - 2) else (fx == 3 or fx == fw - 4)
        if is_rim:
            # Weathered oxidized bronze & verdigris trim
            if (fx + fy) % 3 == 0:
                return (68 + noise, 108 + noise, 100 + noise, 255)
            return (92 + noise, 72 + noise, 54 + noise, 255)
        elif is_bar and fy % 2 == 0:
            return (52 + noise, 48 + noise, 46 + noise, 255)
        elif is_bar:
            return (64 + noise, 58 + noise, 52 + noise, 255)
        else:
            # Deep hollow shadow slit so the glowing clapper peeks eerily through
            return (12, 16, 24, 210)

    fill_box_uv(img, 0, 0, 10, 10, 10, paint_cage)

    # 2. Glowing Pendulum Clapper Core: UV (42, 0), box 4x6x4 -> x:[42,58), y:[0,10)
    def paint_clapper(px, py, w, h, d):
        glow = 1.0 - abs((py - (d + 2.5)) / 5.5)
        glow = max(0.3, min(1.0, glow))
        r = int(140 + 105 * glow)
        g = int(218 + 36 * glow)
        b = int(238 + 17 * glow)
        return (min(255, r), min(255, g), min(255, b), 255)

    fill_box_uv(img, 42, 0, 4, 6, 4, paint_clapper)

    # 3. Upper Tattered Cloak: UV (0, 20), box 10x12x6 -> x:[0,32), y:[20,38)
    def paint_cloak_upper(px, py, w, h, d):
        noise = rng.randint(-6, 6)
        fy = max(0, py - d)
        shade = int(fy * 1.4)
        # Subtle pale rib lines down the shroud
        rib = 10 if (px % 5 == 0 and fy > 1) else 0
        # Slight teal-grey soot near shoulders
        r = max(8, 28 + noise + rib - shade // 2)
        g = max(12, 34 + noise + rib - shade // 3)
        b = max(18, 48 + noise + rib - shade // 4)
        # Collar verdigris clasp on front face center
        if d <= px < d + w and 1 <= fy <= 3 and 3 <= (px - d) <= 6:
            return (78, 128, 116, 255)
        return (r, g, b, 255)

    fill_box_uv(img, 0, 20, 10, 12, 6, paint_cloak_upper)

    # 4. Lower Bell-Skirt Cloak (flared, ragged bottom): UV (0, 40), box 12x12x8 -> x:[0,40), y:[40,60)
    def paint_cloak_lower(px, py, w, h, d):
        noise = rng.randint(-7, 7)
        fy = max(0, py - d)
        # Ragged holes along bottom 3 pixels
        if fy >= h - 3:
            if (px * 7 + fy * 3) % 5 == 0:
                return (0, 0, 0, 0)
            if fy == h - 1 and px % 2 == 0:
                return (0, 0, 0, 0)
        # Faint ghostly rune trim band around skirt hem
        if fy == h - 4 and px % 3 == 0:
            return (110, 198, 208, 220)
        r = max(8, 24 + noise - fy)
        g = max(10, 30 + noise - fy)
        b = max(16, 44 + noise - fy // 2)
        return (r, g, b, 245)

    fill_box_uv(img, 0, 40, 12, 12, 8, paint_cloak_lower)

    # 5. Slender Drifting Rope Arms: UV (36, 20), box 2x15x2 -> x:[36,44), y:[20,37)
    def paint_arm(px, py, w, h, d):
        noise = rng.randint(-6, 6)
        fy = max(0, py - d)
        # Knotted iron cuff near wrist
        if fy in (h - 3, h - 2):
            return (78 + noise, 98 + noise, 92 + noise, 255)
        if fy == h - 1:
            return (164, 232, 238, 235)
        return (34 + noise, 38 + noise, 48 + noise, 255)

    fill_box_uv(img, 36, 20, 2, 15, 2, paint_arm)

    # 6. Back Bell-Rope Ribbon: UV (48, 20), box 4x14x1 -> x:[48,58), y:[20,35)
    def paint_ribbon(px, py, w, h, d):
        fy = max(0, py - d)
        if fy == h - 1 and px % 2 == 0:
            return (0, 0, 0, 0)
        noise = rng.randint(-6, 6)
        if fy in (3, 7, 11):
            return (94 + noise, 134 + noise, 126 + noise, 255)
        return (56 + noise, 52 + noise, 58 + noise, 235)

    fill_box_uv(img, 48, 20, 4, 14, 1, paint_ribbon)

    img.save(f"{ROOT}/textures/entity/chime_wraith.png")


def make_icon_512():
    """Creates a striking, atmospheric 512x512 original logo for CurseForge, Modrinth & Fabric."""
    S = 512
    img = Image.new("RGBA", (S, S), (10, 13, 20, 255))
    draw = ImageDraw.Draw(img)

    # Subtle radial cold-mist vignette backdrop
    for y in range(S):
        for x in range(S):
            dx = (x - S / 2) / (S / 2)
            dy = (y - S * 0.46) / (S / 2)
            d = math.hypot(dx, dy)
            fog = max(0.0, 1.0 - d * 0.85)
            r = int(10 + 18 * fog)
            g = int(14 + 34 * fog)
            b = int(22 + 44 * fog)
            img.putpixel((x, y), (r, g, b, 255))

    # Concentric acoustic echo rings behind the bell
    ring_layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring_layer)
    cx, cy = S // 2, int(S * 0.49)
    for radius, alpha, width in [(210, 38, 4), (170, 62, 5), (132, 92, 5), (96, 120, 4)]:
        rd.ellipse([cx - radius, cy - radius, cx + radius, cy + radius],
                   outline=(122, 230, 238, alpha), width=width)
    ring_layer = ring_layer.filter(ImageFilter.GaussianBlur(1.5))
    img = Image.alpha_composite(img, ring_layer)

    # Glowing inner aura
    aura = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ad = ImageDraw.Draw(aura)
    ad.ellipse([cx - 80, cy - 75, cx + 80, cy + 85], fill=(116, 226, 240, 110))
    ad.ellipse([cx - 42, cy - 30, cx + 42, cy + 60], fill=(224, 248, 255, 190))
    aura = aura.filter(ImageFilter.GaussianBlur(28))
    img = Image.alpha_composite(img, aura)

    # Stylized cracked gothic bronze bell silhouette
    bell = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bell)

    # Hanging beam & chain
    bd.rectangle([cx - 120, 44, cx + 120, 74], fill=(44, 34, 28, 255), outline=(88, 122, 112, 255), width=3)
    bd.rectangle([cx - 16, 74, cx + 16, 126], fill=(74, 58, 44, 255), outline=(34, 26, 20, 255), width=3)

    # Outer bell polygon (dramatic curved flare)
    bell_pts = [
        (cx - 56, 122), (cx + 56, 122),
        (cx + 88, 168), (cx + 104, 256),
        (cx + 148, 346), (cx + 158, 376),
        (cx - 158, 376), (cx - 148, 346),
        (cx - 104, 256), (cx - 88, 168),
    ]
    bd.polygon(bell_pts, fill=(38, 32, 30, 255), outline=(104, 142, 128, 255))
    # Inner shading bevel
    inner_pts = [
        (cx - 46, 134), (cx + 46, 134),
        (cx + 76, 174), (cx + 92, 256),
        (cx + 132, 344), (cx - 132, 344),
        (cx - 92, 256), (cx - 76, 174),
    ]
    bd.polygon(inner_pts, fill=(58, 46, 38, 255))
    # Verdigris collar bands
    bd.rectangle([cx - 88, 164, cx + 88, 178], fill=(64, 126, 112, 255))
    bd.rectangle([cx - 146, 344, cx + 146, 362], fill=(60, 112, 102, 255))

    # Rim opening shadow
    bd.ellipse([cx - 154, 356, cx + 154, 396], fill=(10, 14, 22, 255), outline=(88, 128, 118, 255), width=4)

    # Eerie glowing jagged crack splitting the bell open!
    crack_pts = [
        (cx + 4, 132), (cx - 14, 184), (cx + 12, 232),
        (cx - 16, 286), (cx + 10, 336), (cx - 4, 368),
    ]
    bd.line(crack_pts, fill=(88, 218, 238, 255), width=18)
    bd.line(crack_pts, fill=(230, 252, 255, 255), width=7)

    # Glowing suspended clapper sphere peeking out at bottom
    bd.ellipse([cx - 26, 358, cx + 26, 410], fill=(140, 234, 248, 255))
    bd.ellipse([cx - 14, 368, cx + 14, 396], fill=(240, 255, 255, 255))

    # Floating ash/sound mote sparkles
    rng = random.Random(77)
    for _ in range(36):
        px = rng.randint(40, S - 40)
        py = rng.randint(40, S - 40)
        rad = rng.randint(2, 5)
        alpha = rng.randint(90, 220)
        bd.ellipse([px - rad, py - rad, px + rad, py + rad], fill=(156, 236, 246, alpha))

    # Frame border
    bd.rectangle([8, 8, S - 9, S - 9], outline=(84, 128, 122, 180), width=4)

    img = Image.alpha_composite(img, bell)
    # Also save a crisp copy for Modrinth / CurseForge project icon
    os.makedirs("/home/antigravity/hollow-chime", exist_ok=True)
    img.save(f"{ROOT}/icon.png")
    img.save("/home/antigravity/hollow-chime/curseforge_modrinth_icon.png")


if __name__ == "__main__":
    make_tuning_chime()
    make_hush_charm()
    make_cracked_bell_block()
    make_chime_wraith_skin()
    make_icon_512()
    print("All Hollow Chime textures & icon generated successfully!")
