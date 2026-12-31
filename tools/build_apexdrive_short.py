#!/usr/bin/env python3
"""Render a polished 1080x1920 (9:16) YouTube Short for ApexDrive (39.9s)
combining the user's real gameplay clip + untouched natural 1.0x Hinglish voiceover
+ subtle original ApexDrive SFX + bold viral captions + branded end-card.
"""
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

REPO = Path("/home/antigravity/hollow-chime")
WORK = REPO / "shorts/work"
OUT_DIR = REPO / "shorts"
WORK.mkdir(parents=True, exist_ok=True)

VIDEO_IN = REPO / "2026-12-31 14-53-44-compressed.mp4"
VOICE_IN = REPO / "Abhi-2026-12-30-23-44-Bhai,-Minecraft-ke-kisi-bhi-mob-ko-ab-armed-vehi.mp3"
SFX_DIR = REPO / "apexdrive-264/src/main/resources/assets/apexdrive/sounds"
ICON_PATH = REPO / "apexdrive-264/src/main/resources/assets/apexdrive/icon.png"
OUT_MP4 = OUT_DIR / "ApexDrive-Short-1080x1920.mp4"

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

# Exact clip timeline (sums to 39.90s matching untouched real voiceover!)
SEGMENTS = [
    ("hook",    10.60, 4.60, False),  # Spider -> Arachno Mech-Walker transform
    ("rover",   22.00, 3.70, False),  # Apex Saddle -> Pocket Rover
    ("tank",    25.70, 6.20, False),  # Ironhorn Siege Tank -> Skyfeather Biplane
    ("fire",    38.20, 8.30, False),  # Flying & firing over snow peaks
    ("spider",  16.20, 3.70, False),  # Overhead 6-legged Spider Mech-Walker
    ("biplane", 32.20, 5.50, False),  # 3rd-person soaring Biplane + Nitro
    ("valley",  51.60, 3.00, False),  # Emerald valley sweep
    ("outro",   55.00, 4.90, True),   # Blurred hero parking + End-Card
]


def make_badge():
    W, H = 1080, 1920
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Sleek top pill badge (stays well clear of YouTube top bar)
    d.rounded_rectangle([250, 96, 830, 166], radius=35, fill=(10, 14, 22, 198), outline=(255, 138, 42, 235), width=3)
    icon = Image.open(ICON_PATH).convert("RGBA").resize((48, 48), Image.LANCZOS)
    im.paste(icon, (268, 107), icon)
    f = ImageFont.truetype(FONT_BOLD, 30)
    d.text((330, 113), "APEXDRIVE", font=f, fill=(255, 245, 232, 255))
    f2 = ImageFont.truetype(FONT_MONO, 22)
    d.text((536, 118), "•  MC 26.1–26.4.1", font=f2, fill=(110, 235, 255, 255))
    out = WORK / "badge.png"
    im.save(out)
    return out


