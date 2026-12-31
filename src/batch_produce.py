"""Batch-render all topic JSON files in topics/ into ready-to-post carousels + Latin-chill reels."""

from __future__ import annotations

import json
from pathlib import Path
import shutil
from diagram_studio import build_topic_pack

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    topics_dir = ROOT / "topics"
    outputs_dir = ROOT / "outputs"
    ready_dir = ROOT / "ready-to-post"
    ready_dir.mkdir(parents=True, exist_ok=True)
    results = []
    for topic_file in sorted(topics_dir.glob("*.json")):
        pack_out = outputs_dir / topic_file.stem
        summary = build_topic_pack(topic_file, pack_out)
        pack_ready = ready_dir / topic_file.stem
        shutil.copytree(pack_out, pack_ready, dirs_exist_ok=True)
        results.append({"topic": topic_file.name, **summary})
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
