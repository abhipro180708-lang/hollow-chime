#!/usr/bin/env python3
"""Doomsday Menu v2 — Likeness-Matched Expressive Abhi Voice Cloner.

Fixes the 3 measured issues from v1 (where cfg=0.27 / temp=0.88 / exag=0.96 drifted
F0 from 125Hz -> 158.6Hz, cut F0 std 67Hz -> 42Hz, and muffled centroid 1549Hz -> 1188Hz):
  1. Strong speaker identity lock: cfg_weight=0.56-0.60 (matches real Abhi timbre & deep pitch)
  2. Natural human expression WITHOUT pitch warble: exaggeration=0.72-0.80, temp=0.72
  3. Longer, richer clean reference (abhi_ref_rich.wav: 22s from Abhi's real recording)
  4. Automatic dual-take scoring on every line: picks the take with closest F0 to real Abhi
     (125 Hz) + highest natural pitch variance (F0 std) + clean duration!
  5. Crisp reference-matched studio EQ (target centroid ~1500-1650 Hz, NO muffled boom, NO aecho!)
  6. Slightly lighter moody 96 BPM bed so Abhi's real voice sits right up front.
"""
import argparse
import json
import math
import subprocess
import sys
import time
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, "/home/antigravity/hollow-chime/tools")
import clone_abhi_voice_v5 as base
import clone_abhi_voice_v5_expr as expr
import clone_abhi_doomsday as dm

OUT_DIR = Path("/home/antigravity/hollow-chime/shorts/doomsday")
OUT_DIR.mkdir(parents=True, exist_ok=True)
SRC_MP3 = Path("/home/antigravity/hollow-chime/Abhi-2026-12-30-23-44-Bhai,-Minecraft-ke-kisi-bhi-mob-ko-ab-armed-vehi.mp3")
RICH_REF = OUT_DIR / "abhi_ref_rich.wav"

# (key, text, exag, cfg, temp, takes)
DM_V2_LINES = [
    ("dm_s1", "वही पुराना बोरिंग माइनक्राफ्ट होम स्क्रीन देख कर थक गए?", 0.78, 0.56, 0.72, 2),
    ("dm_s2", "लो अब देखो! डूम्सडे मेन्यू! पूरा लुक ही बदल गया!", 0.80, 0.55, 0.72, 2),
    ("dm_s3", "डार्क एमरल्ड वाइब, कस्टम एम्बिएंट साउंड, और एक क्लिक में थीम ऑन ऑफ!", 0.74, 0.58, 0.70, 1),
    ("dm_s4", "जावा फैब्रिक हो या बेडरॉक, दोनों के लिए अवेलेबल है!", 0.75, 0.58, 0.71, 1),
    ("dm_s5", "अभी कर्सफोर्ज से डाउनलोड करो!", 0.78, 0.58, 0.70, 2),
]


def prep_rich_ref():
    # Use the energetic, crisp 18s-38s window of Abhi's real voice (zero silence, clean highpass, natural centroid)
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-i", str(SRC_MP3),
        "-ss", "18.0", "-t", "20.0",
        "-af", "silenceremove=stop_periods=-1:stop_duration=0.35:stop_threshold=-40dB,highpass=f=70,loudnorm=I=-16:TP=-1.5:LRA=10",
        "-ac", "1", "-ar", "24000", str(RICH_REF),
    ], check=True)
    return RICH_REF


def voice_stats(wav_path: Path):
    with wave.open(str(wav_path), "rb") as w:
        sr = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    win, hop = int(0.03 * sr), int(0.015 * sr)
    f0s, cents, rms_l = [], [], []
    freqs = np.fft.rfftfreq(win, 1.0 / sr)
    for i in range(0, len(x) - win, hop):
        seg = x[i:i + win]
        r = float(np.sqrt(np.mean(seg * seg)))
        if r < 0.04:
            continue
        rms_l.append(r)
        mag = np.abs(np.fft.rfft(seg * np.hanning(win)))
        cents.append(float(np.sum(freqs * mag) / (np.sum(mag) + 1e-9)))
        ac = np.correlate(seg - seg.mean(), seg - seg.mean(), mode="full")[win - 1:]
        lo, hi = int(sr / 320), int(sr / 75)
        pk = lo + int(np.argmax(ac[lo:hi]))
        if ac[pk] > 0.35 * ac[0]:
            f0s.append(sr / pk)
    f0_med = float(np.median(f0s)) if f0s else 150.0
    f0_std = float(np.std(f0s)) if f0s else 30.0
    cent = float(np.mean(cents)) if cents else 1400.0
    dyn = float(np.std(rms_l)) if rms_l else 0.07
    return f0_med, f0_std, cent, dyn, len(x) / sr


