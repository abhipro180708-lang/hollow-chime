#!/usr/bin/env python3
"""Clone Abhi's voice with MAXIMUM natural human acting & expression for Doomsday Menu Short.

Key audio upgrades over previous versions (for ultra-real human feel):
  - Pure native pacing (NO rushed atempo — speed=1.01x!)
  - Lower cfg_weight (0.27-0.32) for relaxed human cadence & breath flow
  - Higher per-scene exaggeration (0.82-0.96) + temperature (0.84-0.88)
  - ZERO metallic aecho — pure studio close-mic warm EQ + soft broadcast comp
  - Short punchy lines (dramatically lower EOS hallucination rate)
  - Moody 96 BPM dark cinematic sub-bass + emerald ambient drone + trailer braam drops
  - 100% copyright-safe script (NO Marvel/Avengers/Doctor Doom/MCU references)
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

OUT_DIR = Path("/home/antigravity/hollow-chime/shorts/doomsday")
OUT_DIR.mkdir(parents=True, exist_ok=True)
DEFAULT_REF = Path("/home/antigravity/hollow-chime/shorts/apexvein/abhi_ref_expr.wav")

# Short expressive 1-breath phrases (zero copyright mentions!)
# (key, text, exaggeration, cfg_weight, temperature)
DM_LINES = [
    ("dm_s1", "वही पुराना बोरिंग माइनक्राफ्ट होम स्क्रीन देख कर थक गए?", 0.92, 0.28, 0.86),
    ("dm_s2", "लो... अब देखो! डूम्सडे मेन्यू! पूरा लुक ही बदल गया!", 0.96, 0.27, 0.88),
    ("dm_s3", "डार्क एमरल्ड वाइब, कस्टम एम्बिएंट साउंड, और एक क्लिक में थीम ऑन ऑफ!", 0.86, 0.30, 0.84),
    ("dm_s4", "जावा फैब्रिक हो या बेडरॉक... दोनों के लिए अवेलेबल है!", 0.88, 0.29, 0.85),
    ("dm_s5", "अभी कर्सफोर्ज से डाउनलोड करो!", 0.90, 0.30, 0.84),
]


def build_cinematic_mix(scene_wavs, timings, out_prefix="dm_abhi", sr=44100):
    total = timings["total_dur"]
    voice = np.zeros(int(math.ceil(total * sr)) + sr, dtype=np.float32)
    for key, wav, li, vd, sd in scene_wavs:
        with wave.open(str(wav), "rb") as w:
            raw = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        st = int((timings["scenes"][key]["start"] + li) * sr)
        end = min(len(voice), st + len(raw))
        voice[st:end] += raw[:end - st]
    voice = voice[:int(total * sr)]

    t_arr = np.arange(len(voice), dtype=np.float32) / sr
    sfx = np.zeros(len(voice), dtype=np.float32)

    # 1. Brooding dark emerald cinematic pad (D1 + A1 + F2 minor drone, slow breathing LFO)
    lfo = 0.72 + 0.28 * np.sin(2.0 * math.pi * 0.14 * t_arr)
    drone = (
        0.10 * np.sin(2.0 * math.pi * 36.71 * t_arr)
        + 0.08 * np.sin(2.0 * math.pi * 55.00 * t_arr)
        + 0.045 * np.sin(2.0 * math.pi * 73.42 * t_arr + 0.4 * np.sin(2.0 * math.pi * 0.25 * t_arr))
        + 0.03 * np.sin(2.0 * math.pi * 87.31 * t_arr)
    ) * lfo
    sfx += drone.astype(np.float32)

    # 2. Slow moody 96 BPM heartbeat thump
    beat = 60.0 / 96.0
    for b in range(int(total / beat) + 1):
        i0 = int(b * beat * sr)
        if i0 >= len(sfx):
            break
        n_k = min(int(0.28 * sr), len(sfx) - i0)
        kt = np.arange(n_k, dtype=np.float32) / sr
        f_env = 88.0 * np.exp(-kt * 16.0) + 36.0
        amp = 0.24 if b % 2 == 0 else 0.10
        sfx[i0:i0 + n_k] += np.sin(2.0 * math.pi * np.cumsum(f_env) / sr) * np.exp(-kt * 9.5) * amp

    # Helper: epic trailer BRAAM hit
    def add_braam(t_sec, freq=55.0, amp=0.38, dur=1.4):
        i0 = int(t_sec * sr)
        n = min(int(dur * sr), len(sfx) - i0)
        if i0 < 0 or n <= 0:
            return
        dt = np.arange(n, dtype=np.float32) / sr
        sig = (
            np.sin(2 * math.pi * freq * dt)
            + 0.6 * np.sin(2 * math.pi * freq * 1.005 * dt)
            + 0.35 * np.sin(2 * math.pi * freq * 2.0 * dt)
            + 0.18 * np.sin(2 * math.pi * freq * 3.0 * dt)
        )
        sig = np.tanh(sig * 1.6)
        env = np.minimum(1.0, dt / 0.04) * np.exp(-dt * 2.1)
        sfx[i0:i0 + n] += sig * env * amp

    # Helper: subtle emerald shimmer riser
    def add_riser(t_end, amp=0.22, dur=1.0):
        i0 = int((t_end - dur) * sr)
        n = min(int(dur * sr), len(sfx) - max(0, i0))
        if i0 < 0:
            n = min(int(t_end * sr), len(sfx))
            i0 = 0
        if n <= 0:
            return
        dt = np.arange(n, dtype=np.float32) / sr
        u = dt / max(0.01, dt[-1])
        freq = 120.0 + 920.0 * (u ** 2.2)
        ph = 2.0 * math.pi * np.cumsum(freq) / sr
        sfx[i0:i0 + n] += np.sin(ph) * (u ** 2.0) * amp

    # Helper: glassy emerald chime
    def add_chime(t_sec, freq=587.33, amp=0.14, dur=0.75):
        i0 = int(t_sec * sr)
        n = min(int(dur * sr), len(sfx) - i0)
        if i0 < 0 or n <= 0:
            return
        dt = np.arange(n, dtype=np.float32) / sr
        sig = np.sin(2 * math.pi * freq * dt) + 0.35 * np.sin(2 * math.pi * freq * 2.01 * dt)
        sfx[i0:i0 + n] += sig * np.exp(-dt * 5.2) * amp

    sc = timings["scenes"]
    s1, s2, s3, s4, s5 = (sc[k]["start"] for k in ("dm_s1", "dm_s2", "dm_s3", "dm_s4", "dm_s5"))
    wipe_t = round(s2 + 0.32, 3)
    timings["wipe_t"] = wipe_t

    add_chime(s1 + 0.15, 293.66, 0.10, 0.9)
    add_riser(wipe_t, 0.24, 1.1)
    add_braam(wipe_t, 55.0, 0.42, 1.6)
    add_chime(wipe_t + 0.06, 587.33, 0.18, 0.9)
    add_chime(wipe_t + 0.14, 880.0, 0.16, 1.0)

    add_chime(s3 + 0.2, 440.0, 0.14, 0.8)
    add_chime(s3 + 1.8, 523.25, 0.13, 0.8)

    add_braam(s4, 49.0, 0.30, 1.1)
    add_chime(s4 + 0.12, 659.25, 0.15, 0.8)

    add_riser(s5, 0.20, 0.85)
    add_braam(s5, 55.0, 0.40, 1.8)
    for off, fr in ((0.06, 440.0), (0.16, 523.25), (0.26, 659.25), (0.36, 880.0)):
        add_chime(s5 + off, fr, 0.14, 1.2)

    # Gentle sidechain ducking under voice so Abhi's natural expressions shine cleanly!
    env = np.convolve(np.abs(voice), np.ones(int(0.08 * sr)) / int(0.08 * sr), mode="same")
    duck = 1.0 - 0.62 * np.clip(env * 5.2, 0.0, 1.0)
    mixed = voice * 0.98 + sfx * 0.54 * duck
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
    ap.add_argument("--ref", type=Path, default=DEFAULT_REF)
    ap.add_argument("--out-prefix", default="dm_abhi")
    ap.add_argument("--speed", type=float, default=1.02, help="Near-native pacing for max real human warmth")
    args = ap.parse_args()

    import torch
    import torchaudio as ta

    torch.set_num_threads(4)
    t0 = time.time()
    model, engine_label = expr.load_hindi_v3_model("cpu")
    print(f"Loaded {engine_label} in {time.time() - t0:.1f}s. Cloning ULTRA-EXPRESSIVE Doomsday Abhi voice...", flush=True)

    raw_paths = []
    for key, text, exag, cfg, temp in DM_LINES:
        out_raw = OUT_DIR / f"{args.out_prefix}_{key}_raw.wav"
        ts = time.time()
        wav = model.generate(
            text,
            language_id="hi",
            audio_prompt_path=str(args.ref),
            exaggeration=exag,
            cfg_weight=cfg,
            temperature=temp,
            repetition_penalty=2.0,
        )
        ta.save(str(out_raw), wav.cpu(), model.sr)
        print(f"  [CLONED] {key} (exag={exag}, cfg={cfg}, temp={temp}): {base.dur_of(out_raw):.2f}s in {time.time() - ts:.1f}s", flush=True)
        raw_paths.append((key, text, out_raw))

    # Clean close-mic studio chain — NO metallic aecho! Warm chest, crisp air, natural dynamics!
    SR = 44100
    vocal_af = (
        f"silenceremove=start_periods=1:start_silence=0.06:start_threshold=-42dB,"
        f"areverse,silenceremove=start_periods=1:start_silence=0.06:start_threshold=-42dB,areverse,"
        f"atempo={args.speed:.2f},"
        f"highpass=f=75,"
        f"equalizer=f=175:t=q:w=1.1:g=2.8,"
        f"equalizer=f=340:t=q:w=1.5:g=-2.0,"
        f"equalizer=f=3200:t=q:w=1.3:g=2.4,"
        f"highshelf=f=8500:g=1.8,"
        f"acompressor=threshold=-22dB:ratio=2.4:attack=15:release=160:makeup=2.2,"
        f"aresample={SR},"
        f"loudnorm=I=-14:TP=-1.2:LRA=11"
    )

    scene_wavs = []
    timings = {
        "engine": f"{engine_label} | ref=19.5-36.5s | {args.speed:.2f}x close-mic warm (no echo)",
        "ref_audio": str(args.ref),
        "scenes": {},
    }
    t_cur = 0.0
    lead_in, pad_tail = 0.14, 0.24
    for key, text, raw_wav in raw_paths:
        norm_wav = OUT_DIR / f"{args.out_prefix}_{key}_norm.wav"
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error", "-i", str(raw_wav),
            "-af", vocal_af,
            "-ac", "1", "-ar", str(SR), str(norm_wav),
        ], check=True)
        vd = base.dur_of(norm_wav)
        sd = round(lead_in + vd + (1.70 if key == "dm_s5" else pad_tail), 3)
        scene_wavs.append((key, norm_wav, lead_in, vd, sd))
        timings["scenes"][key] = {"start": round(t_cur, 3), "voice_dur": round(vd, 3), "dur": sd, "text": text}
        t_cur += sd

    timings["total_dur"] = round(t_cur, 3)
    build_cinematic_mix(scene_wavs, timings, out_prefix=args.out_prefix, sr=SR)
    print(f"\nDONE DOOMSDAY ABHI AUDIO: total={timings['total_dur']:.2f}s | elapsed={time.time() - t0:.1f}s")
    for k, v in timings["scenes"].items():
        print(f"  {k}: start={v['start']:.2f}s dur={v['dur']:.2f}s (voice={v['voice_dur']:.2f}s)")


if __name__ == "__main__":
    main()
