#!/usr/bin/env python3
"""ApexShade v1.0.0 — Likeness-Matched Expressive Abhi Voice Cloner (~23-25s).

Uses proven Doomsday v2 recipe (closest match to real Abhi 125 Hz / 67 Hz std / 1549 Hz cent):
  - Dedicated Hindi V3 finetune (ResembleAI/Chatterbox-Multilingual-hi, MIT)
  - Rich 20s reference clip (abhi_ref_rich.wav, kept strictly private on VM)
  - Strong speaker lock cfg=0.55-0.58, natural exag=0.74-0.80, stable temp=0.70-0.72
  - Dual-take auto-scoring on key lines (closest F0 + highest F0 std)
  - Reference-matched bright studio EQ (no metallic echo)
  - Warm golden-hour 106 BPM chill-hop acoustic groove + soft slider whooshes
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
import clone_abhi_doomsday_v2 as v2

OUT_DIR = Path("/home/antigravity/hollow-chime/shorts/apexshade")
OUT_DIR.mkdir(parents=True, exist_ok=True)
REF_PATH = Path("/home/antigravity/hollow-chime/shorts/doomsday/abhi_ref_rich.wav")

# Short punchy Hinglish lines for ~23-24s snappy split-screen Short
# (key, text, exag, cfg, temp, takes)
AS_LINES = [
    ("as_s1", "लो पीसी पर भी आरटीएक्स जैसा लुक चाहिए?", 0.78, 0.56, 0.72, 2),
    ("as_s2", "एपेक्सशेड देखो! लेफ्ट वनीला है, और राइट गोल्डन आरटीएक्स लाइट!", 0.80, 0.55, 0.72, 2),
    ("as_s3", "गर्म टॉर्च लाइट, चमकता पानी, और सॉफ्ट शैडो!", 0.76, 0.57, 0.71, 1),
    ("as_s4", "पोटैटो, बैलेंस्ड, और हाई... तीन प्रोफाइल आइरिस और ऑप्टिफाइन के लिए!", 0.75, 0.58, 0.70, 1),
    ("as_s5", "अभी कर्सफोर्ज से एपेक्सशेड डाउनलोड करो!", 0.78, 0.58, 0.70, 2),
]


def build_warm_groove_mix(scene_wavs, timings, out_prefix="as_abhi", sr=44100):
    total = timings["total_dur"]
    voice = np.zeros(int(math.ceil(total * sr)) + sr, dtype=np.float32)
    for key, wav, li, vd, sd in scene_wavs:
        with wave.open(str(wav), "rb") as w:
            raw = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        st = int((timings["scenes"][key]["start"] + li) * sr)
        end = min(len(voice), st + len(raw))
        voice[st:end] += raw[:end - st]
    voice = voice[:int(total * sr)]

    sfx = np.zeros(len(voice), dtype=np.float32)
    beat = 60.0 / 106.0  # Warm chill-hop golden-hour groove (distinct from 132/136 EDM & 96 drone!)

    # Warm Fmaj7 - Em7 - Dm7 - Cmaj7 electric-piano-like chords
    chords = [
        (174.61, 220.00, 261.63, 329.63),  # Fmaj7
        (164.81, 196.00, 246.94, 293.66),  # Em7
        (146.83, 174.61, 220.00, 261.63),  # Dm7
        (130.81, 164.81, 196.00, 246.94),  # Cmaj7
    ]
    bar_len = beat * 4.0
    n_bars = int(total / bar_len) + 1
    for bar in range(n_bars):
        i0 = int(bar * bar_len * sr)
        n = min(int(bar_len * sr), len(sfx) - i0)
        if n <= 0:
            break
        dt = np.arange(n, dtype=np.float32) / sr
        env = np.minimum(1.0, dt / 0.08) * np.exp(-dt * 0.55)
        ch = chords[bar % len(chords)]
        pad = sum(np.sin(2.0 * math.pi * f * dt) + 0.25 * np.sin(2.0 * math.pi * f * 2.0 * dt) for f in ch)
        sfx[i0:i0 + n] += (pad * 0.042 * env).astype(np.float32)

    # Soft lo-fi kick + gentle brush hat
    for b in range(int(total / beat) + 1):
        i0 = int(b * beat * sr)
        if i0 >= len(sfx):
            break
        if b % 2 == 0:
            nk = min(int(0.18 * sr), len(sfx) - i0)
            kt = np.arange(nk, dtype=np.float32) / sr
            fe = 95.0 * np.exp(-kt * 22.0) + 46.0
            sfx[i0:i0 + nk] += np.sin(2.0 * math.pi * np.cumsum(fe) / sr) * np.exp(-kt * 14.0) * 0.19
        ih = int((b * beat + beat * 0.5) * sr)
        if ih < len(sfx):
            nh = min(int(0.05 * sr), len(sfx) - ih)
            ht = np.arange(nh, dtype=np.float32) / sr
            rng = np.random.default_rng(b + 314)
            sfx[ih:ih + nh] += rng.standard_normal(nh).astype(np.float32) * np.exp(-ht * 70.0) * 0.025

    def add_whoosh(t_sec, amp=0.14, dur=0.35):
        i0 = int(t_sec * sr)
        n = min(int(dur * sr), len(sfx) - i0)
        if i0 < 0 or n <= 0:
            return
        dt = np.arange(n, dtype=np.float32) / sr
        env = np.sin(math.pi * dt / dur) ** 1.4
        sw = np.sin(2 * math.pi * (280 + 950 * (dt / dur)) * dt)
        sfx[i0:i0 + n] += sw * env * amp

    def add_sparkle(t_sec, freq=783.99, amp=0.11, dur=0.55):
        i0 = int(t_sec * sr)
        n = min(int(dur * sr), len(sfx) - i0)
        if i0 < 0 or n <= 0:
            return
        dt = np.arange(n, dtype=np.float32) / sr
        sfx[i0:i0 + n] += (np.sin(2 * math.pi * freq * dt) + 0.3 * np.sin(2 * math.pi * freq * 2.0 * dt)) * np.exp(-dt * 6.5) * amp

    sc = timings["scenes"]
    s1, s2, s3, s4, s5 = (sc[k]["start"] for k in ("as_s1", "as_s2", "as_s3", "as_s4", "as_s5"))
    timings["slider_t"] = round(s2 + 0.25, 3)

    add_sparkle(s1 + 0.10, 523.25, 0.09, 0.6)
    add_whoosh(timings["slider_t"], 0.15, 0.38)
    add_sparkle(timings["slider_t"] + 0.20, 659.25, 0.12, 0.6)
    add_whoosh(s3, 0.13, 0.30)
    add_sparkle(s3 + 0.18, 783.99, 0.11, 0.55)
    for i, fr in enumerate((523.25, 659.25, 783.99)):
        add_sparkle(s4 + 0.35 + i * 0.55, fr, 0.10, 0.45)
    add_whoosh(s5, 0.14, 0.32)
    for off, fr in ((0.06, 523.25), (0.16, 659.25), (0.26, 783.99), (0.36, 1046.5)):
        add_sparkle(s5 + off, fr, 0.12, 0.85)

    env = np.convolve(np.abs(voice), np.ones(int(0.08 * sr)) / int(0.08 * sr), mode="same")
    duck = 1.0 - 0.58 * np.clip(env * 5.0, 0.0, 1.0)
    mixed = voice * 0.98 + sfx * 0.56 * duck
    peak = max(1e-4, float(np.max(np.abs(mixed))))
    mixed = np.clip(mixed / peak * 0.92, -1.0, 1.0)

    def write_wav(path, arr):
        pcm = (arr * 32767.0).astype(np.int16)
        with wave.open(str(path), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
            w.writeframes(pcm.tobytes())

    write_wav(OUT_DIR / f"{out_prefix}_voice.wav", voice)
    write_wav(OUT_DIR / f"{out_prefix}_sfx.wav", sfx)
    write_wav(OUT_DIR / f"{out_prefix}_mixed.wav", mixed)
    (OUT_DIR / f"{out_prefix}_timings.json").write_text(json.dumps(timings, indent=2, ensure_ascii=False))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-prefix", default="as_abhi")
    ap.add_argument("--speed", type=float, default=1.05)
    args = ap.parse_args()

    import torch
    import torchaudio as ta

    torch.set_num_threads(4)
    t0 = time.time()
    ref_path = REF_PATH if REF_PATH.exists() else v2.prep_rich_ref()
    ref_f0, ref_std, ref_cent, ref_dyn, ref_dur = v2.voice_stats(ref_path)
    print(f"REAL REF: dur={ref_dur:.2f}s | F0={ref_f0:.1f}Hz std={ref_std:.1f}Hz | cent={ref_cent:.0f}Hz", flush=True)

    model, engine_label = expr.load_hindi_v3_model("cpu")
    print(f"Loaded {engine_label} in {time.time() - t0:.1f}s. Cloning ApexShade Abhi voice...", flush=True)

    chosen = []
    for key, text, exag, cfg, temp, n_takes in AS_LINES:
        best_p, best_sc, best_st = None, -1e9, None
        for tk in range(1, n_takes + 1):
            torch.manual_seed(2000 * (hash(key) % 89) + tk * 41)
            p_raw = OUT_DIR / f"{args.out_prefix}_{key}_t{tk}_raw.wav"
            ts = time.time()
            wav = model.generate(
                text, language_id="hi", audio_prompt_path=str(ref_path),
                exaggeration=exag, cfg_weight=cfg, temperature=temp, repetition_penalty=2.0,
            )
            ta.save(str(p_raw), wav.cpu(), model.sr)
            p_pcm = OUT_DIR / f"_tmp_{key}_t{tk}.wav"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(p_raw), "-ac", "1", "-ar", "24000", str(p_pcm)], check=True)
            f0m, f0s, cent, dyn, dur = v2.voice_stats(p_pcm)
            p_pcm.unlink(missing_ok=True)
            sc_v = v2.score_take(f0m, f0s, cent, ref_f0=ref_f0)
            print(f"  [TAKE {tk}/{n_takes}] {key}: dur={dur:.2f}s F0={f0m:.1f}Hz std={f0s:.1f}Hz cent={cent:.0f}Hz score={sc_v:.2f} ({time.time()-ts:.1f}s)", flush=True)
            if sc_v > best_sc:
                best_sc, best_p, best_st = sc_v, p_raw, (f0m, f0s, cent, dyn)
        print(f"  -> PICKED {best_p.name} (F0={best_st[0]:.1f}Hz, std={best_st[1]:.1f}Hz)", flush=True)
        chosen.append((key, text, best_p))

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
        "engine": f"{engine_label} | cfg=0.55-0.58 exag=0.75-0.80 | 106 BPM warm groove",
        "ref_audio": str(ref_path),
        "scenes": {},
    }
    t_cur = 0.0
    lead_in, pad_tail = 0.14, 0.28
    for key, text, raw_wav in chosen:
        norm_wav = OUT_DIR / f"{args.out_prefix}_{key}_norm.wav"
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error", "-i", str(raw_wav),
            "-af", vocal_af, "-ac", "1", "-ar", str(SR), str(norm_wav),
        ], check=True)
        vd = base.dur_of(norm_wav)
        f0m, f0s, cent, dyn, _ = v2.voice_stats(norm_wav)
        sd = round(lead_in + vd + (2.0 if key == "as_s5" else pad_tail), 3)
        scene_wavs.append((key, norm_wav, lead_in, vd, sd))
        timings["scenes"][key] = {"start": round(t_cur, 3), "voice_dur": round(vd, 3), "dur": sd, "text": text}
        print(f"  [MASTERED] {key}: dur={vd:.2f}s | F0={f0m:.1f}Hz std={f0s:.1f}Hz cent={cent:.0f}Hz dyn={dyn:.3f}", flush=True)
        t_cur += sd

    timings["total_dur"] = round(t_cur, 3)
    build_warm_groove_mix(scene_wavs, timings, out_prefix=args.out_prefix, sr=SR)
    print(f"\nDONE APEXSHADE AUDIO: total={timings['total_dur']:.2f}s | elapsed={time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
