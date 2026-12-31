"""Verification tests for the MIT Minimalist Diagram & Mild Latin Audio Studio."""

from __future__ import annotations

from pathlib import Path
import sys
import unittest
import wave

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from diagram_studio import CAROUSEL_H, CAROUSEL_W, REEL_H, REEL_W, render_cover_slide, render_reel_keyframe  # noqa: E402
from latin_audio import SAMPLE_RATE, generate_mild_latin_bossa_wav  # noqa: E402
import json  # noqa: E402


class TestDiagramStudio(unittest.TestCase):
    def setUp(self) -> None:
        self.topic = json.loads((ROOT / "topics" / "01_free_local_ai_stack.json").read_text(encoding="utf-8"))

    def test_cover_slide_dimensions(self) -> None:
        slide = render_cover_slide(self.topic, total_slides=6)
        self.assertEqual(slide.size, (CAROUSEL_W, CAROUSEL_H))

    def test_reel_keyframe_dimensions(self) -> None:
        frame = render_reel_keyframe(self.topic, visible_steps=3, show_cta=False)
        self.assertEqual(frame.size, (REEL_W, REEL_H))

    def test_mild_latin_wav_generation(self) -> None:
        tmp_wav = ROOT / "outputs" / "_test_bossa.wav"
        try:
            generate_mild_latin_bossa_wav(tmp_wav, duration_s=2.0)
            self.assertTrue(tmp_wav.exists())
            with wave.open(str(tmp_wav), "rb") as wf:
                self.assertEqual(wf.getnchannels(), 2)
                self.assertEqual(wf.getframerate(), SAMPLE_RATE)
                self.assertEqual(wf.getnframes(), SAMPLE_RATE * 2)
        finally:
            if tmp_wav.exists():
                tmp_wav.unlink()


if __name__ == "__main__":
    unittest.main()
