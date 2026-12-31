"""Batch-render all topic JSON files in topics/ into ready-to-post carousels + Latin-chill reels."""

from __future__ import annotations

import json
from pathlib import Path
from diagram_studio import build_topic_pack

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    topics_dir = ROOT / "topics"
    outputs_dir = ROOT / "outputs"
    results = []
    for topic_file in sorted(topics_dir.glob("*.json")):
        pack_out = outputs_dir / topic_file.stem
        summary = build_topic_pack(topic_file, pack_out)
        results.append({"topic": topic_file.name, **summary})
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
