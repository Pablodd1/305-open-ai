"""Verification tests for the MIT Trilingual Minimalist Diagram & Mild Latin Audio Studio."""

from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
import unittest
import wave

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from diagram_studio import (  # noqa: E402
    CAROUSEL_H,
    CAROUSEL_W,
    REEL_H,
    REEL_W,
    render_cover_slide,
    render_reel_keyframe,
    write_social_captions,
    write_trilingual_srt_files,
)
from latin_audio import SAMPLE_RATE, generate_mild_latin_bossa_wav  # noqa: E402


class TestDiagramStudio(unittest.TestCase):
    def setUp(self) -> None:
        self.topic = json.loads((ROOT / "topics" / "01_free_local_ai_stack.json").read_text(encoding="utf-8"))

    def test_cover_slide_dimensions(self) -> None:
        slide = render_cover_slide(self.topic, total_slides=6)
        self.assertEqual(slide.size, (CAROUSEL_W, CAROUSEL_H))

    def test_reel_keyframe_dimensions(self) -> None:
        frame = render_reel_keyframe(self.topic, visible_steps=3, show_cta=False)
        self.assertEqual(frame.size, (REEL_W, REEL_H))

    def test_trilingual_captions_and_srts(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            write_social_captions(self.topic, out)
            write_trilingual_srt_files(self.topic, out)
            for fname in (
                "caption_trilingual_305.txt",
                "caption_01_english.txt",
                "caption_02_espanol.txt",
                "caption_03_kreyol.txt",
                "caption_youtube.txt",
                "subtitles_en.srt",
                "subtitles_es.srt",
                "subtitles_ht.srt",
            ):
                p = out / fname
                self.assertTrue(p.exists(), f"Missing {fname}")
                content = p.read_text(encoding="utf-8")
                self.assertGreater(len(content), 40)

            # Verify 2026 Instagram 5-hashtag cap compliance
            for cap_file in ("caption_trilingual_305.txt", "caption_01_english.txt", "caption_02_espanol.txt", "caption_03_kreyol.txt"):
                last_line = (out / cap_file).read_text(encoding="utf-8").strip().splitlines()[-1]
                tags = [tok for tok in last_line.split() if tok.startswith("#")]
                self.assertEqual(len(tags), 5)

            # Verify IG 2200-char limit compliance on unified trilingual caption
            unified_len = len((out / "caption_trilingual_305.txt").read_text(encoding="utf-8"))
            self.assertLess(unified_len, 2100)

    def test_mild_latin_wav_generation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_wav = Path(tmp) / "bossa.wav"
            generate_mild_latin_bossa_wav(tmp_wav, duration_s=2.0)
            self.assertTrue(tmp_wav.exists())
            with wave.open(str(tmp_wav), "rb") as wf:
                self.assertEqual(wf.getnchannels(), 2)
                self.assertEqual(wf.getframerate(), SAMPLE_RATE)
                self.assertEqual(wf.getnframes(), SAMPLE_RATE * 2)


if __name__ == "__main__":
    unittest.main()
