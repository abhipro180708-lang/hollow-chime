#!/usr/bin/env python3
"""Clone Abhi's real voice locally via Chatterbox Multilingual V3 (MIT, CPU)
and build a 132 BPM synced audio mix for ApexVein v5 Shorts.

Reuses the user's clean reference clip:
  shorts/apexvein/abhi_ref.wav

Outputs (kept separate from edge-tts v5 files):
  shorts/apexvein/abhi_v5_s1..s5.wav
  shorts/apexvein/v5_abhi_voice.wav
  shorts/apexvein/v5_abhi_sfx.wav
  shorts/apexvein/v5_abhi_mixed.wav
  shorts/apexvein/v5_abhi_timings.json
"""
import argparse
import json
import math
import subprocess
import time
import wave
from pathlib import Path

import numpy as np

WORK = Path("/home/antigravity/hollow-chime/shorts/apexvein")
DEFAULT_REF = WORK / "abhi_ref.wav"

# Devanagari + natural Hinglish phonetic spellings for crisp Indian accent in language_id="hi"
DEFAULT_LINES = [
    ("v5_s1", "भाई, एक डायमंड तोड़ो, और पूरी वेन एक सेकंड में गायब!"),
    ("v5_s2", "एपेक्सवेन के साथ शिफ्ट दबाओ। लैग फ्री रिपल वेव, सीधा इन्वेंटरी ऑटो पिकअप, और राइजिंग चाइम साउंड!"),
    ("v5_s3", "एक एक्स हिट से पूरा पेड़ क्लियर, और सैपलिंग भी ऑटो रिप्लांट!"),
    ("v5_s4", "स्मार्ट ड्यूरेबिलिटी गार्ड! दो ड्यूरेबिलिटी बचते ही स्टॉप, टूल कभी टूटेगा नहीं!"),
    ("v5_s5", "एपेक्सवेन। फैब्रिक एक पॉइंट इक्कीस पॉइंट आठ से छब्बीस पॉइंट चार पॉइंट एक। अभी कर्सफोर्ज से डाउनलोड करो!"),
]


def dur_of(path):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(r.stdout.strip())


