"""Verification tests for the MIT Trilingual Minimalist Diagram Studio, 10 Topic Packs & SEO/LLMO Hub."""

from __future__ import annotations

import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
import wave
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from diagram_studio import (  # noqa: E402
    CAROUSEL_H,
    CAROUSEL_W,
    REEL_H,
    REEL_STAGES,
    REEL_W,
    SCALE,
    _fit_font,
    _text_width,
    render_cover_slide,
    render_cta_slide,
    render_reel_keyframe,
    write_social_captions,
    write_trilingual_srt_files,
)
from latin_audio import SAMPLE_RATE, generate_mild_latin_bossa_wav  # noqa: E402


class TestDiagramStudio(unittest.TestCase):
    def setUp(self) -> None:
        self.topic_files = sorted((ROOT / "topics").glob("*.json"))
        self.topics = [json.loads(p.read_text(encoding="utf-8")) for p in self.topic_files]
        self.topic = self.topics[0]

    def test_ten_distinct_topic_packs_present(self) -> None:
        self.assertEqual(len(self.topic_files), 10, "Expected exactly 10 topic packs in topics/")
        slugs = [t["slug"] for t in self.topics]
        keywords = [t["keyword"] for t in self.topics]
        self.assertEqual(len(set(slugs)), 10, "Topic slugs must be unique")
        self.assertEqual(len(set(keywords)), 10, "Topic CTA keywords must be unique")

    def test_cover_slide_and_reel_dimensions_all_packs(self) -> None:
        probe_draw = ImageDraw.Draw(Image.new("RGB", (100, 100)))
        for path, topic in zip(self.topic_files, self.topics):
            with self.subTest(topic=path.name):
                total_slides = len(topic["items"]) + 2
                slide = render_cover_slide(topic, total_slides=total_slides)
                self.assertEqual(slide.size, (CAROUSEL_W, CAROUSEL_H))
                cta_slide = render_cta_slide(topic, total_slides=total_slides)
                self.assertEqual(cta_slide.size, (CAROUSEL_W, CAROUSEL_H))
                frame = render_reel_keyframe(topic, visible_steps=len(topic["reel"]["steps"]), show_cta=True)
                self.assertEqual(frame.size, (REEL_W, REEL_H))

                # Verify auto-fitted headlines stay inside the 940px horizontal safe zone
                for text, base_px in (
                    (topic["cover"]["title_line_1"], 66),
                    (topic["cta_slide"]["title"], 58),
                    (topic["reel"]["hook_title"], 56),
                ):
                    fitted = _fit_font(probe_draw, text, base_px * SCALE, "bold", 940 * SCALE)
                    self.assertLessEqual(_text_width(probe_draw, text, fitted), 940 * SCALE)

    def test_trilingual_captions_and_srts_all_packs(self) -> None:
        srt_time_re = re.compile(r"^\d{2}:\d{2}:\d{2},\d{3} --> \d{2}:\d{2}:\d{2},\d{3}$")
        for path, topic in zip(self.topic_files, self.topics):
            with self.subTest(topic=path.name):
                with tempfile.TemporaryDirectory() as tmp:
                    out = Path(tmp)
                    write_social_captions(topic, out)
                    write_trilingual_srt_files(topic, out)

                    for fname in (
                        "caption_trilingual_305.txt",
                        "caption_01_english.txt",
                        "caption_02_espanol.txt",
                        "caption_03_kreyol.txt",
                        "caption_instagram.txt",
                        "caption_youtube.txt",
                        "subtitles_en.srt",
                        "subtitles_es.srt",
                        "subtitles_ht.srt",
                    ):
                        p = out / fname
                        self.assertTrue(p.exists(), f"Missing {fname} in {path.name}")
                        self.assertGreater(len(p.read_text(encoding="utf-8")), 40)

                    # Verify 2026 Instagram 5-hashtag cap & <= 2200 char limit across all IG captions
                    for cap_file in (
                        "caption_trilingual_305.txt",
                        "caption_01_english.txt",
                        "caption_02_espanol.txt",
                        "caption_03_kreyol.txt",
                    ):
                        text = (out / cap_file).read_text(encoding="utf-8").strip()
                        self.assertLessEqual(len(text), 2200, f"{cap_file} exceeds 2200 chars in {path.name}")
                        last_line = text.splitlines()[-1]
                        tags = [tok for tok in last_line.split() if tok.startswith("#")]
                        self.assertEqual(len(tags), 5, f"{cap_file} must have exactly 5 hashtags in {path.name}")

                    # Verify SRT structure and cue count matches REEL_STAGES
                    for lang in ("en", "es", "ht"):
                        srt_text = (out / f"subtitles_{lang}.srt").read_text(encoding="utf-8").strip()
                        blocks = [b.strip().splitlines() for b in srt_text.split("\n\n") if b.strip()]
                        self.assertEqual(len(blocks), len(REEL_STAGES))
                        for idx, lines in enumerate(blocks, start=1):
                            self.assertEqual(lines[0], str(idx))
                            self.assertRegex(lines[1], srt_time_re)
                            self.assertGreater(len(lines[2].strip()), 8)

    def test_mild_latin_wav_generation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_wav = Path(tmp) / "bossa.wav"
            generate_mild_latin_bossa_wav(tmp_wav, duration_s=2.0)
            self.assertTrue(tmp_wav.exists())
            with wave.open(str(tmp_wav), "rb") as wf:
                self.assertEqual(wf.getnchannels(), 2)
                self.assertEqual(wf.getframerate(), SAMPLE_RATE)
                self.assertEqual(wf.getnframes(), SAMPLE_RATE * 2)

    def test_docs_seo_and_llmo_hub_integrity(self) -> None:
        docs = ROOT / "docs"
        index_html = (docs / "index.html").read_text(encoding="utf-8")
        robots_txt = (docs / "robots.txt").read_text(encoding="utf-8")
        sitemap_xml = (docs / "sitemap.xml").read_text(encoding="utf-8")
        llms_txt = (docs / "llms.txt").read_text(encoding="utf-8")

        # Validate JSON-LD inside index.html
        ld_match = re.search(
            r'<script type="application/ld\+json">(.*?)</script>',
            index_html,
            flags=re.DOTALL,
        )
        self.assertIsNotNone(ld_match, "Missing JSON-LD script in docs/index.html")
        ld_data = json.loads(ld_match.group(1))
        graph_types = {node.get("@type") for node in ld_data.get("@graph", [])}
        self.assertTrue({"Organization", "SoftwareSourceCode", "FAQPage", "BreadcrumbList"}.issubset(graph_types))

        # Verify no invented AI meta tags & no raw Markdown backticks in HTML
        for forbidden in ("claude:instructions", "perplexity:source", "openai:title", "ai:bot", "llm-friendly", "`@305openai`"):
            self.assertNotIn(forbidden, index_html.lower())

        # Verify social preview card image exists and is referenced in OG + Twitter tags
        self.assertTrue((docs / "og-card.png").exists(), "Missing docs/og-card.png for social cards")
        self.assertIn('property="og:image"', index_html)
        self.assertIn('name="twitter:image"', index_html)
        self.assertIn("#RacePath3D", index_html)

        # Verify all 9 venture ecosystem domains/handles are linked in docs/index.html & docs/llms.txt
        required_ecosystem = [
            "aidynamic.pro",
            "aidynamics.art",
            "@racepreview",
            "apexstridelab.com",
            "buildingapp.us",
            "cedexx.net",
            "aimedicalscriber.com",
            "medicalbillingmb.com",
            "hotelrateintel.com",
            "305business.llc",
            "@jasmelacosta",
        ]
        for token in required_ecosystem:
            self.assertIn(token, index_html, f"Missing {token} in docs/index.html")
            self.assertIn(token, llms_txt, f"Missing {token} in docs/llms.txt")

        # Verify robots.txt allows major AI crawlers & declares Sitemap
        for bot in ("GPTBot", "OAI-SearchBot", "PerplexityBot", "ClaudeBot", "Sitemap:"):
            self.assertIn(bot, robots_txt)

        # Verify sitemap.xml is well-formed XML with canonical URL
        root_xml = ET.fromstring(sitemap_xml)
        locs = [el.text for el in root_xml.iter() if el.tag.endswith("loc")]
        self.assertIn("https://pablodd1.github.io/305-open-ai/", locs)

    def test_calendar_and_mirror_script_present(self) -> None:
        cal = (ROOT / "POSTING_CALENDAR_30_DAYS.md").read_text(encoding="utf-8")
        for topic_file in self.topic_files:
            self.assertIn(topic_file.stem, cal, f"{topic_file.stem} missing from POSTING_CALENDAR_30_DAYS.md")
        self.assertIn("Day 30", cal)
        mirror = (ROOT / "scripts" / "mirror_sync.ps1").read_text(encoding="utf-8")
        for hub in ("CodebergUrl", "SourceForgeUrl", "GiteaUrl", "-DryRun"):
            self.assertIn(hub, mirror)

    def test_mirror_sync_script_without_origin_remote(self) -> None:
        """Regression test: mirror_sync.ps1 must succeed when 'origin' is absent and pushing to bare mirrors."""
        script = ROOT / "scripts" / "mirror_sync.ps1"
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            bare_cb = tmp_path / "codeberg.git"
            bare_sf = tmp_path / "sourceforge.git"
            work = tmp_path / "repo"
            subprocess.run(["git", "init", "--bare", str(bare_cb)], check=True, capture_output=True)
            subprocess.run(["git", "init", "--bare", str(bare_sf)], check=True, capture_output=True)
            subprocess.run(["git", "init", "-b", "main", str(work)], check=True, capture_output=True)
            subprocess.run(["git", "-C", str(work), "config", "user.email", "test@example.com"], check=True)
            subprocess.run(["git", "-C", str(work), "config", "user.name", "Test"], check=True)
            (work / "README.md").write_text("305 test\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(work), "add", "README.md"], check=True)
            subprocess.run(["git", "-C", str(work), "commit", "-m", "init"], check=True, capture_output=True)

            proc = subprocess.run(
                [
                    "powershell",
                    "-NoProfile",
                    "-ExecutionPolicy",
                    "Bypass",
                    "-File",
                    str(script),
                    "-CodebergUrl",
                    str(bare_cb),
                    "-SourceForgeUrl",
                    str(bare_sf),
                ],
                cwd=str(work),
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0, f"mirror_sync.ps1 failed:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}")
            # Verify commits landed in both bare mirrors
            for bare in (bare_cb, bare_sf):
                log = subprocess.run(["git", "--git-dir", str(bare), "rev-parse", "refs/heads/main"], capture_output=True, text=True)
                self.assertEqual(log.returncode, 0, f"Branch main not pushed to {bare}")

    def test_voiceover_script_builder_and_no_risk_words(self) -> None:
        from voiceover import _default_stage_script

        for tf in self.topic_files:
            topic = json.loads(tf.read_text(encoding="utf-8"))
            lines = _default_stage_script(topic)
            self.assertGreaterEqual(len(lines), 6, f"{tf.name} expected >= 6 voiced stages")
            joined = " ".join(lines)
            for bad in ("HIPAA", "zero leak", "100% private", "ChatGPT", "Elon", "Musk"):
                self.assertNotIn(bad.lower(), joined.lower(), f"Risky word {bad} in voice script for {tf.name}")

    def test_no_compromising_phrases_in_public_content(self) -> None:
        forbidden = re.compile(
            r"\bHIPAA\b|zero\s+leak|data\s+leak|cloud\s+leak|100%\s*(private|offline|free|yours|logged)"
            r"|stop\s+paying|\$\d+/mo|\$\d+\s*al\s*mes|\$\d+\s*pa\s*mwa|\bChatGPT\b|\bElon\b|\bMusk\b"
            r"|zero\s+risk|anti-ban|anti-spam|auto-DM\s+scraper|zero-strike|130k\+|844k|314B"
            r"|cleaner\s+first-pass|faster\s+pay|save\s+\$\d+",
            re.IGNORECASE,
        )
        scan_files = list((ROOT / "topics").glob("*.json")) + [
            ROOT / "README.md",
            ROOT / "docs" / "index.html",
            ROOT / "docs" / "llms.txt",
            ROOT / "POSTING_CALENDAR_30_DAYS.md",
            ROOT / "PROFILE_SETUP_305_OPEN_AI.md",
            ROOT / "STUDY_AND_STRATEGY.md",
            ROOT / "TRILINGUAL_MIAMI_STRATEGY.md",
        ]
        violations: list[str] = []
        for path in scan_files:
            for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
                match = forbidden.search(line)
                if match:
                    violations.append(f"{path.name}:L{lineno}: {match.group(0)}")
        self.assertEqual(violations, [], f"Compromising phrases found: {violations}")


if __name__ == "__main__":
    unittest.main()
