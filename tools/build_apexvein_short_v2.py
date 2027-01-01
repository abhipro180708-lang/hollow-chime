#!/usr/bin/env python3
"""ApexVein v2 — True First-Person 3D Voxel DDA Raycasted Minecraft-Style Gameplay Short.
Renders 3D caves, glowing lava lighting, diamond ore vein wave cascade, sunny 3D oak forest,
auto-replanted sapling, first-person swinging pickaxe/axe viewmodel, crosshair, hearts,
hunger, XP bar, hotbar, captions & branded CurseForge end-card at 1080x1920 @ 24 FPS.
Reuses synced voiceover + amethyst chime SFX from shorts/apexvein/mixed_audio.wav.
"""
import json
import math
import os
import random
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# Final output resolution + exact 4x-integer 3D voxel render resolution
OUT_W, OUT_H = 1080, 1920
RW, RH = 270, 480
FPS = 24

ROOT = Path("/home/antigravity/hollow-chime")
WORK = ROOT / "shorts" / "apexvein"
ICON_PATH = ROOT / "apexvein-dist" / "apexvein_icon_512.png"
MIXED_WAV = WORK / "mixed_audio.wav"
OUT_MP4 = WORK / "ApexVein_Real3D_Short_1080x1920.mp4"
QA_PATH = WORK / "apexvein_v2_qa.jpg"

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

F_TITLE = ImageFont.truetype(FONT_BOLD, 68)
F_MED = ImageFont.truetype(FONT_BOLD, 40)
F_CAP = ImageFont.truetype(FONT_BOLD, 42)
F_BADGE = ImageFont.truetype(FONT_BOLD, 28)
F_HUD = ImageFont.truetype(FONT_MONO, 29)
F_SLOT = ImageFont.truetype(FONT_MONO, 26)
F_SMALL = ImageFont.truetype(FONT_BOLD, 28)
F_XP = ImageFont.truetype(FONT_MONO, 26)

# Block IDs
AIR = 0
DEEPSLATE = 1
DIAMOND_ORE = 2
LAVA = 3
STONE = 4
LANTERN = 5
GRASS = 6
DIRT = 7
OAK_LOG = 8
OAK_LEAF = 9
SAPLING = 10
COBBLESTONE = 11

# Exact voice segment durations matching shorts/apexvein/mixed_audio.wav
S_DURS = {
    "s1": 7.09,
    "s2": 9.30,
    "s3": 7.11,
    "s4": 5.91,
    "s5": 8.07,
}
S1_T = 0.0
S2_T = S1_T + S_DURS["s1"]
S3_T = S2_T + S_DURS["s2"]
S4_T = S3_T + S_DURS["s3"]
S5_T = S4_T + S_DURS["s4"]
TOTAL_DUR = S5_T + S_DURS["s5"]

# Exact break timings matching shorts/apexvein/sfx_bed.wav!
DIAMOND_COORDS = [
    (9, 4, 5), (10, 4, 5), (9, 5, 5), (10, 5, 5),
    (11, 5, 5), (11, 4, 5), (10, 6, 5), (9, 6, 5),
    (8, 5, 5), (8, 4, 5), (10, 5, 4), (11, 5, 4),
    (9, 5, 4), (10, 4, 4), (10, 6, 4), (9, 4, 4),
]
S2_HIT = S2_T + 0.95
DIAMOND_TIMES = [S2_HIT + i * 0.20 for i in range(len(DIAMOND_COORDS))]

# Tall Hero Oak Tree centered at (10, *, 6)
TREE_LOGS = [(10, y, 6) for y in range(2, 8)]
TREE_LEAVES = []
for y in (5, 6):
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            if abs(dx) + abs(dz) <= 3 and not (dx == 0 and dz == 0 and y < 7):
                TREE_LEAVES.append((10 + dx, y, 6 + dz))
for dx in (-1, 0, 1):
    for dz in (-1, 0, 1):
        if abs(dx) + abs(dz) <= 1 and not (dx == 0 and dz == 0 and False):
            TREE_LEAVES.append((10 + dx, 7, 6 + dz))
TREE_LEAVES.append((10, 8, 6))
ALL_TREE = [(OAK_LOG, c) for c in TREE_LOGS] + [(OAK_LEAF, c) for c in TREE_LEAVES]
ALL_TREE.sort(key=lambda it: (it[1][1], abs(it[1][0] - 10) + abs(it[1][2] - 6)))

S3_HIT = S3_T + 0.85
TREE_TIMES = [S3_HIT + i * 0.065 for i in range(len(ALL_TREE))]
SAPLING_T = TREE_TIMES[-1] + 0.35
GUARD_T = S4_T + 1.85


# ---------------------------------------------------------------------------
# 1. Procedural 16x16 Minecraft-Style Texture Atlas (RGB + Emissive Mask)
# ---------------------------------------------------------------------------
def _h(x, y, s=0):
    return ((x * 73856093) ^ (y * 19349663) ^ (s * 83492791)) & 255