def build_sfx_and_mix(scene_wavs, timings, out_prefix="v5_abhi", sr=44100):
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
    beat = 60.0 / 132.0
    for b in range(int(total / beat) + 1):
        i0 = int(b * beat * sr)
        if i0 >= len(sfx):
            break
        n_k = min(int(0.18 * sr), len(sfx) - i0)
        kt = np.arange(n_k, dtype=np.float32) / sr
        f_env = 125.0 * np.exp(-kt * 26.0) + 42.0
        kick = np.sin(2.0 * math.pi * np.cumsum(f_env) / sr) * np.exp(-kt * 16.0) * (0.28 if b % 2 == 0 else 0.16)
        sfx[i0:i0 + n_k] += kick
        ih = int((b * beat + beat * 0.5) * sr)
        if ih < len(sfx):
            nh = min(int(0.045 * sr), len(sfx) - ih)
            ht = np.arange(nh, dtype=np.float32) / sr
            rng = np.random.default_rng(b + 999)
            sfx[ih:ih + nh] += rng.standard_normal(nh).astype(np.float32) * np.exp(-ht * 85.0) * 0.045

    def add_drop(t_sec, amp=0.40, dur=0.55):
        i0 = int(t_sec * sr)
        n = min(int(dur * sr), len(sfx) - i0)
        if i0 < 0 or n <= 0:
            return
        dt = np.arange(n, dtype=np.float32) / sr
        freq = 160.0 * np.exp(-dt * 5.2) + 34.0
        sfx[i0:i0 + n] += np.sin(2.0 * math.pi * np.cumsum(freq) / sr) * np.exp(-dt * 4.5) * amp

    def add_chime(t_sec, freq, amp=0.22, dur=0.38):
        i0 = int(t_sec * sr)
        n = min(int(dur * sr), len(sfx) - i0)
        if i0 < 0 or n <= 0:
            return
        dt = np.arange(n, dtype=np.float32) / sr
        sig = np.sin(2 * math.pi * freq * dt) + 0.4 * np.sin(2 * math.pi * freq * 2.01 * dt) + 0.18 * np.sin(2 * math.pi * freq * 3.0 * dt)
        sfx[i0:i0 + n] += sig * np.exp(-dt * 9.5) * amp

    sc = timings["scenes"]
    s1, s2, s3, s4, s5 = (sc[k]["start"] for k in ("v5_s1", "v5_s2", "v5_s3", "v5_s4", "v5_s5"))
    add_drop(0.02, 0.36, 0.50)
    add_chime(s1 + 1.0, 880, 0.10, 0.35)

    s2_hit = s2 + 0.48
    add_drop(s2_hit, 0.46, 0.60)
    dia_times = []
    scale = [523.25, 587.33, 659.25, 783.99, 880.00, 1046.50, 1174.66, 1318.51]
    step_d = min(0.18, max(0.11, (sc["v5_s2"]["dur"] - 1.2) / 16.0))
    for i in range(16):
        dt_i = round(s2_hit + i * step_d, 3)
        dia_times.append(dt_i)
        add_chime(dt_i, scale[i % len(scale)] * (1.0 if i < 8 else 1.5), 0.18 + 0.004 * i, 0.30)
    timings["dia_times"] = dia_times
    timings["s2_hit"] = round(s2_hit, 3)

    s3_hit = s3 + 0.42
    sapling_t = round(s3 + min(sc["v5_s3"]["dur"] * 0.56, 2.55), 3)
    add_drop(s3_hit, 0.32, 0.40)
    tree_times = []
    n_logs = 20
    step_t = max(0.06, (sapling_t - s3_hit - 0.12) / n_logs)
    for i in range(n_logs):
        tt = round(s3_hit + i * step_t, 3)
        tree_times.append(tt)
        i0 = int(tt * sr)
        n = min(int(0.07 * sr), len(sfx) - i0)
        if n > 0:
            dt = np.arange(n, dtype=np.float32) / sr
            sfx[i0:i0 + n] += np.sin(2 * math.pi * (190 - 95 * dt / 0.07) * dt) * np.exp(-dt * 42) * 0.18
    add_chime(sapling_t, 783.99, 0.20, 0.55)
    add_chime(sapling_t + 0.09, 1046.5, 0.22, 0.65)
    add_chime(sapling_t + 0.18, 1318.5, 0.24, 0.75)
    timings["tree_times"] = tree_times
    timings["s3_hit"] = round(s3_hit, 3)
    timings["sapling_t"] = sapling_t

    guard_t = round(s4 + sc["v5_s4"]["dur"] * 0.42, 3)
    add_drop(s4, 0.28, 0.38)
    add_chime(s4 + 0.35, 440, 0.14, 0.25)
    add_chime(guard_t, 659.25, 0.24, 0.45)
    add_chime(guard_t + 0.07, 987.77, 0.26, 0.60)
    add_drop(guard_t, 0.34, 0.40)
    timings["guard_t"] = guard_t

    add_drop(s5, 0.42, 0.65)
    for off, fr, dur in ((0.05, 523.25, 0.75), (0.14, 659.25, 0.75), (0.23, 783.99, 0.85), (0.32, 1046.5, 0.95)):
        add_chime(s5 + off, fr, 0.17, dur)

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

    write_wav(WORK / f"{out_prefix}_voice.wav", voice)
    write_wav(WORK / f"{out_prefix}_sfx.wav", sfx)
    write_wav(WORK / f"{out_prefix}_mixed.wav", mixed)
    (WORK / f"{out_prefix}_timings.json").write_text(json.dumps(timings, indent=2, ensure_ascii=False))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref", type=Path, default=DEFAULT_REF)
    ap.add_argument("--out-prefix", default="v5_abhi")
    ap.add_argument("--speed", type=float, default=1.18, help="Slight Shorts pacing speedup via ffmpeg atempo")
    ap.add_argument("--cfg-weight", type=float, default=0.55)
    ap.add_argument("--exaggeration", type=float, default=0.55)
    ap.add_argument("--t3-model", default="v3", choices=("v2", "v3"))
    ap.add_argument("--reuse-raw", action="store_true")
    args = ap.parse_args()

    import inspect
    import torch
    import torchaudio as ta
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS

    torch.set_num_threads(4)
    t0 = time.time()
    fp_sig = inspect.signature(ChatterboxMultilingualTTS.from_pretrained)
    if "t3_model" in fp_sig.parameters:
        print(f"Loading Chatterbox Multilingual ({args.t3_model}) on CPU...")
        model = ChatterboxMultilingualTTS.from_pretrained(device="cpu", t3_model=args.t3_model)
        used_ver = args.t3_model
    else:
        print("Loading Chatterbox Multilingual (v2/0.1.7 PyPI) on CPU...")
        model = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
        used_ver = "v2-0.1.7"
    print(f"Model loaded in {time.time() - t0:.1f}s (sr={model.sr}). Cloning Abhi voice...")

    raw_paths = []
    for key, text in DEFAULT_LINES:
        out_raw = WORK / f"{args.out_prefix}_{key}_raw.wav"
        if args.reuse_raw and out_raw.exists() and out_raw.stat().st_size > 8000:
            print(f"  [REUSE] {out_raw.name}")
        else:
            ts = time.time()
            wav = model.generate(
                text,
                language_id="hi",
                audio_prompt_path=str(args.ref),
                exaggeration=args.exaggeration,
                cfg_weight=args.cfg_weight,
                temperature=0.75,
                repetition_penalty=2.0,
            )
            ta.save(str(out_raw), wav.cpu(), model.sr)
            print(f"  [CLONED] {key}: {dur_of(out_raw):.2f}s in {time.time() - ts:.1f}s", flush=True)
        raw_paths.append((key, text, out_raw))

    SR = 44100
    scene_wavs = []
    timings = {
        "engine": f"Chatterbox Multilingual {used_ver} (MIT, local CPU clone of Abhi ref, {args.speed:.2f}x)",
        "ref_audio": str(args.ref),
        "scenes": {},
    }
    t_cur = 0.0
    lead_in = 0.08
    pad_tail = 0.16
    for key, text, raw_wav in raw_paths:
        norm_wav = WORK / f"{args.out_prefix}_{key}_norm.wav"
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error", "-i", str(raw_wav),
            "-af", f"silenceremove=start_periods=1:start_silence=0.05:start_threshold=-40dB,"
                   f"areverse,silenceremove=start_periods=1:start_silence=0.05:start_threshold=-40dB,areverse,"
                   f"atempo={args.speed:.2f},highpass=f=75,aresample={SR},loudnorm=I=-15:TP=-1.5:LRA=9",
            "-ac", "1", "-ar", str(SR), str(norm_wav),
        ], check=True)
        vd = dur_of(norm_wav)
        sd = round(lead_in + vd + (0.65 if key == "v5_s5" else pad_tail), 3)
        scene_wavs.append((key, norm_wav, lead_in, vd, sd))
        timings["scenes"][key] = {"start": round(t_cur, 3), "voice_dur": round(vd, 3), "dur": sd, "text": text}
        t_cur += sd

    timings["total_dur"] = round(t_cur, 3)
    build_sfx_and_mix(scene_wavs, timings, out_prefix=args.out_prefix, sr=SR)

    print(f"\nDONE CLONED AUDIO: total={timings['total_dur']:.2f}s | elapsed={time.time() - t0:.1f}s")
    for k, v in timings["scenes"].items():
        print(f"  {k}: start={v['start']:.2f}s dur={v['dur']:.2f}s (voice={v['voice_dur']:.2f}s)")


if __name__ == "__main__":
    main()
