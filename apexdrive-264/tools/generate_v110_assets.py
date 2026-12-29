#!/usr/bin/env python3
"""Generate the 6 new mob-shaped vehicle textures and 4 weapon .ogg sounds for ApexDrive v1.1.0."""
import math
import os
import random
import struct
import subprocess
import wave
from PIL import Image, ImageDraw

RES = "/home/antigravity/hollow-chime/apexdrive-26/src/main/resources/assets/apexdrive"
TEX_ENTITY = os.path.join(RES, "textures/entity")
SOUNDS = os.path.join(RES, "sounds")
os.makedirs(TEX_ENTITY, exist_ok=True)
os.makedirs(SOUNDS, exist_ok=True)


def paint_sheet(name, primary, secondary, accent, metal, dark, wheel, glow, face_pattern=None):
    im = Image.new("RGBA", (64, 64), primary + (255,))
    dr = ImageDraw.Draw(im)
    rng = random.Random(name)

    for y in range(32):
        for x in range(32):
            d = rng.randint(-10, 10)
            im.putpixel((x, y), tuple(max(0, min(255, v + d)) for v in primary) + (255,))
    dr.rectangle([0, 0, 31, 31], outline=dark + (255,))
    dr.line([0, 16, 31, 16], fill=dark + (255,))
    dr.line([16, 0, 16, 31], fill=dark + (255,))
    for rx, ry in [(2, 2), (29, 2), (2, 14), (29, 14), (2, 18), (29, 18), (2, 29), (29, 29)]:
        im.putpixel((rx, ry), metal + (255,))

    # Secondary trim / stripes
    dr.rectangle([32, 0, 63, 31], fill=secondary + (255,))
    for y in range(0, 32, 8):
        dr.rectangle([32, y, 63, y + 2], fill=accent + (255,))
    dr.rectangle([32, 0, 63, 31], outline=dark + (255,))

    # Wheels / treads / legs
    dr.rectangle([0, 32, 31, 63], fill=wheel + (255,))
    for y in range(34, 62, 4):
        dr.line([0, y, 31, y], fill=dark + (255,))
    for x in range(4, 30, 8):
        dr.rectangle([x, 42, x + 2, 52], fill=metal + (255,))

    # Glowing core / eyes / plasma
    dr.rectangle([32, 32, 47, 47], fill=glow + (255,))
    hi = tuple(min(255, v + 65) for v in glow)
    dr.rectangle([35, 35, 44, 44], fill=hi + (255,))

    # Metallic frame / launchers / barrels
    dr.rectangle([48, 32, 63, 47], fill=metal + (255,))
    for y in range(32, 48, 4):
        dr.line([48, y, 63, y], fill=dark + (255,))

    # Visor / windshield / face plate (32,48)-(64,64)
    dr.rectangle([32, 48, 63, 63], fill=secondary + (255,))
    if face_pattern == "creeper":
        dr.rectangle([32, 48, 63, 63], fill=(74, 178, 68, 255))
        dr.rectangle([37, 52, 42, 56], fill=(12, 18, 12, 255))
        dr.rectangle([53, 52, 58, 56], fill=(12, 18, 12, 255))
        dr.rectangle([44, 55, 51, 61], fill=(12, 18, 12, 255))
        dr.rectangle([41, 57, 44, 63], fill=(12, 18, 12, 255))
        dr.rectangle([51, 57, 54, 63], fill=(12, 18, 12, 255))
    elif face_pattern == "spider":
        dr.rectangle([32, 48, 63, 63], fill=(28, 22, 32, 255))
        for ex in (35, 41, 50, 56):
            dr.rectangle([ex, 53, ex + 3, 56], fill=(255, 28, 48, 255))
    elif face_pattern == "slime":
        dr.rectangle([32, 48, 63, 63], fill=(96, 224, 88, 255))
        dr.rectangle([38, 53, 42, 57], fill=(24, 64, 24, 255))
        dr.rectangle([52, 53, 56, 57], fill=(24, 64, 24, 255))
        dr.rectangle([45, 58, 49, 61], fill=(24, 64, 24, 255))
    elif face_pattern == "skeleton":
        dr.rectangle([32, 48, 63, 63], fill=(218, 214, 200, 255))
        dr.rectangle([37, 52, 43, 56], fill=(28, 28, 30, 255))
        dr.rectangle([51, 52, 57, 56], fill=(28, 28, 30, 255))
        dr.rectangle([46, 57, 49, 59], fill=(28, 28, 30, 255))
        dr.rectangle([38, 61, 56, 63], fill=(40, 40, 44, 255))
    else:
        dr.rectangle([32, 48, 63, 63], fill=(54, 108, 142, 255))
        dr.line([34, 52, 50, 62], fill=(176, 232, 250, 255), width=2)
    dr.rectangle([32, 48, 63, 63], outline=dark + (255,))
    im.save(os.path.join(TEX_ENTITY, name), "PNG")


