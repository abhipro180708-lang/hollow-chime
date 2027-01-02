#!/usr/bin/env python3
"""Clone Abhi's voice with MAXIMUM natural human expression & realism using:
  - ResembleAI/Chatterbox-Multilingual-hi (dedicated Hindi V3 finetune, MIT)
  - Best high-dynamic expressive Abhi reference window (abhi_ref_expr.wav, 19.5s-36.5s)
  - Per-scene emotion calibration (high exaggeration 0.78-0.92, natural low cfg_weight 0.33-0.38)
  - Expressive Hinglish punctuation rhythm
  - Automatic post-EOS silence-gap + hiss tail trimmer
  - Broadcast YouTube-creator warm vocal mastering chain (chest warmth, presence, air, gentle comp)
  - 132 BPM auto-ducked SFX mix -> v5_abhi_expr_mixed.wav + v5_abhi_expr_timings.json
"""
import argparse
import json
import math
import shutil
import subprocess
import sys
import time
import wave
from pathlib import Path

import numpy as np

sys.path.insert(0, "/home/antigravity/hollow-chime/tools")
import clone_abhi_voice_v5 as base

WORK = Path("/home/antigravity/hollow-chime/shorts/apexvein")
DEFAULT_REF = WORK / "abhi_ref_expr.wav"
HI_CACHE = Path.home() / ".cache" / "chatterbox_hi_v3"

# Per-scene (key, expressive_text, exaggeration, cfg_weight, temperature)
EXPR_LINES = [
    (
        "v5_s1",
        "अरे भाई... एक डायमंड तोड़ो! और पूरी वेन... एक सेकंड में गायब!",
        0.90, 0.34, 0.82,
    ),
    (
        "v5_s2",
        "एपेक्सवेन के साथ शिफ्ट दबाओ! एकदम लैग फ्री रिपल वेव, सीधा इन्वेंटरी में ऑटो पिकअप, और भाई... ये राइजिंग चाइम साउंड सुनो!",
        0.86, 0.35, 0.82,
    ),
    (
        "v5_s3",
        "बस एक एक्स हिट से पूरा पेड़ साफ! और सैपलिंग भी... अपने आप रिप्लांट!",
        0.92, 0.33, 0.83,
    ),
    (
        "v5_s4",
        "ऊपर से स्मार्ट ड्यूरेबिलिटी गार्ड! दो ड्यूरेबिलिटी बचते ही तुरंत स्टॉप... आपका नेदराइट टूल कभी टूटेगा नहीं!",
        0.84, 0.35, 0.80,
    ),
    (
        "v5_s5",
        "ये है एपेक्सवेन! फैब्रिक एक पॉइंट इक्कीस पॉइंट आठ से छब्बीस पॉइंट चार पॉइंट एक तक। जाओ, अभी कर्सफोर्ज से डाउनलोड करो!",
        0.80, 0.36, 0.80,
    ),
]