def make_endcard():
    W, H = 1080, 1920
    im = Image.new("RGBA", (W, H), (6, 9, 16, 196))
    d = ImageDraw.Draw(im)

    # Soft orange/cyan ambient glow behind card
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([180, 460, 900, 1180], fill=(255, 118, 32, 68))
    gd.ellipse([260, 820, 820, 1380], fill=(0, 215, 255, 52))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=70))
    im = Image.alpha_composite(im, glow)
    d = ImageDraw.Draw(im)

    # Central rounded glass card
    d.rounded_rectangle([96, 480, 984, 1440], radius=36, fill=(14, 19, 30, 232), outline=(255, 138, 42, 240), width=4)

    # Real ApexDrive icon
    icon = Image.open(ICON_PATH).convert("RGBA").resize((240, 240), Image.LANCZOS)
    mask = Image.new("L", (240, 240), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, 239, 239], radius=36, fill=255)
    im.paste(icon, (420, 540), mask)
    d.rounded_rectangle([420, 540, 660, 780], radius=36, outline=(110, 235, 255, 220), width=4)

    f_title = ImageFont.truetype(FONT_BOLD, 88)
    f_sub = ImageFont.truetype(FONT_BOLD, 34)
    f_cta = ImageFont.truetype(FONT_BOLD, 40)
    f_tag = ImageFont.truetype(FONT_MONO, 28)

    def centered(text, y, font, fill):
        bb = d.textbbox((0, 0), text, font=font)
        d.text(((W - (bb[2] - bb[0])) // 2, y), text, font=font, fill=fill)

    centered("APEXDRIVE", 820, f_title, (255, 250, 240, 255))
    centered("13 Mob Vehicles • Weapons • Nitro", 942, f_sub, (255, 184, 86, 255))

    # CTA pill button
    d.rounded_rectangle([176, 1060, 904, 1188], radius=24, fill=(235, 104, 24, 255), outline=(255, 224, 160, 255), width=4)
    centered("SEARCH ON CURSEFORGE", 1098, f_cta, (255, 255, 255, 255))

    centered("Fabric • MC 26.1 – 26.4.1", 1246, f_tag, (110, 235, 255, 255))
    centered("By Apex Abhi  •  Zero Block Griefing", 1310, f_tag, (195, 212, 226, 235))

    out = WORK / "endcard.png"
    im.save(out)
    return out


def make_captions_ass():
    # Safe mobile Shorts bottom area (MarginV=350 clears YouTube UI overlay cleanly!)
    header = """[Script Info]
Title: ApexDrive Short Captions
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Main,DejaVu Sans,64,&H00FFFFFF,&H0000A5FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,7,3,2,70,70,690,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    # Exact phrase sync matching untouched natural 39.89s voiceover & on-screen vehicles
    cues = [
        ("0:00:00.05", "0:00:04.50", r"MINECRAFT KE MOBS AB\N{\c&H003CE6FF&}ARMED VEHICLES!{\c&H00FFFFFF&}"),
        ("0:00:04.55", "0:00:08.15", r"{\c&H0052FFA0&}APEX SADDLE{\c&H00FFFFFF&} SE\NRIGHT-CLICK KARO"),
        ("0:00:08.25", "0:00:11.30", r"HAR MOB → {\c&H003CE6FF&}CUSTOM VEHICLE!{\c&H00FFFFFF&}"),
        ("0:00:11.35", "0:00:14.55", r"TANK • {\c&H00FFD24A&}BIPLANE • ROVER!{\c&H00FFFFFF&}"),
        ("0:00:14.70", "0:00:19.00", r"{\c&H003CE6FF&}V / RIGHT-CLICK{\c&H00FFFFFF&} SE\NMISSILES & ROCKETS FIRE!"),
        ("0:00:19.05", "0:00:22.75", r"BLOCKS {\c&H0052FFA0&}BILKUL BREAK{\c&H00FFFFFF&}\NNAHI HOTE!"),
        ("0:00:23.15", "0:00:26.35", r"SPIDER → {\c&H004A55FF&}6-LEGGED\NMECH-WALKER!{\c&H00FFFFFF&}"),
        ("0:00:26.70", "0:00:29.40", r"CHICKEN → {\c&H00FFD24A&}FLYING BIPLANE!{\c&H00FFFFFF&}"),
        ("0:00:29.45", "0:00:31.95", r"{\c&H00FFFF55&}G DABAO → NITRO BOOST!{\c&H00FFFFFF&}"),
        ("0:00:32.10", "0:00:34.75", r"TOTAL {\c&H003CE6FF&}13 MOB-SHAPED{\c&H00FFFFFF&}\NVEHICLES!"),
    ]
    lines = [header.strip()]
    for s, e, txt in cues:
        lines.append(f"Dialogue: 0,{s},{e},Main,,0,0,0,,{{\\fad(80,80)}}{txt}")
    out = WORK / "captions.ass"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


def run(cmd):
    print(">>", " ".join(str(c) for c in cmd[:10]), "...")
    subprocess.run(cmd, check=True)


def main():
    badge = make_badge()
    endcard = make_endcard()
    captions = make_captions_ass()

    # 1. Build concatenated 1080x1920 30fps video + ducked original audio
    concat_parts = []
    for idx, (name, start, dur, blur) in enumerate(SEGMENTS):
        part = WORK / f"part_{idx}_{name}.mp4"
        vf = "scale=1080:1920:flags=lanczos,unsharp=5:5:0.45:5:5:0.0,fps=30,format=yuv420p"
        if blur:
            vf += ",boxblur=18:3,eq=brightness=-0.12:saturation=0.85"
        run([
            "ffmpeg", "-y", "-ss", str(start), "-t", str(dur),
            "-i", str(VIDEO_IN),
            "-vf", vf,
            "-af", "aresample=48000,aformat=channel_layouts=stereo",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
            "-c:a", "aac", "-b:a", "160k",
            str(part),
        ])
        concat_parts.append(part)

    concat_list = WORK / "concat.txt"
    concat_list.write_text("\n".join(f"file '{p}'" for p in concat_parts) + "\n")
    joined = WORK / "joined.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_list), "-c", "copy", str(joined)])

    # 2. Composite badge + endcard + captions + untouched natural 1.0x voiceover + subtle ApexDrive SFX
    sfx_transform = SFX_DIR / "transform_in.ogg"
    sfx_missile = SFX_DIR / "missile_launch.ogg"
    sfx_nitro = SFX_DIR / "nitro_boost.ogg"

    filter_complex = (
        # Visual overlays
        "[0:v][1:v]overlay=0:0:enable='lt(t,35.0)'[vb];"
        "[2:v]format=rgba,fade=t=in:st=35.0:d=0.35:alpha=1[ec];"
        "[vb][ec]overlay=0:0:enable='gte(t,35.0)'[vc];"
        f"[vc]ass={captions}[vout];"
        # Audio mix: untouched natural voice (1.0x speed!) + quiet game audio + crisp subtle SFX
        "[0:a]volume=0.14[ga];"
        "[3:a]atrim=0:39.9,asetpts=PTS-STARTPTS,loudnorm=I=-14:TP=-1.5:LRA=11[vo];"
        "[4:a]volume=0.28,adelay=450|450[sx1];"
        "[4:a]volume=0.24,adelay=8350|8350[sx2];"
        "[5:a]volume=0.26,adelay=14900|14900[sx3];"
        "[6:a]volume=0.30,adelay=29450|29450[sx4];"
        "[ga][vo][sx1][sx2][sx3][sx4]amix=inputs=6:duration=first:dropout_transition=0:normalize=0,"
        "alimiter=limit=0.95[aout]"
    )

    run([
        "ffmpeg", "-y",
        "-i", str(joined),
        "-i", str(badge),
        "-loop", "1", "-t", "39.9", "-i", str(endcard),
        "-i", str(VOICE_IN),
        "-i", str(sfx_transform),
        "-i", str(sfx_missile),
        "-i", str(sfx_nitro),
        "-filter_complex", filter_complex,
        "-map", "[vout]", "-map", "[aout]",
        "-t", "39.9",
        "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-movflags", "+faststart",
        str(OUT_MP4),
    ])

    print(f"DONE! Rendered {OUT_MP4} ({OUT_MP4.stat().st_size / (1024*1024):.2f} MB)")


if __name__ == "__main__":
    main()