def write_ogg(filename, samples, sr=22050):
    wav_path = f"/tmp/{filename}.wav"
    ogg_path = os.path.join(SOUNDS, filename)
    with wave.open(wav_path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        buf = bytearray()
        for v in samples:
            buf.extend(struct.pack("<h", int(max(-1.0, min(1.0, v)) * 32000)))
        wf.writeframes(bytes(buf))
    subprocess.run(["oggenc", "-q", "4", "-Q", "-o", ogg_path, wav_path], check=True)
    os.remove(wav_path)


if __name__ == "__main__":
    paint_sheet("creeper.png", (72, 168, 62), (44, 96, 40), (242, 214, 56), (92, 104, 88), (20, 38, 18), (34, 38, 34), (168, 255, 72), "creeper")
    paint_sheet("spider.png", (42, 34, 46), (76, 28, 38), (228, 42, 56), (94, 88, 104), (16, 12, 18), (28, 22, 28), (255, 36, 56), "spider")
    paint_sheet("wolf.png", (196, 198, 206), (112, 118, 132), (224, 56, 56), (146, 156, 170), (26, 28, 34), (36, 38, 44), (92, 228, 255))
    paint_sheet("slime.png", (86, 206, 78), (52, 148, 56), (186, 255, 118), (116, 178, 112), (20, 56, 22), (34, 84, 34), (148, 255, 92), "slime")
    paint_sheet("skeleton.png", (214, 210, 196), (78, 82, 92), (168, 228, 255), (156, 156, 152), (32, 32, 36), (44, 42, 40), (148, 232, 255), "skeleton")
    paint_sheet("golem.png", (166, 174, 182), (82, 128, 114), (242, 178, 56), (118, 126, 136), (26, 30, 36), (40, 44, 48), (255, 148, 42))

    sr = 22050
    rng = random.Random(101)
    # missile_launch.ogg
    n = int(sr * 0.55)
    lp = 0.0
    s = []
    for i in range(n):
        t = i / sr
        lp = lp * 0.72 + rng.uniform(-1, 1) * 0.28
        wh = math.sin(2 * math.pi * (420 - 240 * t) * t) * 0.35
        env = min(1.0, t / 0.03) * ((1 - t / 0.55) ** 0.9)
        s.append((lp * 1.1 + wh) * env * 0.85)
    write_ogg("missile_launch.ogg", s, sr)

    # cannon_boom.ogg
    n = int(sr * 0.75)
    lp = 0.0
    s = []
    for i in range(n):
        t = i / sr
        lp = lp * 0.88 + rng.uniform(-1, 1) * 0.12
        sub = math.sin(2 * math.pi * (110 * math.exp(-t * 4.5)) * t)
        env = math.exp(-t * 4.2)
        s.append((sub * 0.8 + lp * 1.2) * env * 0.9)
    write_ogg("cannon_boom.ogg", s, sr)

    # plasma_fire.ogg
    n = int(sr * 0.32)
    ph = 0.0
    s = []
    for i in range(n):
        t = i / sr
        ph += 2 * math.pi * (1150 * math.exp(-t * 7.5)) / sr
        env = math.exp(-t * 9.0)
        s.append((math.sin(ph) * 0.7 + math.sin(ph * 2) * 0.3) * env * 0.75)
    write_ogg("plasma_fire.ogg", s, sr)

    # rapid_shot.ogg
    n = int(sr * 0.16)
    s = []
    for i in range(n):
        t = i / sr
        env = math.exp(-t * 28.0)
        w = math.sin(2 * math.pi * (380 - 1500 * t) * t) + 0.5 * rng.uniform(-1, 1)
        s.append(w * env * 0.7)
    write_ogg("rapid_shot.ogg", s, sr)

    print("Generated 6 mob-shaped vehicle textures and 4 weapon sounds!")
