#!/usr/bin/env python3
"""Clone Abhi's expressive voice locally via dedicated Hindi V3 finetune
(ResembleAI/Chatterbox-Multilingual-hi, MIT) for ApexBoost ~25s YouTube Short.

Outputs (kept local/private, never push raw voice refs):
  shorts/apexboost/ab_abhi_mixed.wav
  shorts/apexboost/ab_abhi_timings.json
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

OUT_DIR = Path("/home/antigravity/hollow-chime/shorts/apexboost")
OUT_DIR.mkdir(parents=True, exist_ok=True)
DEFAULT_REF = Path("/home/antigravity/hollow-chime/shorts/apexvein/abhi_ref_expr.wav")

# Ultra-tight ~25s punchy Hinglish script (100% honest real ApexBoost features!)
AB_LINES = [
    ("ab_s1", "भाई... लैग से परेशान हो? लो पीसी पर गेम अटक रहा है?", 0.90, 0.35, 0.81),
    ("ab_s2", "एपेक्सबूस्ट लगाओ! दूर के मॉब्स, चेस्ट, और पार्टिकल्स स्मार्टली कल करता है!", 0.88, 0.35, 0.81),
    ("ab_s3", "एफ आठ से बैलेंस्ड, टर्बो, या पोटैटो! एक टैप में स्मूथ परफॉरमेंस!", 0.90, 0.34, 0.82),
    ("ab_s4", "एफ सात पर लाइव एफपीएस हड, और एफ नौ से तुरंत रैम ट्रिम!", 0.85, 0.36, 0.80),
    ("ab_s5", "एपेक्सबूस्ट फैब्रिक! अभी कर्सफोर्ज से डाउनलोड करो!", 0.82, 0.36, 0.80),
]


def build_apexboost_mix(scene_wavs, timings, out_prefix="ab_abhi", sr=44100):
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
    # Punchy 136 BPM futuristic tech-gaming pulse
    beat = 60.0 / 136.0
    for b in range(int(total / beat) + 1):
        i0 = int(b * beat * sr)
        if i0 >= len(sfx):
            break
        n_k = min(int(0.16 * sr), len(sfx) - i0)
        kt = np.arange(n_k, dtype=np.float32) / sr
        f_env = 135.0 * np.exp(-kt * 28.0) + 44.0
        sfx[i0:i0 + n_k] += np.sin(2.0 * math.pi * np.cumsum(f_env) / sr) * np.exp(-kt * 17.0) * (0.28 if b % 2 == 0 else 0.16)
        ih = int((b * beat + beat * 0.5) * sr)
        if ih < len(sfx):
            nh = min(int(0.04 * sr), len(sfx) - ih)
            ht = np.arange(nh, dtype=np.float32) / sr
            rng = np.random.default_rng(b + 555)
            sfx[ih:ih + nh] += rng.standard_normal(nh).astype(np.float32) * np.exp(-ht * 90.0) * 0.045

    def add_drop(t_sec, amp=0.42, dur=0.52):
        i0 = int(t_sec * sr)
        n = min(int(dur * sr), len(sfx) - i0)
        if i0 < 0 or n <= 0:
            return
        dt = np.arange(n, dtype=np.float32) / sr
        freq = 175.0 * np.exp(-dt * 5.8) + 34.0
        sfx[i0:i0 + n] += np.sin(2.0 * math.pi * np.cumsum(freq) / sr) * np.exp(-dt * 4.8) * amp

    def add_synth_blip(t_sec, freq, amp=0.18, dur=0.22):
        i0 = int(t_sec * sr)
        n = min(int(dur * sr), len(sfx) - i0)
        if i0 < 0 or n <= 0:
            return
        dt = np.arange(n, dtype=np.float32) / sr
        sig = np.sin(2 * math.pi * freq * dt) + 0.35 * np.sin(2 * math.pi * freq * 2.0 * dt)
        sfx[i0:i0 + n] += sig * np.exp(-dt * 11.0) * amp

    def add_whoosh(t_sec, amp=0.20, dur=0.28):
        i0 = int(t_sec * sr)
        n = min(int(dur * sr), len(sfx) - i0)
        if i0 < 0 or n <= 0:
            return
        dt = np.arange(n, dtype=np.float32) / sr
        rng = np.random.default_rng(int(t_sec * 100) + 17)
        noise = rng.standard_normal(n).astype(np.float32)
        env = np.sin(math.pi * dt / dur) ** 1.5
        # Simple low-to-high sweep modulation
        mod = np.sin(2 * math.pi * (240 + 1800 * (dt / dur)) * dt)
        sfx[i0:i0 + n] += (noise * 0.35 + mod * 0.65) * env * amp

    sc = timings["scenes"]
    s1, s2, s3, s4, s5 = (sc[k]["start"] for k in ("ab_s1", "ab_s2", "ab_s3", "ab_s4", "ab_s5"))
    add_drop(0.02, 0.38, 0.45)
    add_synth_blip(s1 + 0.9, 260, 0.14, 0.25)
    add_synth_blip(s1 + 1.25, 220, 0.14, 0.25)  # Subtle stutter cue

    # Scene 2 TURBO boost whoosh + rising power-up chord
    s2_boost = round(s2 + 0.38, 3)
    add_whoosh(s2_boost - 0.10, 0.24, 0.26)
    add_drop(s2_boost, 0.48, 0.58)
    for i, fr in enumerate((440, 554.37, 659.25, 880, 1108.73)):
        add_synth_blip(s2_boost + i * 0.09, fr, 0.16, 0.34)
    timings["s2_boost"] = s2_boost

    # Scene 3 F8 preset cycle clicks (BALANCED -> TURBO -> POTATO)
    p_times = []
    pd = sc["ab_s3"]["dur"]
    for i, fr in enumerate((587.33, 783.99, 1046.5)):
        pt = round(s3 + 0.55 + i * min(1.05, (pd - 1.3) / 3.0), 3)
        p_times.append(pt)
        add_synth_blip(pt, fr, 0.22, 0.26)
        add_drop(pt, 0.24, 0.24)
    timings["preset_times"] = p_times

    # Scene 4 F7 HUD ping + F9 RAM trim sweep
    hud_t = round(s4 + 0.45, 3)
    trim_t = round(s4 + sc["ab_s4"]["dur"] * 0.52, 3)
    add_synth_blip(hud_t, 740, 0.18, 0.22)
    add_whoosh(trim_t, 0.24, 0.28)
    add_synth_blip(trim_t + 0.06, 987.77, 0.22, 0.40)
    add_drop(trim_t, 0.32, 0.35)
    timings["hud_t"] = hud_t
    timings["trim_t"] = trim_t

    # Scene 5 hype drop + clean major chord
    add_drop(s5, 0.44, 0.62)
    for off, fr, dur in ((0.04, 523.25, 0.65), (0.12, 659.25, 0.65), (0.20, 783.99, 0.72), (0.28, 1046.5, 0.85)):
        add_synth_blip(s5 + off, fr, 0.17, dur)

    env = np.convolve(np.abs(voice), np.ones(int(0.06 * sr)) / int(0.06 * sr), mode="same")
    duck = 1.0 - 0.55 * np.clip(env * 5.0, 0.0, 1.0)
    mixed = voice * 0.96 + sfx * 0.60 * duck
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
    ap.add_argument("--out-prefix", default="ab_abhi")
    ap.add_argument("--speed", type=float, default=1.12)
    args = ap.parse_args()

    import torch
    import torchaudio as ta

    torch.set_num_threads(4)
    t0 = time.time()
    model, engine_label = expr.load_hindi_v3_model("cpu")
    print(f"Loaded {engine_label} in {time.time() - t0:.1f}s. Cloning snappy ApexBoost ~25s Abhi voice...", flush=True)

    raw_paths = []
    for key, text, exag, cfg, temp in AB_LINES:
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
        print(f"  [CLONED] {key} (exag={exag}, cfg={cfg}): {base.dur_of(out_raw):.2f}s in {time.time() - ts:.1f}s", flush=True)
        raw_paths.append((key, text, out_raw))

    SR = 44100
    vocal_af = (
        f"silenceremove=start_periods=1:start_silence=0.05:start_threshold=-40dB,"
        f"areverse,silenceremove=start_periods=1:start_silence=0.05:start_threshold=-40dB,areverse,"
        f"atempo={args.speed:.2f},"
        f"highpass=f=80,"
        f"equalizer=f=185:t=q:w=1.2:g=2.4,"
        f"equalizer=f=360:t=q:w=1.6:g=-1.8,"
        f"equalizer=f=3400:t=q:w=1.4:g=2.2,"
        f"highshelf=f=9000:g=2.0,"
        f"acompressor=threshold=-20dB:ratio=2.8:attack=12:release=140:makeup=2.4,"
        f"aecho=0.8:0.75:18:0.05,"
        f"aresample={SR},"
        f"loudnorm=I=-14:TP=-1.2:LRA=10"
    )

    scene_wavs = []
    timings = {
        "engine": f"{engine_label} | ref=19.5-36.5s | {args.speed:.2f}x + warm creator EQ",
        "ref_audio": str(args.ref),
        "scenes": {},
    }
    t_cur = 0.0
    lead_in, pad_tail = 0.07, 0.14
    for key, text, raw_wav in raw_paths:
        norm_wav = OUT_DIR / f"{args.out_prefix}_{key}_norm.wav"
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error", "-i", str(raw_wav),
            "-af", vocal_af,
            "-ac", "1", "-ar", str(SR), str(norm_wav),
        ], check=True)
        vd = base.dur_of(norm_wav)
        sd = round(lead_in + vd + (0.55 if key == "ab_s5" else pad_tail), 3)
        scene_wavs.append((key, norm_wav, lead_in, vd, sd))
        timings["scenes"][key] = {"start": round(t_cur, 3), "voice_dur": round(vd, 3), "dur": sd, "text": text}
        t_cur += sd

    timings["total_dur"] = round(t_cur, 3)
    build_apexboost_mix(scene_wavs, timings, out_prefix=args.out_prefix, sr=SR)
    print(f"\nDONE APEXBOOST ABHI AUDIO: total={timings['total_dur']:.2f}s | elapsed={time.time() - t0:.1f}s")
    for k, v in timings["scenes"].items():
        print(f"  {k}: start={v['start']:.2f}s dur={v['dur']:.2f}s (voice={v['voice_dur']:.2f}s)")


if __name__ == "__main__":
    main()