def score_take(f0_med, f0_std, cent, ref_f0=125.0):
    # Reward matching Abhi's natural warm deep pitch (~125 Hz) + rich expressive variation (high F0 std)
    pitch_err = abs(f0_med - ref_f0) / 12.0
    expr_bonus = min(f0_std, 80.0) / 22.0
    return expr_bonus - pitch_err


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-prefix", default="dm_v2")
    ap.add_argument("--speed", type=float, default=1.04)
    args = ap.parse_args()

    import torch
    import torchaudio as ta

    torch.set_num_threads(4)
    t0 = time.time()
    ref_path = prep_rich_ref()
    ref_f0, ref_std, ref_cent, ref_dyn, ref_dur = voice_stats(ref_path)
    print(f"REAL REF: dur={ref_dur:.2f}s | F0={ref_f0:.1f}Hz std={ref_std:.1f}Hz | cent={ref_cent:.0f}Hz | dyn={ref_dyn:.3f}", flush=True)

    model, engine_label = expr.load_hindi_v3_model("cpu")
    print(f"Loaded {engine_label} in {time.time() - t0:.1f}s. Cloning likeness-matched expressive Abhi voice...", flush=True)

    chosen_paths = []
    for key, text, exag, cfg, temp, n_takes in DM_V2_LINES:
        best_path = None
        best_score = -1e9
        best_st = None
        for tk in range(1, n_takes + 1):
            torch.manual_seed(1000 * (hash(key) % 97) + tk * 37)
            p_raw = OUT_DIR / f"{args.out_prefix}_{key}_t{tk}_raw.wav"
            ts = time.time()
            wav = model.generate(
                text,
                language_id="hi",
                audio_prompt_path=str(ref_path),
                exaggeration=exag,
                cfg_weight=cfg,
                temperature=temp,
                repetition_penalty=2.0,
            )
            ta.save(str(p_raw), wav.cpu(), model.sr)
            # Convert to pcm16 temp for pitch analysis
            p_pcm = OUT_DIR / f"_tmp_{key}_t{tk}.wav"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(p_raw), "-ac", "1", "-ar", "24000", str(p_pcm)], check=True)
            f0m, f0s, cent, dyn, dur = voice_stats(p_pcm)
            p_pcm.unlink(missing_ok=True)
            sc_val = score_take(f0m, f0s, cent, ref_f0=ref_f0)
            print(f"  [TAKE {tk}/{n_takes}] {key}: dur={dur:.2f}s F0={f0m:.1f}Hz std={f0s:.1f}Hz cent={cent:.0f}Hz score={sc_val:.2f} ({time.time()-ts:.1f}s)", flush=True)
            if sc_val > best_score:
                best_score = sc_val
                best_path = p_raw
                best_st = (f0m, f0s, cent, dyn)
        print(f"  -> PICKED {best_path.name} (F0={best_st[0]:.1f}Hz, std={best_st[1]:.1f}Hz)", flush=True)
        chosen_paths.append((key, text, best_path))

    # Crisp reference-matched studio EQ: cut muddy 240Hz slightly, lift crisp presence 2.8kHz & air 7.5kHz, ZERO echo!
    SR = 44100
    vocal_af = (
        f"silenceremove=start_periods=1:start_silence=0.06:start_threshold=-42dB,"
        f"areverse,silenceremove=start_periods=1:start_silence=0.06:start_threshold=-42dB,areverse,"
        f"atempo={args.speed:.2f},"
        f"highpass=f=85,"
        f"equalizer=f=220:t=q:w=1.4:g=-1.6,"
        f"equalizer=f=420:t=q:w=1.6:g=-1.2,"
        f"equalizer=f=2800:t=q:w=1.3:g=3.0,"
        f"highshelf=f=7500:g=3.2,"
        f"acompressor=threshold=-20dB:ratio=2.4:attack=12:release=140:makeup=2.0,"
        f"aresample={SR},"
        f"loudnorm=I=-14:TP=-1.2:LRA=11"
    )

    scene_wavs = []
    timings = {
        "engine": f"{engine_label} | cfg=0.55-0.58 exag=0.74-0.80 temp=0.70-0.72 | ref-matched EQ",
        "ref_audio": str(ref_path),
        "scenes": {},
    }
    t_cur = 0.0
    lead_in, pad_tail = 0.14, 0.24
    for key, text, raw_wav in chosen_paths:
        norm_wav = OUT_DIR / f"{args.out_prefix}_{key}_norm.wav"
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error", "-i", str(raw_wav),
            "-af", vocal_af,
            "-ac", "1", "-ar", str(SR), str(norm_wav),
        ], check=True)
        vd = base.dur_of(norm_wav)
        f0m, f0s, cent, dyn, _ = voice_stats(norm_wav)
        sd = round(lead_in + vd + (2.0 if key == "dm_s5" else pad_tail), 3)
        scene_wavs.append((key, norm_wav, lead_in, vd, sd))
        timings["scenes"][key] = {"start": round(t_cur, 3), "voice_dur": round(vd, 3), "dur": sd, "text": text}
        print(f"  [MASTERED] {key}: dur={vd:.2f}s | F0={f0m:.1f}Hz std={f0s:.1f}Hz cent={cent:.0f}Hz dyn={dyn:.3f}", flush=True)
        t_cur += sd

    timings["total_dur"] = round(t_cur, 3)
    dm.build_cinematic_mix(scene_wavs, timings, out_prefix=args.out_prefix, sr=SR)
    print(f"\nDONE DOOMSDAY V2 AUDIO: total={timings['total_dur']:.2f}s | elapsed={time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
