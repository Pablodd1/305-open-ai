"""MIT-licensed humanized neural voiceover generator & studio ducking mixer.

Uses expressive Microsoft neural voices via edge-tts (zero API key required) to synthesize
warm, energetic, natural explainer narration synced stage-by-stage with our minimalist
diagrams, then sidechain-ducks the procedural Miami Latin bossa guitar bed underneath
the voice and normalizes loudness to social broadcast standard (-16 LUFS).
"""

from __future__ import annotations

import asyncio
from pathlib import Path
import subprocess
import wave
import edge_tts
import numpy as np

from latin_audio import SAMPLE_RATE

DEFAULT_VOICE = "en-US-BrianMultilingualNeural"
FALLBACK_VOICES = ("en-US-BrianMultilingualNeural", "en-US-SteffanNeural", "en-US-ChristopherNeural", "en-US-BrianNeural")
DEFAULT_RATE = "+50%"  # 1.5x natural playback speed
DEFAULT_PITCH = "-6Hz"
LEAD_IN_S = 0.06
TAIL_PAD_S = 0.12
MIN_STAGE_S = 2.2


def _default_stage_script(topic: dict) -> list[str]:
    """Build upbeat, natural, compliance-safe spoken narration for each reel stage."""
    reel = topic["reel"]
    if reel.get("voice_script"):
        return list(reel["voice_script"])

    hook_title = reel["hook_title"]
    hook_sub = reel["hook_subs"]["en"]
    lines = [
        f"Hey Miami! {hook_title}. {hook_sub}",
    ]
    transitions = ["First up:", "Next:", "Third:", "And finally:"]
    for idx, step in enumerate(reel["steps"]):
        lead = transitions[idx] if idx < len(transitions) else "Also:"
        spoken = step["subs"]["en"].lstrip("0123456789. ").strip()
        lines.append(f"{lead} {spoken}")

    kw = topic.get("keyword", topic["cta_slide"]["keyword"])
    lines.append(
        f"Love simple, practical tech like this? Save this guide for your next build, "
        f"drop {kw} in the comments, and check the link in our bio at Jas305 AI Culture!"
    )
    return lines


async def _synth_segment_mp3(
    text: str,
    out_mp3: Path,
    voice: str,
    rate: str,
    pitch: str,
) -> None:
    candidates = [voice] + [v for v in FALLBACK_VOICES if v != voice]
    last_err: Exception | None = None
    for cand in candidates:
        for attempt in range(2):
            try:
                comm = edge_tts.Communicate(text=text, voice=cand, rate=rate, pitch=pitch)
                await comm.save(str(out_mp3))
                if out_mp3.exists() and out_mp3.stat().st_size > 256:
                    return
            except Exception as exc:  # pragma: no cover - transient network fallback
                last_err = exc
                await asyncio.sleep(0.6 * (attempt + 1))
    raise RuntimeError(f"TTS synthesis failed across voices {candidates}: {last_err}")