def trim_eos_hiss_tail(wav_path: Path, sr: int = 24000):
    """Detect & cleanly cut synthetic hiss/whoosh tail appearing after a real silence gap near clip end."""
    with wave.open(str(wav_path), "rb") as w:
        fsr = w.getframerate()
        raw = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    n = len(raw)
    dur = n / fsr
    if dur < 1.5:
        return
    # Scan backwards in 40ms frames starting from 62% of clip duration
    win = int(0.04 * fsr)
    rms_list = []
    for i in range(0, n - win, win):
        seg = raw[i:i + win]
        rms_list.append(float(np.sqrt(np.mean(seg * seg))))
    # Look for a quiet gap (>= 5 consecutive frames = 200ms with rms < 0.008) in the final 38%
    start_f = int(len(rms_list) * 0.62)
    run = 0
    cut_frame = None
    for idx in range(start_f, len(rms_list)):
        if rms_list[idx] < 0.009:
            run += 1
            if run >= 5:
                # Confirm something noisy actually restarts after this gap
                after = rms_list[idx + 1:]
                if any(v > 0.025 for v in after):
                    cut_frame = idx - 2
                    break
        else:
            run = 0
    if cut_frame is not None:
        cut_samp = min(n, max(int(1.2 * fsr), cut_frame * win))
        trimmed = raw[:cut_samp].copy()
        fade = min(len(trimmed), int(0.06 * fsr))
        trimmed[-fade:] *= np.linspace(1.0, 0.0, fade, dtype=np.float32)
        pcm = np.clip(trimmed * 32767.0, -32768, 32767).astype(np.int16)
        with wave.open(str(wav_path), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(fsr)
            w.writeframes(pcm.tobytes())
        print(f"    [TRIMMED EOS TAIL] {wav_path.name}: {dur:.2f}s -> {len(trimmed)/fsr:.2f}s")


def load_hindi_v3_model(device="cpu"):
    import torch
    from huggingface_hub import hf_hub_download
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS, REPO_ID

    HI_CACHE.mkdir(parents=True, exist_ok=True)
    print("Downloading/caching dedicated Hindi V3 weights (ResembleAI/Chatterbox-Multilingual-hi)...")
    t3_hi = hf_hub_download(repo_id="ResembleAI/Chatterbox-Multilingual-hi", filename="t3_hi.safetensors")
    tok_hi = hf_hub_download(repo_id="ResembleAI/Chatterbox-Multilingual-hi", filename="grapheme_mtl_merged_expanded_v1.json")
    ve_base = hf_hub_download(repo_id=REPO_ID, filename="ve.pt")
    s3_base = hf_hub_download(repo_id=REPO_ID, filename="s3gen.pt")
    conds_base = hf_hub_download(repo_id=REPO_ID, filename="conds.pt")

    # Stage into HI_CACHE with exact filenames ChatterboxMultilingualTTS.from_local expects
    mapping = {
        "t3_mtl23ls_v2.safetensors": t3_hi,
        "grapheme_mtl_merged_expanded_v1.json": tok_hi,
        "ve.pt": ve_base,
        "s3gen.pt": s3_base,
        "conds.pt": conds_base,
    }
    for dst_name, src in mapping.items():
        dst = HI_CACHE / dst_name
        if dst.exists() or dst.is_symlink():
            dst.unlink()
        dst.symlink_to(src)

    # Also test optional s3gen_v3.pt if present and compatible
    try:
        s3_v3 = hf_hub_download(repo_id="ResembleAI/Chatterbox-Multilingual-hi", filename="s3gen_v3.pt")
        s3_dst = HI_CACHE / "s3gen.pt"
        s3_dst.unlink()
        s3_dst.symlink_to(s3_v3)
        print("Trying s3gen_v3.pt decoder with dedicated Hindi V3 T3...")
        model = ChatterboxMultilingualTTS.from_local(HI_CACHE, device)
        return model, "Chatterbox-Multilingual-hi (V3 T3 + s3gen_v3, MIT)"
    except Exception as e:
        print(f"s3gen_v3 fallback to base s3gen.pt ({type(e).__name__}: {str(e)[:120]})")
        s3_dst = HI_CACHE / "s3gen.pt"
        if s3_dst.exists() or s3_dst.is_symlink():
            s3_dst.unlink()
        s3_dst.symlink_to(s3_base)
        model = ChatterboxMultilingualTTS.from_local(HI_CACHE, device)
        return model, "Chatterbox-Multilingual-hi (V3 T3 + s3gen_v2, MIT)"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref", type=Path, default=DEFAULT_REF)
    ap.add_argument("--out-prefix", default="v5_abhi_expr")
    ap.add_argument("--speed", type=float, default=1.06, help="Subtle pacing lift keeping warm human chest tone")
    ap.add_argument("--reuse-raw", action="store_true")
    args = ap.parse_args()

    import torch
    import torchaudio as ta

    torch.set_num_threads(4)
    t0 = time.time()
    model, engine_label = load_hindi_v3_model("cpu")
    print(f"Loaded {engine_label} in {time.time() - t0:.1f}s (sr={model.sr}). Cloning expressive Abhi voice...", flush=True)

    raw_paths = []
    for key, text, exag, cfg, temp in EXPR_LINES:
        out_raw = WORK / f"{args.out_prefix}_{key}_raw.wav"
        if args.reuse_raw and out_raw.exists() and out_raw.stat().st_size > 8000:
            print(f"  [REUSE] {out_raw.name}")
        else:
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

    # Creator warm vocal mastering chain (natural chest warmth + presence + gentle comp + subtle room warmth)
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
    lead_in = 0.08
    pad_tail = 0.16
    for key, text, raw_wav in raw_paths:
        # Step 1: convert raw -> clean 24k pcm16 temp for silence-gap hiss check
        tmp24 = WORK / f"{args.out_prefix}_{key}_24k.wav"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw_wav), "-ac", "1", "-ar", "24000", str(tmp24)], check=True)
        trim_eos_hiss_tail(tmp24)

        norm_wav = WORK / f"{args.out_prefix}_{key}_norm.wav"
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp24),
            "-af", vocal_af,
            "-ac", "1", "-ar", str(SR), str(norm_wav),
        ], check=True)
        tmp24.unlink(missing_ok=True)
        vd = base.dur_of(norm_wav)
        sd = round(lead_in + vd + (0.65 if key == "v5_s5" else pad_tail), 3)
        scene_wavs.append((key, norm_wav, lead_in, vd, sd))
        timings["scenes"][key] = {"start": round(t_cur, 3), "voice_dur": round(vd, 3), "dur": sd, "text": text}
        t_cur += sd

    timings["total_dur"] = round(t_cur, 3)
    base.build_sfx_and_mix(scene_wavs, timings, out_prefix=args.out_prefix, sr=SR)
    print(f"\nDONE EXPRESSIVE ABHI AUDIO: total={timings['total_dur']:.2f}s | elapsed={time.time() - t0:.1f}s")
    for k, v in timings["scenes"].items():
        print(f"  {k}: start={v['start']:.2f}s dur={v['dur']:.2f}s (voice={v['voice_dur']:.2f}s)")


if __name__ == "__main__":
    main()