def build_textures():
    """Return tex[block_id, face_kind (0=top,1=side,2=bot), v, u, 3] float32 in 0..1
    and emissive[block_id, face_kind, v, u] float32 in 0..1.
    """
    tex = np.zeros((16, 3, 16, 16, 3), dtype=np.float32)
    emi = np.zeros((16, 3, 16, 16), dtype=np.float32)

    for y in range(16):
        for x in range(16):
            # 1: Deepslate (rich layered horizontal slate striations)
            n = (_h(x, y, 1) % 24) - 12
            band = 9 if (y % 4 == 0 and (x + y) % 5 < 3) else (-5 if y % 4 == 2 else 0)
            c_ds = (64 + n + band, 66 + n + band, 78 + n + band)
            tex[DEEPSLATE, :, y, x] = c_ds

            # 4: Stone
            ns = (_h(x, y, 4) % 22) - 11
            crack = -12 if ((x * 3 + y * 7) % 23 == 0) else 0
            c_st = (122 + ns + crack, 124 + ns + crack, 128 + ns + crack)
            tex[STONE, :, y, x] = c_st

            # 11: Cobblestone
            grid_edge = (x % 5 == 0 and y % 4 < 3) or (y % 4 == 0)
            nc = (_h(x, y, 11) % 24) - 12 - (28 if grid_edge else 0)
            tex[COBBLESTONE, :, y, x] = (108 + nc, 110 + nc, 115 + nc)

            # 2: Glowing Diamond Ore (crisp cyan crystals embedded in deepslate!)
            tex[DIAMOND_ORE, :, y, x] = c_ds
            gems = {
                (2, 3), (3, 3), (4, 3), (3, 4), (4, 4), (3, 5),
                (10, 2), (11, 2), (12, 2), (11, 3), (12, 3),
                (5, 10), (6, 10), (6, 11), (7, 11), (6, 12),
                (11, 9), (12, 9), (12, 10), (13, 10), (12, 11),
            }
            if (x, y) in gems:
                hi = (x + y) % 3 == 0
                tex[DIAMOND_ORE, :, y, x] = (175, 255, 255) if hi else (42, 238, 250)
                emi[DIAMOND_ORE, :, y, x] = 0.95
            elif any((x + dx, y + dy) in gems for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                tex[DIAMOND_ORE, :, y, x] = (18, 138, 165)
                emi[DIAMOND_ORE, :, y, x] = 0.35

            # 3: Molten Lava (bright glowing veins)
            lv = _h(x, y, 3) % 100
            if lv < 20:
                c_lv = (255, 240, 115)
                ev = 1.0
            elif lv < 55:
                c_lv = (255, 132, 18)
                ev = 0.92
            else:
                c_lv = (204, 52, 8)
                ev = 0.78
            tex[LAVA, :, y, x] = c_lv
            emi[LAVA, :, y, x] = ev

            # 5: Warm Lantern / Glowstone
            edge = x in (0, 15) or y in (0, 15) or x in (1, 14) or y in (1, 14)
            if edge:
                tex[LANTERN, :, y, x] = (165, 118, 48)
                emi[LANTERN, :, y, x] = 0.45
            else:
                tex[LANTERN, :, y, x] = (255, 232, 150)
                emi[LANTERN, :, y, x] = 1.0

            # 6: Grass Block (top lush emerald, side grass overhang + dirt)
            ng = (_h(x, y, 6) % 24) - 12
            nd = (_h(x, y, 7) % 22) - 11
            c_gr = (82 + ng, 186 + ng, 58 + ng)
            c_dr = (134 + nd, 92 + nd, 56 + nd)
            tex[GRASS, 0, y, x] = c_gr
            tex[GRASS, 2, y, x] = c_dr
            over = 3 + (_h(x, 0, 16) % 3)
            tex[GRASS, 1, y, x] = c_gr if y < over else c_dr

            # 7: Dirt
            tex[DIRT, :, y, x] = c_dr

            # 8: Oak Log (ring top, bark stripes side)
            ring = max(abs(x - 7.5), abs(y - 7.5))
            if ring > 6.3:
                c_lt = (94, 66, 38)
            elif int(ring) % 2 == 0:
                c_lt = (182, 142, 86)
            else:
                c_lt = (148, 110, 64)
            bark_n = (_h(x, y // 2, 8) % 20) - 10
            groove = -18 if x % 4 == 1 else 6
            c_ls = (104 + bark_n + groove, 74 + bark_n + groove, 44 + bark_n + groove)
            tex[OAK_LOG, 0, y, x] = c_lt
            tex[OAK_LOG, 2, y, x] = c_lt
            tex[OAK_LOG, 1, y, x] = c_ls

            # 9: Oak Leaves (rich dappled emerald foliage)
            nl = (_h(x, y, 9) % 32) - 16
            dark = -28 if (_h(x, y, 19) % 6 == 0) else 0
            tex[OAK_LEAF, :, y, x] = (54 + nl + dark, 152 + nl + dark, 38 + nl + dark)

            # 10: Sapling (represented as bright green glow block with high center stem)
            tex[SAPLING, :, y, x] = (92, 224, 68)
            emi[SAPLING, :, y, x] = 0.45

    tex = np.clip(tex / 255.0, 0.0, 1.0)
    return tex, emi


def build_cave_world():
    """20 x 12 x 20 underground deepslate cavern with lava river + glowing diamond vein + lanterns."""
    W, H, D = 20, 12, 20
    w = np.full((W, H, D), DEEPSLATE, dtype=np.uint8)
    # Carve dramatic curved underground chamber
    w[3:17, 2:9, 2:17] = AIR
    w[4:16, 9, 3:16] = AIR  # Arched ceiling center
    # Solid rugged deepslate pillars & cobble accents
    w[4:6, 2:9, 4:6] = STONE
    w[14:16, 2:9, 4:6] = STONE
    w[3:17, 1, 2:17] = DEEPSLATE
    # Glowing molten lava pool across middle cave floor!
    w[4:16, 1, 6:10] = LAVA
    # Foreground player ledge so you look straight across lava at the giant diamond vein!
    w[4:16, 1, 10:17] = DEEPSLATE
    w[5:15, 2, 13:17] = STONE
    # Warm cave lanterns mounted in pillars
    w[6, 5, 4] = LANTERN
    w[13, 5, 4] = LANTERN
    w[5, 6, 11] = LANTERN
    w[14, 6, 11] = LANTERN
    # Rugged back rock shelf behind vein
    w[7:13, 2:7, 3:5] = DEEPSLATE
    w[8:12, 2:4, 5:6] = DEEPSLATE
    # Place 16-block hero Diamond Ore Vein
    for (x, y, z) in DIAMOND_COORDS:
        w[x, y, z] = DIAMOND_ORE
    return w


def build_forest_world():
    """22 x 14 x 22 sunny Minecraft meadow with rolling grass hills + distant trees + hero oak."""
    W, H, D = 22, 14, 22
    w = np.zeros((W, H, D), dtype=np.uint8)
    w[:, 0, :] = DIRT
    w[:, 1, :] = GRASS
    # Gentle low border hills for depth
    for x in range(W):
        for z in range(D):
            if z <= 2 or x <= 1 or x >= W - 2:
                w[x, 2, z] = GRASS
                if z <= 1:
                    w[x, 3, z] = GRASS
    # Distant background oak trees (adds real forest depth!)
    for tx, tz in [(4, 3), (17, 3), (3, 10), (18, 9)]:
        for y in range(2, 6):
            w[tx, y, tz] = OAK_LOG
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                for dy in (5, 6):
                    if 0 <= tx + dx < W and 0 <= tz + dz < D and abs(dx) + abs(dz) <= 2:
                        w[tx + dx, dy, tz + dz] = OAK_LEAF
    # Hero Oak Tree
    for bid, (x, y, z) in ALL_TREE:
        w[x, y, z] = bid
    return w


# ---------------------------------------------------------------------------
# 2. Vectorized NumPy 3D Voxel DDA Raycaster (True First-Person Perspective!)
# ---------------------------------------------------------------------------
def build_camera_rays(yaw, pitch, fov=1.08):
    yy, xx = np.mgrid[0:RH, 0:RW].astype(np.float32)
    ndc_x = (xx + 0.5) / RW * 2.0 - 1.0
    ndc_y = 1.0 - (yy + 0.5) / RH * 2.0
    aspect = RW / RH
    rx = ndc_x * aspect * fov
    ry = ndc_y * fov
    rz = -np.ones_like(rx)
    inv = 1.0 / np.sqrt(rx * rx + ry * ry + rz * rz)
    rx *= inv; ry *= inv; rz *= inv

    # Pitch (X rotation)
    cp, sp = math.cos(pitch), math.sin(pitch)
    ry1 = ry * cp - rz * sp
    rz1 = ry * sp + rz * cp
    rx1 = rx
    # Yaw (Y rotation)
    cy, sy = math.cos(yaw), math.sin(yaw)
    dx = rx1 * cy + rz1 * sy
    dy = ry1
    dz = -rx1 * sy + rz1 * cy
    return dx, dy, dz


def render_voxel_scene(world, tex, emi, cam_pos, yaw, pitch, is_cave=True, t_anim=0.0):
    WX, WY, WZ = world.shape
    ox, oy, oz = cam_pos
    rdx, rdy, rdz = build_camera_rays(yaw, pitch, fov=1.08 if is_cave else 1.12)

    mx = np.floor(np.full((RH, RW), ox, np.float32)).astype(np.int32)
    my = np.floor(np.full((RH, RW), oy, np.float32)).astype(np.int32)
    mz = np.floor(np.full((RH, RW), oz, np.float32)).astype(np.int32)

    sx = np.where(rdx >= 0, 1, -1).astype(np.int32)
    sy = np.where(rdy >= 0, 1, -1).astype(np.int32)
    sz = np.where(rdz >= 0, 1, -1).astype(np.int32)

    dtx = np.abs(1.0 / np.where(np.abs(rdx) > 1e-6, rdx, 1e-6))
    dty = np.abs(1.0 / np.where(np.abs(rdy) > 1e-6, rdy, 1e-6))
    dtz = np.abs(1.0 / np.where(np.abs(rdz) > 1e-6, rdz, 1e-6))

    tmx = np.where(rdx >= 0, (mx + 1.0 - ox) * dtx, (ox - mx) * dtx)
    tmy = np.where(rdy >= 0, (my + 1.0 - oy) * dty, (oy - my) * dty)
    tmz = np.where(rdz >= 0, (mz + 1.0 - oz) * dtz, (oz - mz) * dtz)

    hit_blk = np.zeros((RH, RW), dtype=np.uint8)
    hit_t = np.full((RH, RW), 40.0, dtype=np.float32)
    hit_axis = np.zeros((RH, RW), dtype=np.uint8)  # 0=x, 1=y, 2=z
    alive = np.ones((RH, RW), dtype=bool)

    max_steps = 26 if is_cave else 30
    for _ in range(max_steps):
        cx = (tmx <= tmy) & (tmx <= tmz) & alive
        cy = (~cx) & (tmy <= tmz) & alive
        cz = (~cx) & (~cy) & alive

        step_t = np.where(cx, tmx, np.where(cy, tmy, tmz))
        mx += np.where(cx, sx, 0)
        my += np.where(cy, sy, 0)
        mz += np.where(cz, sz, 0)
        tmx += np.where(cx, dtx, 0)
        tmy += np.where(cy, dty, 0)
        tmz += np.where(cz, dtz, 0)

        inb = (mx >= 0) & (mx < WX) & (my >= 0) & (my < WY) & (mz >= 0) & (mz < WZ)
        alive &= inb
        vals = np.where(alive, world[np.clip(mx, 0, WX - 1), np.clip(my, 0, WY - 1), np.clip(mz, 0, WZ - 1)], 0)
        jh = alive & (vals > 0)
        hit_blk = np.where(jh, vals, hit_blk)
        hit_t = np.where(jh, step_t, hit_t)
        hit_axis = np.where(jh, np.where(cx, 0, np.where(cy, 1, 2)), hit_axis)
        alive &= ~jh
        if not alive.any():
            break

    # Exact 3D hit coordinates -> crisp 16x16 face UVs!
    hx = ox + rdx * hit_t
    hy = oy + rdy * hit_t
    hz = oz + rdz * hit_t
    fx = hx - np.floor(hx)
    fy = hy - np.floor(hy)
    fz = hz - np.floor(hz)

    u = np.where(hit_axis == 0, fz, fx)
    v = np.where(hit_axis == 1, fz, 1.0 - fy)
    # Animate lava gently scrolling
    lava_shift = (t_anim * 0.35) % 1.0
    is_lava = hit_blk == LAVA
    u = np.where(is_lava, (u + lava_shift) % 1.0, u)
    v = np.where(is_lava, (v + lava_shift * 0.6) % 1.0, v)

    ui = np.clip((u * 16).astype(np.int32), 0, 15)
    vi = np.clip((v * 16).astype(np.int32), 0, 15)
    face_kind = np.where(hit_axis == 1, np.where(rdy < 0, 0, 2), 1)

    rgb = tex[hit_blk, face_kind, vi, ui]
    em = emi[hit_blk, face_kind, vi, ui]

    if is_cave:
        # Directional face shading + warm orange lava bounce light + lantern point glow + cyan ore pulse!
        dir_shade = np.where(hit_axis == 1, np.where(rdy < 0, 0.92, 0.55), np.where(hit_axis == 0, 0.72, 0.85))
        # Warm lava glow rising from y=2, z=6..10
        lava_dist = np.maximum(0.0, hy - 1.8) + np.maximum(0.0, np.abs(hz - 8.0) - 2.0) * 0.7
        lava_light = np.exp(-lava_dist * 0.38) * (0.9 + 0.1 * math.sin(t_anim * 7.0))
        # Lantern point lights
        l1 = np.exp(-((hx - 6.5) ** 2 + (hy - 5.5) ** 2 + (hz - 4.5) ** 2) * 0.08)
        l2 = np.exp(-((hx - 13.5) ** 2 + (hy - 5.5) ** 2 + (hz - 4.5) ** 2) * 0.08)
        lantern_light = np.clip(l1 + l2, 0.0, 1.3)

        # Ambient + point lighting
        lr = 0.24 + lava_light * 0.95 + lantern_light * 0.85
        lg = 0.26 + lava_light * 0.42 + lantern_light * 0.72
        lb = 0.36 + lava_light * 0.12 + lantern_light * 0.45
        lit_r = rgb[..., 0] * dir_shade * lr
        lit_g = rgb[..., 1] * dir_shade * lg
        lit_b = rgb[..., 2] * dir_shade * lb

        # Emissive glow (diamond crystals & molten lava shine through darkness!)
        pulse = 0.88 + 0.12 * math.sin(t_anim * 8.0)
        out_r = np.clip(lit_r * (1.0 - em) + rgb[..., 0] * em * (1.18 * pulse), 0.0, 1.0)
        out_g = np.clip(lit_g * (1.0 - em) + rgb[..., 1] * em * (1.18 * pulse), 0.0, 1.0)
        out_b = np.clip(lit_b * (1.0 - em) + rgb[..., 2] * em * (1.18 * pulse), 0.0, 1.0)

        # Moody cave depth fog
        fog = np.clip((hit_t - 4.5) / 14.0, 0.0, 0.88)
        out_r = out_r * (1 - fog) + 0.05 * fog
        out_g = out_g * (1 - fog) + 0.06 * fog
        out_b = out_b * (1 - fog) + 0.11 * fog
        bg_miss = hit_blk == 0
        out_r = np.where(bg_miss, 0.04, out_r)
        out_g = np.where(bg_miss, 0.05, out_g)
        out_b = np.where(bg_miss, 0.10, out_b)
    else:
        # Bright sunlit forest shading!
        dir_shade = np.where(hit_axis == 1, np.where(rdy < 0, 1.08, 0.62), np.where(hit_axis == 0, 0.80, 0.90))
        out_r = np.clip(rgb[..., 0] * dir_shade + em * 0.25, 0.0, 1.0)
        out_g = np.clip(rgb[..., 1] * dir_shade + em * 0.35, 0.0, 1.0)
        out_b = np.clip(rgb[..., 2] * dir_shade + em * 0.20, 0.0, 1.0)
        fog = np.clip((hit_t - 9.0) / 18.0, 0.0, 0.72)
        sky_t = np.clip(rdy * 1.4 + 0.25, 0.0, 1.0)
        sr = 0.62 * (1 - sky_t) + 0.28 * sky_t
        sg = 0.82 * (1 - sky_t) + 0.56 * sky_t
        sb = 0.98 * (1 - sky_t) + 0.94 * sky_t
        out_r = out_r * (1 - fog) + sr * fog
        out_g = out_g * (1 - fog) + sg * fog
        out_b = out_b * (1 - fog) + sb * fog
        bg_miss = hit_blk == 0
        out_r = np.where(bg_miss, sr, out_r)
        out_g = np.where(bg_miss, sg, out_g)
        out_b = np.where(bg_miss, sb, out_b)

    arr = np.stack([out_r, out_g, out_b], axis=-1)
    return (np.clip(arr, 0.0, 1.0) * 255.0).astype(np.uint8)


def project_3d(pt, cam_pos, yaw, pitch, fov=1.08):
    px, py, pz = pt[0] - cam_pos[0], pt[1] - cam_pos[1], pt[2] - cam_pos[2]
    cy, sy = math.cos(-yaw), math.sin(-yaw)
    x1 = px * cy + pz * sy
    z1 = -px * sy + pz * cy
    y1 = py
    cp, sp = math.cos(-pitch), math.sin(-pitch)
    y2 = y1 * cp - z1 * sp
    z2 = y1 * sp + z1 * cp
    if z2 >= -0.25:
        return None
    d = -z2
    aspect = OUT_W / OUT_H
    ndc_x = x1 / (d * aspect * fov)
    ndc_y = y2 / (d * fov)
    sx = (ndc_x + 1.0) * 0.5 * OUT_W
    sy = (1.0 - ndc_y) * 0.5 * OUT_H
    return sx, sy, d


# ---------------------------------------------------------------------------
# 3. Crisp 1080x1920 Authentic Minecraft HUD & Viewmodel Sprites
# ---------------------------------------------------------------------------
def make_pickaxe_vm(size=560, netherite=False):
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
        "S...........",
    ]
    if netherite:
        pal = {"H": (36, 28, 42, 255), "B": (88, 72, 92, 255), "W": (158, 128, 172, 255), "S": (108, 74, 42, 255)}
    else:
        pal = {"H": (16, 98, 118, 255), "B": (46, 232, 248, 255), "W": (205, 255, 255, 255), "S": (122, 84, 46, 255)}
    im = Image.new("RGBA", (12, 12), (0, 0, 0, 0))
    px = im.load()
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch in pal:
                px[x, y] = pal[ch]
    return im.resize((size, size), Image.NEAREST)


def make_axe_vm(size=540):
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
    pal = {"H": (36, 30, 42, 255), "B": (110, 86, 118, 255), "W": (200, 162, 224, 255), "S": (122, 84, 46, 255)}
    im = Image.new("RGBA", (12, 12), (0, 0, 0, 0))
    px = im.load()
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch in pal:
                px[x, y] = pal[ch]
    return im.resize((size, size), Image.NEAREST)


def make_heart_icon(size=34):
    grid = [
        ".rr.rr.",
        "rWrrRrr",
        "rrrrrrr",
        "rrrrrrr",
        ".rrrrr.",
        "..rrr..",
        "...r...",
    ]
    pal = {"r": (225, 28, 38, 255), "R": (168, 12, 22, 255), "W": (255, 190, 195, 255)}
    im = Image.new("RGBA", (7, 7), (0, 0, 0, 0))
    px = im.load()
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch in pal:
                px[x, y] = pal[ch]
    return im.resize((size, size), Image.NEAREST)


def make_hunger_icon(size=34):
    grid = [
        "..bbb..",
        ".bBBBb.",
        ".bBWBb.",
        "..bbbs.",
        "....ss.",
        "...sS..",
        "..ss...",
    ]
    pal = {"b": (128, 66, 24, 255), "B": (196, 112, 46, 255), "W": (235, 168, 92, 255), "s": (225, 215, 195, 255), "S": (165, 155, 140, 255)}
    im = Image.new("RGBA", (7, 7), (0, 0, 0, 0))
    px = im.load()
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch in pal:
                px[x, y] = pal[ch]
    return im.resize((size, size), Image.NEAREST)


def make_diamond_item(size=54):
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
    pal = {"c": (16, 120, 145, 255), "w": (195, 255, 255, 255), "b": (40, 232, 248, 255), "B": (105, 255, 255, 255)}
    im = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
    px = im.load()
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch in pal:
                px[x, y] = pal[ch]
    return im.resize((size, size), Image.NEAREST)


def make_log_item(size=50):
    im = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
    px = im.load()
    for y in range(1, 7):
        for x in range(1, 7):
            c = (165, 124, 72, 255) if y <= 2 else ((90, 62, 36, 255) if x % 2 == 0 else (116, 82, 48, 255))
            px[x, y] = c
    return im.resize((size, size), Image.NEAREST)


def make_sapling_spr(size=140):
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
    pal = {"g": (46, 150, 42, 255), "G": (110, 238, 74, 255), "B": (122, 84, 46, 255)}
    im = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
    px = im.load()
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch in pal:
                px[x, y] = pal[ch]
    return im.resize((size, size), Image.NEAREST)


def draw_mc_hud(im, d, dia_cnt, log_cnt, xp_lvl, xp_frac, active_slot, heart_spr, hunger_spr, dia_spr, log_spr, action_text, accent, show_crosshair=True):
    if show_crosshair:
        # Crosshair (+) right in center of 3D view
        cx, cy = OUT_W // 2, OUT_H // 2 - 40
        d.rectangle([cx - 22, cy - 3, cx + 22, cy + 3], fill=(255, 255, 255, 215))
        d.rectangle([cx - 3, cy - 22, cx + 3, cy + 22], fill=(255, 255, 255, 215))

    # Action bar right above hearts
    tw = d.textlength(action_text, font=F_HUD)
    x0 = int((OUT_W - tw) // 2 - 26)
    x1 = int((OUT_W + tw) // 2 + 26)
    d.rounded_rectangle([x0, 1520, x1, 1574], radius=12, fill=(10, 12, 18, 200), outline=(*accent, 175), width=2)
    d.text(((OUT_W - tw) / 2, 1531), action_text, font=F_HUD, fill=(*accent, 255))

    # Hotbar geometry
    slots = 7
    sw = 96
    gap = 6
    total_w = slots * sw + (slots - 1) * gap
    hx0 = (OUT_W - total_w) // 2
    hy0 = 1690

    # Hearts (left) & Hunger (right)
    for i in range(10):
        im.paste(heart_spr, (hx0 + i * 32, hy0 - 78), heart_spr)
        im.paste(hunger_spr, (hx0 + total_w - 34 - i * 32, hy0 - 78), hunger_spr)

    # XP bar + Level
    d.rectangle([hx0, hy0 - 30, hx0 + total_w, hy0 - 14], fill=(16, 22, 16, 220), outline=(0, 0, 0, 220), width=2)
    fw = max(4, int((total_w - 4) * xp_frac))
    d.rectangle([hx0 + 2, hy0 - 28, hx0 + 2 + fw, hy0 - 16], fill=(128, 255, 64, 255))
    lv_s = str(xp_lvl)
    lvw = d.textlength(lv_s, font=F_XP)
    d.text(((OUT_W - lvw) / 2 + 2, hy0 - 54), lv_s, font=F_XP, fill=(0, 0, 0, 255))
    d.text(((OUT_W - lvw) / 2, hy0 - 56), lv_s, font=F_XP, fill=(135, 255, 68, 255))

    # Hotbar slots
    d.rounded_rectangle([hx0 - 10, hy0 - 10, hx0 + total_w + 10, hy0 + sw + 10], radius=14, fill=(16, 18, 24, 220), outline=(120, 128, 148, 210), width=3)
    for i in range(slots):
        sx = hx0 + i * (sw + gap)
        sel = i == active_slot
        d.rounded_rectangle([sx, hy0, sx + sw, hy0 + sw], radius=8,
                            fill=(56, 62, 76, 225) if sel else (30, 34, 44, 210),
                            outline=(245, 250, 255, 255) if sel else (78, 84, 100, 190),
                            width=4 if sel else 2)
        if i == 0 and dia_cnt > 0:
            im.paste(dia_spr, (sx + 21, hy0 + 18), dia_spr)
            s = str(dia_cnt)
            d.text((sx + sw - d.textlength(s, font=F_SLOT) - 9, hy0 + sw - 31), s, font=F_SLOT, fill=(255, 255, 255, 255))
        elif i == 1 and log_cnt > 0:
            im.paste(log_spr, (sx + 23, hy0 + 20), log_spr)
            s = str(log_cnt)
            d.text((sx + sw - d.textlength(s, font=F_SLOT) - 9, hy0 + sw - 31), s, font=F_SLOT, fill=(255, 255, 255, 255))


def draw_top_pill(d, text, accent=(0, 240, 255)):
    tw = d.textlength(text, font=F_BADGE)
    pw = int(tw + 62)
    x0 = (OUT_W - pw) // 2
    y0 = 96
    d.rounded_rectangle([x0, y0, x0 + pw, y0 + 58], radius=29, fill=(10, 14, 24, 225), outline=(*accent, 235), width=3)
    d.ellipse([x0 + 20, y0 + 21, x0 + 36, y0 + 37], fill=(*accent, 255))
    d.text((x0 + 46, y0 + 13), text, font=F_BADGE, fill=(242, 250, 255, 255))


def draw_caption(d, l1, l2="", accent=(0, 245, 255)):
    cy = 1320
    lines = [l1] + ([l2] if l2 else [])
    mw = max(d.textlength(ln, font=F_CAP) for ln in lines)
    bh = 62 * len(lines) + 26
    x0 = int((OUT_W - mw) / 2 - 34)
    x1 = int((OUT_W + mw) / 2 + 34)
    d.rounded_rectangle([x0, cy - 12, x1, cy + bh - 12], radius=22, fill=(6, 10, 18, 215), outline=(*accent, 195), width=3)
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=F_CAP)
        tx, ty = (OUT_W - tw) / 2, cy + i * 60
        d.text((tx + 3, ty + 3), ln, font=F_CAP, fill=(0, 0, 0, 220))
        d.text((tx, ty), ln, font=F_CAP, fill=(255, 255, 255, 255) if i == 0 else (*accent, 255))


# ---------------------------------------------------------------------------
# 4. Multiprocessing Frame Worker (4x parallel rendering!)
# ---------------------------------------------------------------------------
_G = {}


def init_worker():
    tex, emi = build_textures()
    cave_base = build_cave_world()
    forest_base = build_forest_world()
    raw_icon = Image.open(ICON_PATH).convert("RGBA").resize((430, 430), Image.Resampling.LANCZOS)
    mask = Image.new("L", (430, 430), 0)
    ImageDraw.Draw(mask).ellipse([12, 12, 418, 418], fill=255)
    mod_icon = Image.new("RGBA", (430, 430), (0, 0, 0, 0))
    mod_icon.paste(raw_icon, (0, 0), mask)

    _G.update({
        "tex": tex,
        "emi": emi,
        "cave_base": cave_base,
        "forest_base": forest_base,
        "pick_dia": make_pickaxe_vm(560, netherite=False),
        "pick_neth_vm": make_pickaxe_vm(520, netherite=True),
        "pick_neth_card": make_pickaxe_vm(250, netherite=True),
        "axe_neth": make_axe_vm(540),
        "heart": make_heart_icon(32),
        "hunger": make_hunger_icon(32),
        "dia_item": make_diamond_item(54),
        "log_item": make_log_item(50),
        "sapling": make_sapling_spr(135),
        "mod_icon": mod_icon,
    })


def render_frame(fidx):
    t = fidx / FPS
    tex = _G["tex"]
    emi = _G["emi"]

    dia_cnt = sum(1 for dt_i in DIAMOND_TIMES if t >= dt_i + 0.30)
    log_cnt = sum(1 for idx, (bid, _) in enumerate(ALL_TREE) if bid == OAK_LOG and t >= TREE_TIMES[idx] + 0.25)
    xp_total = 14.2 + dia_cnt * 0.20
    xp_lvl = int(xp_total)
    xp_frac = xp_total - xp_lvl

    # ---- SCENES 1 & 2: FIRST-PERSON 3D DEEPSLATE CAVE + LAVA + DIAMOND VEIN ----
    if t < S3_T:
        world = _G["cave_base"].copy()
        for idx, coord in enumerate(DIAMOND_COORDS):
            if t >= DIAMOND_TIMES[idx]:
                world[coord] = AIR

        # Smooth first-person walking bob + gentle pan onto diamond vein
        bob = math.sin(t * 5.2) * 0.06 if t < S2_HIT else math.sin(t * 2.4) * 0.025
        u_walk = min(1.0, t / 5.5)
        cam_x = 10.0 + math.sin(t * 0.7) * 0.25
        cam_y = 4.55 + bob
        cam_z = 13.8 - u_walk * 2.3
        yaw = -math.sin(t * 0.45) * 0.045
        pitch = -0.10 + (0.04 if t >= S2_HIT else 0.0)

        # Micro hit shake when each diamond explodes
        for dt_i in DIAMOND_TIMES:
            age = t - dt_i
            if 0 <= age < 0.09:
                s = (1.0 - age / 0.09) * 0.022
                yaw += math.sin(fidx * 2.7) * s
                pitch += math.cos(fidx * 3.1) * s

        small = render_voxel_scene(world, tex, emi, (cam_x, cam_y, cam_z), yaw, pitch, is_cave=True, t_anim=t)
        im = Image.fromarray(small, mode="RGB").resize((OUT_W, OUT_H), Image.Resampling.BILINEAR).convert("RGBA")
        d = ImageDraw.Draw(im)

        # 3D projected cyan explosion shards & flying auto-pickup diamonds!
        for idx, (bx, by, bz) in enumerate(DIAMOND_COORDS):
            age = t - DIAMOND_TIMES[idx]
            if 0.0 <= age < 0.55:
                proj = project_3d((bx + 0.5, by + 0.5, bz + 0.5), (cam_x, cam_y, cam_z), yaw, pitch, fov=1.08)
                if proj:
                    sx, sy, dist = proj
                    # Glowing spark ring
                    if age < 0.24:
                        k = age / 0.24
                        r = int((35 + 140 * k))
                        d.ellipse([sx - r, sy - r, sx + r, sy + r], outline=(100, 255, 255, int(220 * (1 - k))), width=6)
                    # Bursting diamond particles
                    rng = random.Random(100 + idx)
                    for _ in range(9):
                        ang = rng.uniform(0, 6.283)
                        spd = rng.uniform(160, 460)
                        px = sx + math.cos(ang) * spd * age
                        py = sy + math.sin(ang) * spd * age + 420 * age * age
                        a = max(0, min(255, int(255 * (1 - age / 0.55))))
                        ps = rng.randint(10, 20)
                        d.rectangle([px - ps // 2, py - ps // 2, px + ps // 2, py + ps // 2], fill=(95, 252, 255, a))
                    # Flying auto-pickup diamond straight toward hotbar Slot 1!
                    if age < 0.36:
                        u = age / 0.36
                        eu = u * u * (3 - 2 * u)
                        fx = sx + (245 - sx) * eu
                        fy = sy + (1735 - sy) * eu - math.sin(u * math.pi) * 140
                        im.paste(_G["dia_item"], (int(fx - 27), int(fy - 27)), _G["dia_item"])

        # Crisp First-Person Right-Hand Swinging Diamond Pickaxe Viewmodel!
        if t >= S2_T and t < DIAMOND_TIMES[-1] + 0.5:
            swing = math.sin((t - S2_T) * 17.0)
            rot = 14 - swing * 32
            ox_vm, oy_vm = 610 - int(swing * 70), 1150 + int(abs(swing) * 55)
        else:
            rot = 10 + math.sin(t * 2.8) * 3
            ox_vm, oy_vm = 620, 1175 + int(math.sin(t * 5.2) * 14)
        vm = _G["pick_dia"].rotate(rot, resample=Image.NEAREST, expand=True)
        im.paste(vm, (ox_vm, oy_vm), vm)

        draw_top_pill(d, "APEXVEIN v1.0.0  ·  REAL 3D PREVIEW", (45, 245, 255))
        if t < S2_T:
            draw_caption(d, "1 DIAMOND TODO...", "POORI VEIN GAYAB!", (75, 250, 255))
            draw_mc_hud(im, d, dia_cnt, log_cnt, xp_lvl, xp_frac, 0, _G["heart"], _G["hunger"], _G["dia_item"], _G["log_item"], "Hold SHIFT + Break 1 Ore", (120, 240, 255))
        else:
            d.rounded_rectangle([62, 198, 296, 258], radius=14, fill=(10, 28, 38, 230), outline=(50, 248, 255, 255), width=4)
            d.text((88, 212), "SHIFT: ON", font=F_BADGE, fill=(115, 255, 255, 255))
            mined = sum(1 for dt_i in DIAMOND_TIMES if t >= dt_i)
            draw_caption(d, "LAVA SAFE AUTO-PICKUP", f"RISING CHIME WAVE! ({mined}/16)", (85, 255, 195))
            draw_mc_hud(im, d, dia_cnt, log_cnt, xp_lvl, xp_frac, 0, _G["heart"], _G["hunger"], _G["dia_item"], _G["log_item"], f"ApexVein » {mined}x Diamond Vein | Auto-Pickup", (85, 255, 195))

    # ---- SCENE 3: FIRST-PERSON 3D SUNNY FOREST + TREE CHOPPER + AUTO-REPLANT ----
    elif t < S4_T:
        world = _G["forest_base"].copy()
        for idx, (_, coord) in enumerate(ALL_TREE):
            if t >= TREE_TIMES[idx]:
                world[coord] = AIR

        local = t - S3_T
        cam_x = 10.2 + math.sin(local * 0.6) * 0.35
        cam_y = 3.55 + math.sin(local * 4.0) * 0.04
        cam_z = 14.5 - min(1.0, local / 3.0) * 2.1
        yaw = math.sin(local * 0.45) * 0.05
        pitch = 0.14  # Looking gently up at the giant oak canopy!

        small = render_voxel_scene(world, tex, emi, (cam_x, cam_y, cam_z), yaw, pitch, is_cave=False, t_anim=t)
        im = Image.fromarray(small, mode="RGB").resize((OUT_W, OUT_H), Image.Resampling.BILINEAR).convert("RGBA")
        d = ImageDraw.Draw(im)

        # Crisp blocky Minecraft clouds in sky
        cloud_x = int((local * 26) % 300)
        d.rectangle([120 + cloud_x, 220, 380 + cloud_x, 272], fill=(255, 255, 255, 185))
        d.rectangle([620 - cloud_x // 2, 310, 920 - cloud_x // 2, 362], fill=(255, 255, 255, 170))

        # 3D leaf & bark explosion particles + flying logs
        for idx, (bid, (bx, by, bz)) in enumerate(ALL_TREE):
            age = t - TREE_TIMES[idx]
            if 0.0 <= age < 0.50:
                proj = project_3d((bx + 0.5, by + 0.5, bz + 0.5), (cam_x, cam_y, cam_z), yaw, pitch, fov=1.12)
                if proj:
                    sx, sy, _ = proj
                    rng = random.Random(300 + idx)
                    col = (182, 134, 72) if bid == OAK_LOG else (72, 212, 62)
                    for _ in range(5):
                        ang = rng.uniform(0, 6.283)
                        spd = rng.uniform(120, 360)
                        px = sx + math.cos(ang) * spd * age
                        py = sy + math.sin(ang) * spd * age + 450 * age * age
                        a = max(0, min(255, int(255 * (1 - age / 0.50))))
                        ps = rng.randint(10, 18)
                        d.rectangle([px - ps // 2, py - ps // 2, px + ps // 2, py + ps // 2], fill=(*col, a))
                    if bid == OAK_LOG and age < 0.32:
                        u = age / 0.32
                        eu = u * u * (3 - 2 * u)
                        fx = sx + (345 - sx) * eu
                        fy = sy + (1735 - sy) * eu - math.sin(u * math.pi) * 120
                        im.paste(_G["log_item"], (int(fx - 25), int(fy - 25)), _G["log_item"])

        # Auto-replanted crisp Oak Sapling right on the grass block!
        if t >= SAPLING_T:
            proj = project_3d((10.5, 2.55, 6.5), (cam_x, cam_y, cam_z), yaw, pitch, fov=1.12)
            if proj:
                sx, sy, _ = proj
                age = min(1.0, (t - SAPLING_T) / 0.25)
                sc = max(0.3, math.sin(age * math.pi * 0.5) * 1.1)
                ss = int(155 * sc)
                sp = _G["sapling"].resize((ss, ss), Image.NEAREST)
                im.paste(sp, (int(sx - ss // 2), int(sy - ss // 2)), sp)
                # Green sparkle ring
                if (t - SAPLING_T) < 0.8:
                    k = (t - SAPLING_T) / 0.8
                    r = int(45 + 140 * k)
                    d.ellipse([sx - r, sy - r, sx + r, sy + r], outline=(115, 255, 115, int(220 * (1 - k))), width=6)

        # Right-hand swinging Netherite Axe viewmodel
        swing = math.sin(local * 15.0) if t < TREE_TIMES[-1] + 0.3 else 0.0
        vm = _G["axe_neth"].rotate(12 - swing * 30, resample=Image.NEAREST, expand=True)
        im.paste(vm, (625 - int(swing * 60), 1165 + int(abs(swing) * 45)), vm)

        chopped = sum(1 for i in range(len(ALL_TREE)) if t >= TREE_TIMES[i])
        tot = len(ALL_TREE)
        draw_top_pill(d, "TREE CHOPPER + AUTO-REPLANT", (85, 240, 115))
        draw_caption(d, "1 AXE HIT = POORA PED!", "SAPLING AUTO-REPLANT!", (115, 255, 130))
        st = "Sapling Replanted!" if t >= SAPLING_T else "Chopping..."
        draw_mc_hud(im, d, dia_cnt, log_cnt, xp_lvl, xp_frac, 1, _G["heart"], _G["hunger"], _G["dia_item"], _G["log_item"], f"ApexVein » {chopped}/{tot} Oak Tree | {st}", (125, 255, 135))

    # ---- SCENE 4: LIVE 3D CAVE + DURABILITY GUARD ----
    elif t < S5_T:
        world = _G["cave_base"].copy()
        for coord in DIAMOND_COORDS:
            world[coord] = AIR
        small = render_voxel_scene(world, tex, emi, (10.0, 4.5, 12.0), math.sin(t * 0.4) * 0.05, -0.10, is_cave=True, t_anim=t)
        im = Image.fromarray(small, mode="RGB").resize((OUT_W, OUT_H), Image.Resampling.BILINEAR).filter(ImageFilter.GaussianBlur(radius=4)).convert("RGBA")
        # Dark glass scrim for crisp card contrast
        scrim = Image.new("RGBA", (OUT_W, OUT_H), (6, 10, 20, 145))
        im = Image.alpha_composite(im, scrim)
        d = ImageDraw.Draw(im)

        local = (t - S4_T) / max(0.1, S_DURS["s4"])
        drop_u = min(1.0, local / 0.42)
        dur_val = max(2, int(2031 - drop_u * 2029))
        locked = dur_val <= 2

        draw_top_pill(d, "SMART DURABILITY GUARD", (85, 255, 170) if locked else (255, 200, 75))
        border = (85, 255, 170, 255) if locked else (255, 105, 85, 255)
        d.rounded_rectangle([105, 495, 975, 1175], radius=36, fill=(12, 18, 30, 232), outline=border, width=6)
        im.paste(_G["pick_neth_card"], (OUT_W // 2 - 125, 560), _G["pick_neth_card"])

        lbl = "NETHERITE PICKAXE"
        d.text(((OUT_W - d.textlength(lbl, font=F_MED)) / 2, 835), lbl, font=F_MED, fill=(240, 248, 255, 255))

        bx0, by0, bx1, by1 = 185, 915, 895, 970
        d.rounded_rectangle([bx0, by0, bx1, by1], radius=16, fill=(24, 30, 44, 255), outline=(100, 115, 140, 255), width=3)
        frac = dur_val / 2031.0
        fill_w = max(20, int((bx1 - bx0 - 8) * frac))
        bcol = (70, 245, 130, 255) if frac > 0.35 else ((255, 205, 65, 255) if frac > 0.12 else (255, 72, 72, 255))
        d.rounded_rectangle([bx0 + 4, by0 + 4, bx0 + 4 + fill_w, by1 - 4], radius=12, fill=bcol)

        dt_txt = f"{dur_val} / 2031 DURABILITY"
        d.text(((OUT_W - d.textlength(dt_txt, font=F_HUD)) / 2, 998), dt_txt, font=F_HUD, fill=(242, 248, 255, 255))
        if locked:
            bt = "PAUSED SAFELY AT 2 — TOOL SAVED! ✓"
            bw = d.textlength(bt, font=F_SMALL) + 60
            d.rounded_rectangle([(OUT_W - bw) / 2, 1068, (OUT_W + bw) / 2, 1130], radius=22, fill=(14, 52, 42, 245), outline=(85, 255, 170, 255), width=3)
            d.text(((OUT_W - d.textlength(bt, font=F_SMALL)) / 2, 1082), bt, font=F_SMALL, fill=(135, 255, 205, 255))

        draw_caption(d, "DURABILITY GUARD: ON", "TOOL KABHI TOOTEGA NAHI!", (255, 212, 82))
        draw_mc_hud(im, d, dia_cnt, log_cnt, xp_lvl, xp_frac, 0, _G["heart"], _G["hunger"], _G["dia_item"], _G["log_item"],
                    "ApexVein Paused » Low Durability (2 Left)" if locked else "Mining safely...", (255, 212, 90) if locked else (120, 240, 255),
                    show_crosshair=False)

    # ---- SCENE 5: LIVE 3D CAVE BACKDROP + BRANDED CURSEFORGE END-CARD ----
    else:
        world = _G["cave_base"].copy()
        small = render_voxel_scene(world, tex, emi, (10.0, 4.6, 13.0 - (t - S5_T) * 0.25), math.sin(t * 0.5) * 0.08, -0.06, is_cave=True, t_anim=t)
        im = Image.fromarray(small, mode="RGB").resize((OUT_W, OUT_H), Image.Resampling.BILINEAR).filter(ImageFilter.GaussianBlur(radius=6)).convert("RGBA")
        scrim = Image.new("RGBA", (OUT_W, OUT_H), (5, 10, 20, 178))
        im = Image.alpha_composite(im, scrim)
        d = ImageDraw.Draw(im)

        local = min(1.0, (t - S5_T) / 0.45)
        zoom = 0.85 + 0.15 * math.sin(local * math.pi * 0.5)
        pulse = 1.0 + 0.025 * math.sin((t - S5_T) * 6.0)
        sz = int(430 * zoom * pulse)
        ico = _G["mod_icon"].resize((sz, sz), Image.Resampling.LANCZOS)

        gr = int(280 * zoom * pulse)
        d.ellipse([OUT_W // 2 - gr, 640 - gr, OUT_W // 2 + gr, 640 + gr], outline=(40, 242, 255, 145), width=8)
        d.ellipse([OUT_W // 2 - gr + 26, 640 - gr + 26, OUT_W // 2 + gr - 26, 640 + gr - 26], fill=(14, 52, 68, 125))
        im.paste(ico, (OUT_W // 2 - sz // 2, 640 - sz // 2), ico)

        t1 = "APEXVEIN"
        d.text(((OUT_W - d.textlength(t1, font=F_TITLE)) / 2, 920), t1, font=F_TITLE, fill=(248, 252, 255, 255))
        t2 = "by Apex Abhi  ·  Fabric"
        d.text(((OUT_W - d.textlength(t2, font=F_MED)) / 2, 1018), t2, font=F_MED, fill=(85, 248, 255, 255))
        t3 = "MC 1.21.8 – 1.21.11  &  26.1 – 26.4.1"
        d.text(((OUT_W - d.textlength(t3, font=F_SMALL)) / 2, 1090), t3, font=F_SMALL, fill=(205, 228, 245, 255))

        d.rounded_rectangle([140, 1190, 940, 1300], radius=55, fill=(240, 110, 35, 255), outline=(255, 220, 160, 255), width=5)
        ct = "DOWNLOAD ON CURSEFORGE"
        d.text(((OUT_W - d.textlength(ct, font=F_MED)) / 2, 1222), ct, font=F_MED, fill=(255, 255, 255, 255))

        tags = "Zero Mixins  ·  Auto-Pickup  ·  Press V"
        d.text(((OUT_W - d.textlength(tags, font=F_SMALL)) / 2, 1352), tags, font=F_SMALL, fill=(145, 255, 200, 255))
        pid = "Project ID: 1927636"
        d.text(((OUT_W - d.textlength(pid, font=F_HUD)) / 2, 1430), pid, font=F_HUD, fill=(175, 200, 225, 255))

    return im.convert("RGB").tobytes()


def main():
    t0 = time.time()
    total_frames = int(TOTAL_DUR * FPS)
    print(f"Rendering {total_frames} frames ({TOTAL_DUR:.2f}s @ {FPS}fps, 3D {RW}x{RH} -> {OUT_W}x{OUT_H}) across 4 cores...")

    qa_indices = {
        int((S1_T + 1.5) * FPS): "s1_cave",
        int((S2_HIT + 1.35) * FPS): "s2_vein",
        int((S3_T + 0.45) * FPS): "s3_forest",
        int((SAPLING_T + 0.25) * FPS): "s3_replant",
        int((GUARD_T + 2.1) * FPS): "s4_guard",
        int((S5_T + 1.0) * FPS): "s5_cta",
    }
    qa_imgs = {}

    ff = subprocess.Popen(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "rawvideo", "-vcodec", "rawvideo",
            "-s", f"{OUT_W}x{OUT_H}", "-pix_fmt", "rgb24", "-r", str(FPS),
            "-i", "-",
            "-i", str(MIXED_WAV),
            "-c:v", "libx264", "-preset", "medium", "-crf", "24",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart",
            "-c:a", "aac", "-b:a", "128k",
            "-shortest",
            str(OUT_MP4),
        ],
        stdin=subprocess.PIPE,
    )

    chunk = 32
    with ProcessPoolExecutor(max_workers=4, initializer=init_worker) as ex:
        for start in range(0, total_frames, chunk):
            end = min(total_frames, start + chunk)
            results = list(ex.map(render_frame, range(start, end)))
            for offset, raw in enumerate(results):
                fidx = start + offset
                ff.stdin.write(raw)
                if fidx in qa_indices:
                    qa_imgs[qa_indices[fidx]] = Image.frombytes("RGB", (OUT_W, OUT_H), raw)
            if end % 192 == 0 or end == total_frames:
                print(f"  Progress: {end}/{total_frames} frames ({time.time()-t0:.1f}s)")

    ff.stdin.close()
    rc = ff.wait()
    if rc != 0:
        raise RuntimeError(f"ffmpeg failed rc={rc}")

    order = ["s1_cave", "s2_vein", "s3_forest", "s3_replant", "s4_guard", "s5_cta"]
    sheet = Image.new("RGB", (320 * len(order), 569))
    for i, k in enumerate(order):
        if k in qa_imgs:
            sheet.paste(qa_imgs[k].resize((320, 569), Image.Resampling.LANCZOS), (i * 320, 0))
    sheet.save(QA_PATH, "JPEG", quality=90)

    mb = OUT_MP4.stat().st_size / (1024 * 1024)
    print(f"DONE v2: {OUT_MP4} ({mb:.2f} MB, {TOTAL_DUR:.2f}s, rendered in {time.time()-t0:.1f}s)")
    print(f"QA SHEET: {QA_PATH}")


if __name__ == "__main__":
    main()
