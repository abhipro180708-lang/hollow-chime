#!/usr/bin/env python3
"""
Procedural 100% original horror sound synthesizer for Hollow Chime.
Creates mono 16-bit 44.1kHz WAV files using pure Python stdlib math/wave,
then encodes them to Ogg Vorbis (.ogg) via oggenc.
Zero copyrighted samples — every waveform is synthesized from scratch!
"""
import math
import os
import random
import struct
import subprocess
import wave

OUT_DIR = "/home/antigravity/hollow-chime/src/main/resources/assets/hollowchime/sounds"
TMP_DIR = "/home/antigravity/hollow-chime/tools/tmp_wav"
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(TMP_DIR, exist_ok=True)

SR = 44100


def write_ogg(name, samples, quality="3"):
    # Normalize softly so nothing clips
    peak = max(abs(s) for s in samples) or 1.0
    scale = min(0.92 / peak, 1.2)
    wav_path = f"{TMP_DIR}/{name}.wav"
    ogg_path = f"{OUT_DIR}/{name}.ogg"
    with wave.open(wav_path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        frames = bytearray()
        for s in samples:
            val = max(-1.0, min(1.0, s * scale))
            frames.extend(struct.pack("<h", int(val * 32767)))
        wf.writeframes(bytes(frames))
    subprocess.run(
        ["oggenc", "-Q", "-q", quality, "-o", ogg_path, wav_path],
        check=True,
    )
    print(f"Synthesized {name}.ogg ({len(samples)/SR:.2f}s)")


def add_delay_reverb(samples, taps=((0.17, 0.35), (0.31, 0.25), (0.53, 0.18), (0.79, 0.12))):
    out = list(samples)
    for delay_s, gain in taps:
        d = int(delay_s * SR)
        for i in range(d, len(out)):
            out[i] += samples[i - d] * gain
    return out


def synth_hollow_toll():
    """Deep haunting bronze cathedral bell with detuned minor-second harmonics."""
    dur = 5.4
    n = int(SR * dur)
    rng = random.Random(1)
    # Inharmonic bell partials (hum, prime, tierce, quint, nominal, dissonant crack)
    partials = [
        (55.0, 0.90, 0.55),
        (58.2, 0.42, 0.65),   # eerie minor-second beating
        (110.0, 0.68, 0.85),
        (130.8, 0.52, 1.10),  # minor third
        (164.8, 0.36, 1.40),
        (220.5, 0.42, 1.85),
        (233.1, 0.28, 2.00),  # haunting dissonance
        (331.0, 0.18, 2.70),
        (468.0, 0.10, 3.80),
    ]
    samples = [0.0] * n
    for i in range(n):
        t = i / SR
        env_attack = 1.0 - math.exp(-t * 48.0)
        s = 0.0
        for freq, amp, decay in partials:
            # Slight downward pitch drift as bronze cools/warps
            f = freq * (1.0 - 0.008 * min(t / dur, 1.0))
            s += amp * math.exp(-t * decay) * math.sin(2.0 * math.pi * f * t)
        # Metallic strike transient
        if t < 0.18:
            s += (rng.random() * 2.0 - 1.0) * 0.35 * math.exp(-t * 32.0)
        # Soft low-frequency rumble tail
        s += 0.18 * math.exp(-t * 0.42) * math.sin(2.0 * math.pi * 41.2 * t)
        # Smooth fade out end
        fade = 1.0 if t < dur - 0.6 else max(0.0, (dur - t) / 0.6)
        samples[i] = s * env_attack * fade
    return add_delay_reverb(samples)


def synth_cracked_bell_ring():
    """Sharper, harsher split-bronze bell clang when player rings the cursed block."""
    dur = 3.8
    n = int(SR * dur)
    rng = random.Random(2)
    partials = [
        (98.0, 0.85, 0.9),
        (106.5, 0.72, 1.05),  # cracked rattle beating!
        (197.0, 0.50, 1.4),
        (246.0, 0.44, 1.9),
        (312.5, 0.38, 2.5),
        (431.0, 0.25, 3.2),
        (588.0, 0.16, 4.4),
    ]
    samples = [0.0] * n
    for i in range(n):
        t = i / SR
        attack = 1.0 - math.exp(-t * 90.0)
        s = 0.0
        for freq, amp, decay in partials:
            s += amp * math.exp(-t * decay) * math.sin(2.0 * math.pi * freq * t)
        # Brief cracked metallic buzz
        if t < 0.25:
            s += (rng.random() * 2.0 - 1.0) * 0.48 * math.exp(-t * 22.0)
        fade = 1.0 if t < dur - 0.4 else max(0.0, (dur - t) / 0.4)
        samples[i] = s * attack * fade
    return add_delay_reverb(samples, taps=((0.14, 0.32), (0.29, 0.22), (0.48, 0.14)))


def synth_echo_whisper():
    """Ghostly breathy harmonic sigh for Stage 1 & 2 acoustic mimicry."""
    dur = 3.0
    n = int(SR * dur)
    rng = random.Random(3)
    samples = [0.0] * n
    # Simple one-pole moving filter state for airy breathy wind
    lp1 = 0.0
    lp2 = 0.0
    for i in range(n):
        t = i / SR
        env = math.sin(math.pi * (t / dur)) ** 1.7
        noise = rng.random() * 2.0 - 1.0
        lp1 = lp1 * 0.88 + noise * 0.12
        lp2 = lp2 * 0.96 + lp1 * 0.04
        breath = (lp1 - lp2) * 2.2
        # Sweeping hollow vocal-like formant tones
        f1 = 220.0 - 38.0 * math.sin(math.pi * t / dur)
        f2 = 311.0 + 18.0 * math.cos(math.pi * t / dur)
        tone = 0.18 * math.sin(2.0 * math.pi * f1 * t) + 0.12 * math.sin(2.0 * math.pi * f2 * t)
        lfo = 0.65 + 0.35 * math.sin(2.0 * math.pi * 3.1 * t)
        samples[i] = (breath * 0.65 + tone) * env * lfo
    return add_delay_reverb(samples, taps=((0.22, 0.30), (0.46, 0.20)))


def synth_chime_pulse():
    """Crystalline copper-amethyst tuning chime used by the player to detect/banish Wraiths."""
    dur = 2.4
    n = int(SR * dur)
    partials = [
        (523.25, 0.65, 1.4),  # C5
        (783.99, 0.42, 1.8),  # G5
        (1048.5, 0.28, 2.2),  # slight shimmer beat
        (1318.5, 0.18, 2.9),  # E6
        (1570.0, 0.12, 3.6),
    ]
    samples = [0.0] * n
    for i in range(n):
        t = i / SR
        attack = 1.0 - math.exp(-t * 140.0)
        s = sum(amp * math.exp(-t * decay) * math.sin(2.0 * math.pi * freq * t)
                for freq, amp, decay in partials)
        # Subtle shimmering modulation
        s *= 0.90 + 0.10 * math.sin(2.0 * math.pi * 6.5 * t)
        fade = 1.0 if t < dur - 0.35 else max(0.0, (dur - t) / 0.35)
        samples[i] = s * attack * fade
    return add_delay_reverb(samples, taps=((0.16, 0.30), (0.34, 0.18), (0.52, 0.10)))


def synth_wraith_vanish():
    """Sharp eerie reversed metallic shimmer evaporating into ash wind."""
    dur = 1.6
    n = int(SR * dur)
    rng = random.Random(4)
    lp = 0.0
    samples = [0.0] * n
    for i in range(n):
        t = i / SR
        env = math.exp(-t * 2.4) * (1.0 - math.exp(-t * 36.0))
        noise = rng.random() * 2.0 - 1.0
        lp = lp * 0.78 + noise * 0.22
        sweep_f = 920.0 * math.exp(-t * 1.9) + 120.0
        shimmer = 0.45 * math.sin(2.0 * math.pi * sweep_f * t)
        crack = 0.22 * math.sin(2.0 * math.pi * (sweep_f * 1.41) * t)
        samples[i] = (lp * 0.8 + shimmer + crack) * env
    return samples


def synth_heartbeat_low():
    """Subtle muffled double-thump (lub-dub) for high Resonance tension."""
    dur = 1.25
    n = int(SR * dur)
    samples = [0.0] * n
    beats = [(0.08, 1.0, 56.0), (0.36, 0.68, 48.0)]
    for i in range(n):
        t = i / SR
        s = 0.0
        for start, amp, base_f in beats:
            dt = t - start
            if dt >= 0:
                env = math.exp(-dt * 14.0) * (1.0 - math.exp(-dt * 120.0))
                f = base_f * (1.0 + 0.55 * math.exp(-dt * 28.0))
                s += amp * env * math.sin(2.0 * math.pi * f * dt)
        samples[i] = s
    return samples


if __name__ == "__main__":
    write_ogg("hollow_toll", synth_hollow_toll(), quality="3")
    write_ogg("cracked_bell_ring", synth_cracked_bell_ring(), quality="3")
    write_ogg("echo_whisper", synth_echo_whisper(), quality="3")
    write_ogg("chime_pulse", synth_chime_pulse(), quality="3")
    write_ogg("wraith_vanish", synth_wraith_vanish(), quality="3")
    write_ogg("heartbeat_low", synth_heartbeat_low(), quality="3")
    print("All Hollow Chime audio assets synthesized successfully!")
