"""Generate Style 2 (Miami Deco Magazine Poster) brand identity kit for Jas305 AI Culture:
  - Avatar / Profile Logo (1080x1080 PNG, circular-crop safe for IG/Threads/TikTok/X/FB)
  - Web Hub / OG Social Card Banner (2048x1152 PNG)
  - X (Twitter) Header Banner (1500x500 PNG)
  - Facebook Page Cover Banner (1640x624 PNG)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

from diagram_studio import (
    BG_CREAM,
    COBALT,
    CORAL,
    INK_BLACK,
    PILL_WHITE,
    SUN_GOLD,
    _draw_centered_text,
    _fit_font,
    _load_font,
    _text_width,
)

ROOT = Path(__file__).resolve().parents[1]


def render_avatar(out_path: Path) -> None:
    """1080x1080 Miami Deco Magazine emblem designed to look razor-sharp in circular avatars."""
    s = 2
    w = h = 1080 * s
    img = Image.new("RGB", (w, h), BG_CREAM)
    draw = ImageDraw.Draw(img)

    cx, cy = w // 2, h // 2
    # Outer Deco cobalt circle + crisp coral inner ring
    r_outer = 468 * s
    draw.ellipse((cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer), fill=COBALT, outline=INK_BLACK, width=10 * s)
    r_inner = 428 * s
    draw.ellipse((cx - r_inner, cy - r_inner, cx + r_inner, cy + r_inner), outline=CORAL, width=10 * s)

    # Top gold issue label
    _draw_centered_text(draw, cx, 224 * s, "MIAMI BEACH", _load_font(34 * s, "bold"), SUN_GOLD)
    draw.line((cx - 190 * s, 278 * s, cx + 190 * s, 278 * s), fill=CORAL, width=6 * s)

    # Serif Masthead Wordmark (crisp breathing gap above coral ribbon)
    _draw_centered_text(draw, cx, 302 * s, "Jas", _load_font(164 * s, "serif_italic"), BG_CREAM)
    _draw_centered_text(draw, cx, 466 * s, "305", _load_font(184 * s, "serif_bold"), SUN_GOLD)

    # Coral ribbon bar
    draw.rectangle((cx - 296 * s, 704 * s, cx + 296 * s, 776 * s), fill=CORAL)
    _draw_centered_text(draw, cx, 718 * s, "AI CULTURE", _load_font(48 * s, "bold"), BG_CREAM)

    # Clean bottom language micro-tag
    _draw_centered_text(draw, cx, 814 * s, "EN  •  ES  •  KREYÒL", _load_font(28 * s, "bold"), BG_CREAM)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.resize((1080, 1080), Image.Resampling.LANCZOS).save(out_path, quality=95)


def render_youtube_banner(out_path: Path) -> None:
    """2048x1152 Style 2 OG/Hub Banner (kept under legacy function name for compatibility)."""
    w, h = 2048, 1152
    img = Image.new("RGB", (w, h), BG_CREAM)
    draw = ImageDraw.Draw(img)

    # Top masthead + coral divider
    draw.rectangle((0, 0, w, 170), fill=COBALT)
    draw.text((104, 66), "MIAMI BEACH ISSUE  •  VOL. 01", font=_load_font(30, "bold"), fill=SUN_GOLD)
    right_lbl = "EN  •  ES  •  KREYÒL AYISYEN"
    draw.text((w - 104 - _text_width(draw, right_lbl, _load_font(30, "bold")), 66), right_lbl, font=_load_font(30, "bold"), fill=BG_CREAM)
    draw.rectangle((0, 170, w, 190), fill=CORAL)

    # Central framed editorial masthead card
    draw.rectangle((148, 298, w - 148, 848), fill=PILL_WHITE, outline=INK_BLACK, width=6)
    draw.rectangle((160, 310, w - 160, 836), outline=COBALT, width=3)

    _draw_centered_text(draw, w // 2, 356, "INDEPENDENT AI & OPEN-SOURCE EDUCATION", _load_font(26, "bold"), CORAL)
    _draw_centered_text(draw, w // 2, 404, "Jas305 AI Culture", _load_font(124, "serif_bold"), COBALT)
    draw.line((320, 566, w - 320, 566), fill=INK_BLACK, width=5)
    _draw_centered_text(
        draw,
        w // 2,
        594,
        "Plain-language guides, local AI stacks & Q&A for everyday Miami builders.",
        _load_font(38, "serif_italic"),
        CORAL,
    )
    _draw_centered_text(
        draw,
        w // 2,
        668,
        "@jas305aiculture  •  pablodd1.github.io/305-open-ai  •  aidynamic.pro  •  @racepreview",
        _load_font(26, "bold"),
        INK_BLACK,
    )
    _draw_centered_text(
        draw,
        w // 2,
        742,
        "MIT-licensed educational project — independent, not affiliated with OpenAI, xAI, or third-party vendors.",
        _load_font(22, "serif"),
        (78, 82, 92),
    )

    # Bottom cobalt stripe
    draw.rectangle((0, h - 148, w, h), fill=COBALT)
    _draw_centered_text(draw, w // 2, h - 98, "MIAMI BEACH (305)  •  SAVE, LEARN & BUILD IN YOUR LANGUAGE", _load_font(28, "bold"), SUN_GOLD)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, quality=95)


def render_x_banner(out_path: Path) -> None:
    """1500x500 Style 2 X (Twitter) header keeping bottom-left avatar area clear."""
    w, h = 1500, 500
    img = Image.new("RGB", (w, h), BG_CREAM)
    draw = ImageDraw.Draw(img)

    draw.rectangle((0, 0, w, 72), fill=COBALT)
    draw.rectangle((0, 72, w, 84), fill=CORAL)
    draw.rectangle((0, h - 54, w, h), fill=COBALT)

    draw.text((w - 500, 22), "MIAMI BEACH  •  EN  •  ES  •  KREYÒL", font=_load_font(21, "bold"), fill=SUN_GOLD)

    # Shift primary lockup slightly right so X avatar circle never covers text
    tx = 320
    draw.text((tx, 134), "Jas305 AI Culture", font=_load_font(86, "serif_bold"), fill=COBALT)
    draw.line((tx, 248, w - 90, 248), fill=INK_BLACK, width=4)
    draw.text((tx, 270), "Local AI, Open-Source Guides & Daily AI/LLM Q&A.", font=_load_font(32, "serif_italic"), fill=CORAL)
    draw.text((tx, 332), "@jas305aiculture  •  MIT Licensed  •  pablodd1.github.io/305-open-ai", font=_load_font(23, "bold"), fill=INK_BLACK)

    draw.text((tx, h - 38), "Independent educational project — not affiliated with third-party AI vendors.", font=_load_font(17, "serif"), fill=BG_CREAM)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, quality=95)


def render_fb_banner(out_path: Path) -> None:
    """1640x624 Style 2 Facebook Page cover banner (centered safe zone)."""
    w, h = 1640, 624
    img = Image.new("RGB", (w, h), BG_CREAM)
    draw = ImageDraw.Draw(img)

    draw.rectangle((0, 0, w, 92), fill=COBALT)
    draw.rectangle((0, 92, w, 108), fill=CORAL)
    draw.rectangle((0, h - 78, w, h), fill=COBALT)

    _draw_centered_text(draw, w // 2, 32, "MIAMI BEACH ISSUE  •  VOL. 01  •  EN / ES / KREYÒL AYISYEN", _load_font(24, "bold"), SUN_GOLD)
    _draw_centered_text(draw, w // 2, 168, "Jas305 AI Culture", _load_font(104, "serif_bold"), COBALT)
    draw.line((250, 304, w - 250, 304), fill=INK_BLACK, width=4)
    _draw_centered_text(draw, w // 2, 328, "Simple local AI guides & Q&A for everyday Miami builders.", _load_font(36, "serif_italic"), CORAL)
    _draw_centered_text(draw, w // 2, 404, "@jas305aiculture  •  github.com/Pablodd1/305-open-ai", _load_font(25, "bold"), INK_BLACK)
    _draw_centered_text(draw, w // 2, h - 52, "Independent educational project — not affiliated with OpenAI, xAI, or listed vendors.", _load_font(19, "serif"), BG_CREAM)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, quality=95)


def stage_ready_to_post() -> dict[str, str]:
    ready = ROOT / "ready-to-post"
    brand_dir = ready / "brand-assets"
    brand_dir.mkdir(parents=True, exist_ok=True)

    paths = {
        "avatar_jas305": brand_dir / "avatar_jas305_ai_culture_1080x1080.png",
        "og_banner": brand_dir / "banner_jas305_ai_culture_2048x1152.png",
        "x_banner": brand_dir / "x_banner_jas305_ai_culture_1500x500.png",
        "fb_banner": brand_dir / "fb_banner_jas305_ai_culture_1640x624.png",
    }
    render_avatar(paths["avatar_jas305"])
    render_youtube_banner(paths["og_banner"])
    render_x_banner(paths["x_banner"])
    render_fb_banner(paths["fb_banner"])

    # Update live GitHub Pages social preview card
    docs_og = ROOT / "docs" / "og-card.png"
    render_youtube_banner(docs_og)
    paths["docs_og"] = docs_og
    return {k: str(v) for k, v in paths.items()}


if __name__ == "__main__":
    print(json.dumps(stage_ready_to_post(), indent=2))
