"""Generate minimalist 305 Open AI profile avatar (1080x1080) & YouTube banner (2048x1152),
and stage ready-to-post carousels + 9:16 Latin-chill reels in ready-to-post/.
"""

from __future__ import annotations

from pathlib import Path
import shutil
from PIL import Image, ImageDraw

from diagram_studio import (
    ACCENT_GOLD,
    ACCENT_ORANGE,
    BG_CREAM,
    CARD_DARK,
    INK_BLACK,
    INK_MUTED,
    PEACH_HIGHLIGHT,
    PILL_WHITE,
    TEXT_LIGHT,
    _draw_centered_text,
    _load_font,
    _paste_shadow_box,
    _text_width,
)

ROOT = Path(__file__).resolve().parents[1]


def render_avatar(out_path: Path) -> None:
    s = 2
    w = h = 1080 * s
    img = Image.new("RGBA", (w, h), (*BG_CREAM, 255))
    _paste_shadow_box(img, (170 * s, 170 * s, 910 * s, 910 * s), 160 * s, CARD_DARK, blur=36, offset_y=22, shadow_alpha=75)
    draw = ImageDraw.Draw(img)

    # Top terracotta pill inside dark emblem
    tag = "MIAMI BEACH"
    f_tag = _load_font(34 * s, "bold")
    tw = _text_width(draw, tag, f_tag) + 64 * s
    tx0 = (w - tw) // 2
    draw.rounded_rectangle((tx0, 275 * s, tx0 + tw, 338 * s), radius=30 * s, fill=ACCENT_ORANGE)
    _draw_centered_text(draw, w // 2, 285 * s, tag, f_tag, PILL_WHITE)

    # Giant "305" + "OPEN AI LAB" (Option 1 Editorial Sand & Obsidian)
    _draw_centered_text(draw, w // 2, 340 * s, "305", _load_font(232 * s, "bold"), TEXT_LIGHT)
    draw.rounded_rectangle((310 * s, 602 * s, 770 * s, 610 * s), radius=4 * s, fill=ACCENT_ORANGE)
    _draw_centered_text(draw, w // 2, 642 * s, "OPEN AI LAB", _load_font(68 * s, "bold"), ACCENT_GOLD)
    _draw_centered_text(draw, w // 2, 748 * s, "MIT  •  EN  •  ES  •  HT", _load_font(29 * s, "mono"), (188, 182, 172))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").resize((1080, 1080), Image.Resampling.LANCZOS).save(out_path, quality=95)


def render_youtube_banner(out_path: Path) -> None:
    # YouTube safe area for all devices is centered 1546x423 inside 2048x1152
    w, h = 2048, 1152
    img = Image.new("RGBA", (w, h), (*BG_CREAM, 255))
    _paste_shadow_box(img, (290, 385, w - 290, 767), 36, CARD_DARK, blur=24, offset_y=12, shadow_alpha=65)
    draw = ImageDraw.Draw(img)

    _draw_centered_text(draw, w // 2, 430, "MIAMI BEACH  •  INDEPENDENT MIT OPEN-SOURCE GUIDE", _load_font(22, "bold"), ACCENT_ORANGE)
    _draw_centered_text(draw, w // 2, 474, "305 Open AI Lab", _load_font(90, "bold"), TEXT_LIGHT)

    hl = "Simple AI Diagrams for Everyday People & Developers  •  Open-Source Local Guides"
    f_sub = _load_font(26, "semibold")
    hw = _text_width(draw, hl, f_sub) + 44
    hx0 = (w - hw) // 2
    draw.rounded_rectangle((hx0, 608, hx0 + hw, 656), radius=14, fill=PEACH_HIGHLIGHT)
    _draw_centered_text(draw, w // 2, 614, hl, f_sub, INK_BLACK)

    _draw_centered_text(
        draw,
        w // 2,
        686,
        "pablodd1.github.io/305-open-ai  •  aidynamic.pro  •  @racepreview (RacePath3D)  •  buildingapp.us  •  305business.llc",
        _load_font(20, "regular"),
        (195, 189, 178),
    )
    _draw_centered_text(
        draw,
        w // 2,
        724,
        "Independent educational community project — not affiliated with third-party tool or model vendors.",
        _load_font(16, "regular"),
        (146, 140, 132),
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(out_path, quality=95)


def stage_ready_to_post() -> None:
    ready = ROOT / "ready-to-post"
    brand_dir = ready / "brand-assets"
    brand_dir.mkdir(parents=True, exist_ok=True)
    render_avatar(brand_dir / "avatar_305_open_ai_1080x1080.png")
    render_avatar(brand_dir / "avatar_305_open_ai_lab_1080x1080.png")
    render_youtube_banner(brand_dir / "youtube_banner_305_open_ai_2048x1152.png")
    render_youtube_banner(brand_dir / "banner_305_open_ai_lab_2048x1152.png")

    outputs = ROOT / "outputs"
    for pack_dir in sorted(outputs.iterdir()):
        if not pack_dir.is_dir() or pack_dir.name.startswith("_"):
            continue
        dest = ready / pack_dir.name
        if dest.exists():
            shutil.rmtree(dest)
        shutil.copytree(pack_dir, dest)


if __name__ == "__main__":
    stage_ready_to_post()
    print("Staged brand assets and 3 ready-to-post packs in ready-to-post/")