def _decode_mp3_to_pcm_stereo(mp3_path: Path, wav_path: Path) -> np.ndarray:
    # Warm SM7B-style intense broadcast vocal chain: deep chest resonance at 125Hz,
    # de-box at 280Hz, intimate presence at 3.4kHz, subtle punchy compression, 11kHz rolloff.
    vocal_eq = (
        "highpass=f=68,"
        "equalizer=f=125:width_type=o:width=1.2:g=3.6,"
        "equalizer=f=280:width_type=o:width=1.0:g=-1.8,"
        "equalizer=f=3400:width_type=o:width=1.1:g=2.0,"
        "acompressor=threshold=-18dB:ratio=3:attack=8:release=110,"
        "lowpass=f=11000"
    )
    cmd = [
        "ffmpeg",
        "-y",
        "-nostats",
        "-loglevel",
        "error",
        "-i",
        str(mp3_path),
        "-af",
        vocal_eq,
        "-ar",
        str(SAMPLE_RATE),
        "-ac",
        "2",
        "-sample_fmt",
        "s16",
        str(wav_path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg decode failed for {mp3_path.name}: {proc.stderr}")

    with wave.open(str(wav_path), "rb") as wf:
        frames = wf.readframes(wf.getnframes())
    pcm = np.frombuffer(frames, dtype=np.int16).astype(np.float64) / 32767.0
    return pcm.reshape((-1, 2))


def synthesize_voiceover_segments(
    topic: dict,
    work_dir: Path,
    voice: str = DEFAULT_VOICE,
    rate: str = DEFAULT_RATE,
    pitch: str = DEFAULT_PITCH,
    fallback_durations: list[float] | None = None,
) -> tuple[list[np.ndarray], list[float], list[str]]:
    """Synthesize per-stage expressive narration and return (waveforms, stage_durations_s, scripts)."""
    scripts = _default_stage_script(topic)
    work_dir.mkdir(parents=True, exist_ok=True)
    waveforms: list[np.ndarray] = []
    stage_durations: list[float] = []

    for idx, line in enumerate(scripts):
        mp3_path = work_dir / f"seg_{idx:02d}.mp3"
        wav_path = work_dir / f"seg_{idx:02d}.wav"
        asyncio.run(_synth_segment_mp3(line, mp3_path, voice=voice, rate=rate, pitch=pitch))
        audio = _decode_mp3_to_pcm_stereo(mp3_path, wav_path)

        # Normalize each segment cleanly so loudness feels consistent & engaging
        peak = float(np.max(np.abs(audio))) if audio.size else 0.0
        if peak > 1e-4:
            audio = audio * (0.88 / peak)

        spoken_s = audio.shape[0] / float(SAMPLE_RATE)
        base_min = fallback_durations[idx] if (fallback_durations and idx < len(fallback_durations)) else MIN_STAGE_S
        # Guarantee enough breathing room for natural pacing AND comfortable <= 20 CPS captions
        dur_s = max(base_min, spoken_s + LEAD_IN_S + TAIL_PAD_S)
        waveforms.append(audio)
        stage_durations.append(round(dur_s, 3))

    return waveforms, stage_durations, scripts


def mix_voiceover_with_ducked_music(
    voice_segments: list[np.ndarray],
    stage_durations: list[float],
    music_wav_path: Path,
    out_wav_path: Path,
    music_idle_gain: float = 0.24,
    music_duck_gain: float = 0.075,
) -> Path:
    """Place stage voiceovers on timeline and smoothly duck the mild Latin bossa music bed."""
    total_samples = int(round(sum(stage_durations) * SAMPLE_RATE))
    voice_track = np.zeros((total_samples, 2), dtype=np.float64)
    duck_envelope = np.full(total_samples, music_idle_gain, dtype=np.float64)

    cursor_s = 0.0
    lead_samples = int(round(LEAD_IN_S * SAMPLE_RATE))
    ramp_samples = int(round(0.28 * SAMPLE_RATE))

    for seg, dur_s in zip(voice_segments, stage_durations):
        start_idx = int(round(cursor_s * SAMPLE_RATE)) + lead_samples
        end_idx = min(total_samples, start_idx + seg.shape[0])
        if end_idx > start_idx:
            seg_len = end_idx - start_idx
            voice_track[start_idx:end_idx] += seg[:seg_len]

            # Smoothly duck music during spoken segment
            d0 = max(0, start_idx - ramp_samples)
            d1 = min(total_samples, end_idx + ramp_samples)
            duck_envelope[start_idx:end_idx] = music_duck_gain
            if start_idx > d0:
                duck_envelope[d0:start_idx] = np.minimum(
                    duck_envelope[d0:start_idx],
                    np.linspace(music_idle_gain, music_duck_gain, start_idx - d0),
                )
            if d1 > end_idx:
                duck_envelope[end_idx:d1] = np.minimum(
                    duck_envelope[end_idx:d1],
                    np.linspace(music_duck_gain, music_idle_gain, d1 - end_idx),
                )
        cursor_s += dur_s

    with wave.open(str(music_wav_path), "rb") as wf:
        m_frames = wf.readframes(wf.getnframes())
    music_pcm = np.frombuffer(m_frames, dtype=np.int16).astype(np.float64) / 32767.0
    music_stereo = music_pcm.reshape((-1, 2))
    if music_stereo.shape[0] < total_samples:
        pad_rows = total_samples - music_stereo.shape[0]
        music_stereo = np.vstack([music_stereo, np.zeros((pad_rows, 2), dtype=np.float64)])
    else:
        music_stereo = music_stereo[:total_samples]

    mixed = voice_track * 0.92 + music_stereo * duck_envelope[:, None]
    mixed = np.tanh(mixed * 1.15) / 1.15
    pcm16 = np.clip(mixed * 32767.0, -32767, 32767).astype(np.int16)

    raw_mix = out_wav_path.with_suffix(".raw.wav")
    with wave.open(str(raw_mix), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(pcm16.tobytes())

    # Broadcast loudness polish for Instagram Reels & social playback (-16 LUFS, true peak -1.5 dBTP)
    cmd = [
        "ffmpeg",
        "-y",
        "-nostats",
        "-loglevel",
        "error",
        "-i",
        str(raw_mix),
        "-af",
        "highpass=f=75,loudnorm=I=-16:TP=-1.5:LRA=11",
        "-ar",
        str(SAMPLE_RATE),
        "-ac",
        "2",
        str(out_wav_path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if raw_mix.exists():
        raw_mix.unlink()
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg loudnorm failed: {proc.stderr}")

    return out_wav_path
