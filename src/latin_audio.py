"""MIT-licensed procedural Mild Miami Latin / Bossa Nylon-Guitar audio generator.

Synthesizes a warm, gentle, 100% royalty-free stereo WAV soundtrack (zero Content ID risk)
using Karplus-Strong plucked nylon string modeling, warm Rhodes harmonic pads,
and a whisper-soft bossa pulse mixed at background reading volume (~-21 dBFS RMS).
"""

from __future__ import annotations

from pathlib import Path
import wave
import numpy as np

SAMPLE_RATE = 44_100
DEFAULT_BPM = 84.0
TARGET_RMS = 0.082  # ~ -21.7 dBFS RMS: very mild background level


def _plucked_nylon_note(freq_hz: float, duration_s: float, rng: np.random.Generator) -> np.ndarray:
    """Synthesize one warm finger-plucked nylon guitar note via period-vectorized Karplus-Strong."""
    n_samples = int(SAMPLE_RATE * duration_s)
    period = max(16, int(round(SAMPLE_RATE / freq_hz)))

    # Warm finger-pluck excitation: smooth noise burst twice so harsh metallic highs are absent
    init = rng.uniform(-1.0, 1.0, size=period).astype(np.float64)
    for _ in range(4):
        init = 0.55 * init + 0.45 * np.roll(init, 1)
    init -= np.mean(init)

    n_periods = (n_samples // period) + 2
    chunks = []
    buf = init.copy()
    # Lower bass strings ring slightly longer; upper strings damp gently like real nylon
    decay = 0.9945 if freq_hz < 180.0 else 0.9915
    damping = 0.42 if freq_hz < 180.0 else 0.48

    for _ in range(n_periods):
        chunks.append(buf.copy())
        buf = decay * ((1.0 - damping) * buf + damping * np.roll(buf, 1))

    wave_out = np.concatenate(chunks)[:n_samples]
    # Soft 6 ms finger-flesh attack ramp to prevent clicks
    attack_len = min(int(0.006 * SAMPLE_RATE), n_samples)
    if attack_len > 0:
        wave_out[:attack_len] *= np.linspace(0.0, 1.0, attack_len)
    return wave_out


def _warm_pad_chord(freqs: list[float], duration_s: float) -> np.ndarray:
    """Soft electric-piano / warm sine pad underneath the nylon guitar."""
    n_samples = int(SAMPLE_RATE * duration_s)
    t = np.arange(n_samples, dtype=np.float64) / SAMPLE_RATE
    sig = np.zeros(n_samples, dtype=np.float64)
    for f in freqs:
        sig += np.sin(2.0 * np.pi * f * t) + 0.18 * np.sin(2.0 * np.pi * (2.0 * f) * t)
    sig /= max(1, len(freqs))
    env = np.ones(n_samples, dtype=np.float64)
    fade = min(int(0.18 * SAMPLE_RATE), n_samples // 3)
    if fade > 0:
        env[:fade] = np.linspace(0.0, 1.0, fade)
        env[-fade:] = np.linspace(1.0, 0.0, fade)
    return sig * env


def _add_clip(mix: np.ndarray, clip: np.ndarray, start_idx: int, gain_l: float, gain_r: float) -> None:
    """Mix a mono clip into a stereo buffer without out-of-bounds mutation."""
    if start_idx >= mix.shape[0] or start_idx < 0:
        return
    end_idx = min(mix.shape[0], start_idx + clip.shape[0])
    seg = clip[: end_idx - start_idx]
    mix[start_idx:end_idx, 0] += seg * gain_l
    mix[start_idx:end_idx, 1] += seg * gain_r


def generate_mild_latin_bossa_wav(
    output_path: Path,
    duration_s: float = 24.0,
    bpm: float = DEFAULT_BPM,
    seed: int = 305,
) -> Path:
    """Render a gentle Miami Latin / Bossa Nova background WAV file."""
    rng = np.random.default_rng(seed)
    total_samples = int(SAMPLE_RATE * duration_s)
    mix = np.zeros((total_samples, 2), dtype=np.float64)

    beat_s = 60.0 / bpm
    bar_s = 4.0 * beat_s

    # Classic warm Miami sunset bossa progression: Dm9 -> G13 -> Cmaj9 -> A7(b13)
    progression = [
        {"bass": [146.83, 110.00], "chord": [174.61, 220.00, 261.63, 329.63]},  # Dm9
        {"bass": [98.00, 146.83], "chord": [174.61, 246.94, 329.63, 392.00]},   # G13
        {"bass": [130.81, 98.00], "chord": [164.81, 246.94, 293.66, 392.00]},   # Cmaj9
        {"bass": [110.00, 164.81], "chord": [196.00, 277.18, 349.23, 329.63]},  # A7(b13)
    ]

    # Bossa syncopated chord pluck offsets in beats within a 4-beat bar: 1, 2, 2.5, 3.5
    chord_beats = [(0.0, 0.75), (1.0, 0.58), (2.5, 0.68), (3.5, 0.52)]

    n_bars = int(np.ceil(duration_s / bar_s)) + 1
    for bar_idx in range(n_bars):
        bar_start_s = bar_idx * bar_s
        if bar_start_s >= duration_s:
            break
        harmony = progression[bar_idx % len(progression)]

        # 1. Warm Rhodes pad bed (very subtle)
        pad = _warm_pad_chord(harmony["chord"][:3], bar_s * 1.04)
        _add_clip(mix, pad, int(bar_start_s * SAMPLE_RATE), 0.11, 0.11)

        # 2. Thumb bass on beats 1 and 3 (bossa surdo/thumb pulse)
        for b_idx, beat_offset in enumerate((0.0, 2.0)):
            note_t = bar_start_s + beat_offset * beat_s
            bass_note = _plucked_nylon_note(harmony["bass"][b_idx % 2], beat_s * 2.2, rng)
            _add_clip(mix, bass_note, int(note_t * SAMPLE_RATE), 0.42, 0.40)

        # 3. Fingerpicked syncopated nylon chords (slight human arpeggio roll 14 ms per string)
        for beat_offset, vel in chord_beats:
            pluck_t = bar_start_s + beat_offset * beat_s
            for s_idx, freq in enumerate(harmony["chord"]):
                str_t = pluck_t + s_idx * 0.014
                note = _plucked_nylon_note(freq, beat_s * 1.85, rng)
                pan_l = vel * (0.34 - 0.03 * s_idx)
                pan_r = vel * (0.24 + 0.03 * s_idx)
                _add_clip(mix, note, int(str_t * SAMPLE_RATE), pan_l, pan_r)

        # 4. Whisper-soft brushed shaker on eighth notes
        for eighth in range(8):
            sh_t = bar_start_s + eighth * (beat_s * 0.5)
            sh_len = int(0.038 * SAMPLE_RATE)
            shaker = rng.normal(0.0, 1.0, size=sh_len)
            shaker = shaker - 0.82 * np.roll(shaker, 1)  # airy high brush
            shaker *= np.hanning(sh_len)
            accent = 0.022 if eighth in (2, 5, 6) else 0.012
            _add_clip(mix, shaker, int(sh_t * SAMPLE_RATE), accent * 0.9, accent * 1.1)

    # Gentle stereo room reflections (warm lounge ambience)
    wet = np.zeros_like(mix)
    for delay_ms, gain, swap in ((37, 0.24, True), (83, 0.16, False), (149, 0.09, True)):
        d_samp = int(SAMPLE_RATE * delay_ms / 1000.0)
        if d_samp < total_samples:
            src = mix[:-d_samp, ::-1] if swap else mix[:-d_samp]
            wet[d_samp:] += gain * src
    mix = 0.84 * mix + 0.28 * wet

    # Gentle warmth low-pass smoothing so highs never compete with reading comprehension
    kernel = np.array([0.12, 0.24, 0.28, 0.24, 0.12], dtype=np.float64)
    for ch in range(2):
        mix[:, ch] = np.convolve(mix[:, ch], kernel, mode="same")

    # Smooth fade-in (1.2s) and fade-out (1.8s)
    fade_in = min(int(1.2 * SAMPLE_RATE), total_samples // 4)
    fade_out = min(int(1.8 * SAMPLE_RATE), total_samples // 3)
    mix[:fade_in] *= np.linspace(0.0, 1.0, fade_in)[:, None]
    mix[-fade_out:] *= np.linspace(1.0, 0.0, fade_out)[:, None]

    # Normalize to very mild background RMS (-21.7 dBFS) with soft ceiling guard
    rms = float(np.sqrt(np.mean(mix**2)))
    if rms > 1e-8:
        mix *= TARGET_RMS / rms
    mix = np.tanh(mix * 1.35) / 1.35

    output_path.parent.mkdir(parents=True, exist_ok=True)
    pcm16 = np.clip(mix * 32767.0, -32767, 32767).astype(np.int16)
    with wave.open(str(output_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(pcm16.tobytes())
    return output_path


def generate_dramatic_latin_pulse_wav(
    output_path: Path,
    duration_s: float = 48.0,
    bpm: float = 96.0,
    seed: int = 305,
) -> Path:
    """Synthesize a low-volume, dramatic cinematic minor-key Latin pulse bed (100% original MIT audio).

    Combines a dark D-minor / Spanish Phrygian sub-bass heartbeat, tense plucked nylon
    arpeggios (Dm -> Bb -> Gm -> A7), and a low cinematic swell mixed gently at ~-24 dBFS RMS
    so a deep male voiceover cuts through effortlessly.
    """
    rng = np.random.default_rng(seed)
    total_samples = int(SAMPLE_RATE * duration_s)
    mix = np.zeros((total_samples, 2), dtype=np.float64)

    beat_s = 60.0 / bpm
    bar_s = 4.0 * beat_s

    # Dramatic Spanish/cinematic D-minor progression: Dm -> Bb -> Gm -> A7
    progression = [
        {"sub": 73.42, "arp": [146.83, 220.00, 261.63, 293.66], "pad": [146.83, 174.61, 220.00]},  # Dm
        {"sub": 58.27, "arp": [116.54, 174.61, 233.08, 293.66], "pad": [116.54, 146.83, 174.61]},  # Bb
        {"sub": 49.00, "arp": [196.00, 233.08, 293.66, 349.23], "pad": [98.00, 146.83, 196.00]},   # Gm
        {"sub": 55.00, "arp": [110.00, 164.81, 220.00, 277.18], "pad": [110.00, 138.59, 164.81]},  # A7
    ]

    n_bars = int(np.ceil(duration_s / bar_s)) + 1
    for bar_idx in range(n_bars):
        bar_start_s = bar_idx * bar_s
        if bar_start_s >= duration_s:
            break
        h = progression[bar_idx % len(progression)]

        # 1. Dark cinematic low pad swell
        pad = _warm_pad_chord(h["pad"], bar_s * 1.05)
        _add_clip(mix, pad, int(bar_start_s * SAMPLE_RATE), 0.16, 0.16)

        # 2. Heartbeat sub-bass pulse on beats 1, 2.5, 3 (cinematic tension)
        for b_off, vel in ((0.0, 0.45), (1.5, 0.24), (2.0, 0.36), (3.5, 0.22)):
            st = bar_start_s + b_off * beat_s
            n_len = int(beat_s * 0.9 * SAMPLE_RATE)
            t = np.arange(n_len, dtype=np.float64) / SAMPLE_RATE
            sub = np.sin(2.0 * np.pi * h["sub"] * t) * np.exp(-t * 4.5)
            sub += 0.35 * np.sin(2.0 * np.pi * (h["sub"] * 2.0) * t) * np.exp(-t * 7.0)
            _add_clip(mix, sub, int(st * SAMPLE_RATE), vel, vel)

        # 3. Tense 8th-note Spanish minor nylon guitar ostinato
        for eighth in range(8):
            nt = bar_start_s + eighth * (beat_s * 0.5)
            freq = h["arp"][eighth % len(h["arp"])]
            note = _plucked_nylon_note(freq, beat_s * 0.95, rng)
            vel = 0.26 if eighth % 2 == 0 else 0.16
            pan_l = vel * (0.85 if eighth % 2 == 0 else 0.65)
            pan_r = vel * (0.65 if eighth % 2 == 0 else 0.85)
            _add_clip(mix, note, int(nt * SAMPLE_RATE), pan_l, pan_r)

        # 4. Subtle dark percussion tick on beats 2 and 4
        for b_off in (1.0, 3.0):
            pt = bar_start_s + b_off * beat_s
            p_len = int(0.03 * SAMPLE_RATE)
            tick = rng.normal(0.0, 1.0, size=p_len) * np.exp(-np.linspace(0.0, 8.0, p_len))
            _add_clip(mix, tick, int(pt * SAMPLE_RATE), 0.035, 0.035)

    # Dark cinematic room ambience
    wet = np.zeros_like(mix)
    for delay_ms, gain, swap in ((45, 0.26, True), (97, 0.18, False), (173, 0.11, True)):
        d_samp = int(SAMPLE_RATE * delay_ms / 1000.0)
        if d_samp < total_samples:
            src = mix[:-d_samp, ::-1] if swap else mix[:-d_samp]
            wet[d_samp:] += gain * src
    mix = 0.82 * mix + 0.30 * wet

    # Warm low-pass so high frequencies never fight the voice
    kernel = np.array([0.14, 0.22, 0.28, 0.22, 0.14], dtype=np.float64)
    for ch in range(2):
        mix[:, ch] = np.convolve(mix[:, ch], kernel, mode="same")

    fade_in = min(int(0.8 * SAMPLE_RATE), total_samples // 5)
    fade_out = min(int(1.6 * SAMPLE_RATE), total_samples // 3)
    mix[:fade_in] *= np.linspace(0.0, 1.0, fade_in)[:, None]
    mix[-fade_out:] *= np.linspace(1.0, 0.0, fade_out)[:, None]

    # Normalize gently (~-24 dBFS RMS — clearly subordinate to deep voice)
    rms = float(np.sqrt(np.mean(mix**2)))
    if rms > 1e-8:
        mix *= 0.062 / rms
    mix = np.tanh(mix * 1.25) / 1.25

    output_path.parent.mkdir(parents=True, exist_ok=True)
    pcm16 = np.clip(mix * 32767.0, -32767, 32767).astype(np.int16)
    with wave.open(str(output_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(pcm16.tobytes())
    return output_path
