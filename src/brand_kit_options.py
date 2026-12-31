"""Generate 3 distinct, compliance-safe logo options (1080x1080) and 3 matching YouTube/social banners (2048x1152).

Options:
  1. Editorial Sand & Obsidian ("305 Open AI" — matches current carousel palette)
  2. Coastal Ocean Circuit ("305 Open Lab" — trademark-neutral geometric wave/node mark)
  3. Miami Blueprint Sunrise ("305 Local Lab" — crisp ivory emblem, trademark-neutral)
"""

from __future__ import annotations

import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

from diagram_studio import (
    _draw_centered_text,
    _load_font,
    _paste_shadow_box,
    _text_width,
)

# Palette 1 — Editorial Sand & Obsidian
SAND_BG = (239, 236, 228)
OBSIDIAN = (22, 21, 19)
TERRACOTTA = (224, 90, 43)
PEACH = (247, 197, 168)
GOLD = (233, 196, 106)
WARM_WHITE = (250, 248, 242)

# Palette 2 — Coastal Ocean Slate & Teal
OCEAN_DARK = (14, 34, 43)
OCEAN_CARD = (20, 47, 59)
TEAL = (42, 157, 143)
TEAL_BRIGHT = (102, 204, 193)
SAND_LIGHT = (244, 241, 234)
CORAL_SOFT = (231, 111, 81)

# Palette 3 — Architectural Ivory Blueprint
IVORY_BG = (248, 245, 238)
GRID_LINE = (227, 221, 209)
CHARCOAL = (28, 30, 33)
INK_SUB = (92, 90, 84)


def _draw_node_icon(draw: ImageDraw.ImageDraw, cx: int, cy: int, r: int, color: tuple[int, int, int], ring: tuple[int, int, int]) -> None:
    """Draw a clean 3-node open-source graph symbol."""
    pts = [
        (cx - int(r * 0.72), cy + int(r * 0.36)),
        (cx, cy - int(r * 0.62)),
        (cx + int(r * 0.72), cy + int(r * 0.36)),
    ]
    w_line = max(4, int(r * 0.14))
    draw.line([pts[0], pts[1], pts[2]], fill=color, width=w_line)
    draw.line([pts[0], pts[2]], fill=ring, width=max(3, w_line - 2))
    nr = int(r * 0.28)
    for i, (px, py) in enumerate(pts):
        fill_c = CORAL_SOFT if i == 1 else color
        draw.ellipse((px - nr, py - nr, px + nr, py + nr), fill=fill_c, outline=WARM_WHITE, width=max(2, int(r * 0.06)))


def _draw_wave_arcs(draw: ImageDraw.ImageDraw, x0: int, x1: int, y_base: int, amp: int, color: tuple[int, int, int], width: int) -> None:
    pts: list[tuple[float, float]] = []
    steps = 120
    for i in range(steps + 1):
        t = i / steps
        x = x0 + (x1 - x0) * t
        y = y_base + math.sin(t * math.pi * 2.0) * amp
        pts.append((x, y))
    draw.line(pts, fill=color, width=width, joint="curve")


def _draw_blueprint_grid(draw: ImageDraw.ImageDraw, w: int, h: int, step: int) -> None:
    for gx in range(0, w, step):
        draw.line((gx, 0, gx, h), fill=GRID_LINE, width=1)
    for gy in range(0, h, step):
        draw.line((0, gy, w, gy), fill=GRID_LINE, width=1)


# ---------------------------------------------------------------------------
# LOGO 1 — Editorial Sand & Obsidian ("305 Open AI" minimal badge)
# ---------------------------------------------------------------------------
def render_logo_01(out_path: Path) -> None:
    s = 2
    w = h = 1080 * s
    img = Image.new("RGBA", (w, h), (*SAND_BG, 255))
    _paste_shadow_box(img, (150 * s, 150 * s, 930 * s, 930 * s), 170 * s, OBSIDIAN, blur=36, offset_y=22, shadow_alpha=72)
    draw = ImageDraw.Draw(img)

    # Terracotta top pill
    tag = "MIAMI BEACH"
    f_tag = _load_font(30 * s, "bold")
    tw = _text_width(draw, tag, f_tag) + 64 * s
    tx0 = (w - tw) // 2
    draw.rounded_rectangle((tx0, 264 * s, tx0 + tw, 322 * s), radius=28 * s, fill=TERRACOTTA)
    _draw_centered_text(draw, w // 2, 273 * s, tag, f_tag, WARM_WHITE)

    # Clean geometric 3-bar accent beside numeral
    _draw_centered_text(draw, w // 2, 340 * s, "305", _load_font(232 * s, "bold"), WARM_WHITE)
    draw.rounded_rectangle((310 * s, 602 * s, 770 * s, 610 * s), radius=4 * s, fill=TERRACOTTA)
    _draw_centered_text(draw, w // 2, 642 * s, "OPEN AI LAB", _load_font(68 * s, "bold"), GOLD)
    _draw_centered_text(draw, w // 2, 748 * s, "MIT  •  EN  •  ES  •  HT", _load_font(29 * s, "mono"), (188, 182, 172))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").resize((1080, 1080), Image.Resampling.LANCZOS).save(out_path, quality=95)


# ---------------------------------------------------------------------------
# LOGO 2 — Coastal Ocean Slate & Teal ("305 Open Lab" — trademark-neutral)
# ---------------------------------------------------------------------------
def render_logo_02(out_path: Path) -> None:
    s = 2
    w = h = 1080 * s
    img = Image.new("RGBA", (w, h), (*OCEAN_DARK, 255))
    draw = ImageDraw.Draw(img)

    # Outer concentric soft teal circle (looks great cropped circular on IG/YT)
    cx, cy = w // 2, h // 2
    r_outer = 430 * s
    draw.ellipse((cx - r_outer, cy - r_outer, cx + r_outer, cy + r_outer), fill=OCEAN_CARD, outline=TEAL, width=10 * s)

    # Subtle coastal wave arcs across lower third
    _draw_wave_arcs(draw, cx - 280 * s, cx + 280 * s, 745 * s, 18 * s, TEAL, 8 * s)
    _draw_wave_arcs(draw, cx - 220 * s, cx + 220 * s, 785 * s, 14 * s, TEAL_BRIGHT, 5 * s)

    # Minimalist 3-node open-source graph symbol (balanced spacing above numeral)
    _draw_node_icon(draw, cx, 326 * s, 92 * s, TEAL_BRIGHT, TEAL)

    # Bold clean wordmark (trademark-neutral "305 OPEN LAB")
    _draw_centered_text(draw, cx, 412 * s, "305", _load_font(196 * s, "bold"), SAND_LIGHT)
    _draw_centered_text(draw, cx, 616 * s, "OPEN LAB", _load_font(68 * s, "bold"), TEAL_BRIGHT)

    # Clean bottom micro-tag
    f_m = _load_font(26 * s, "mono")
    _draw_centered_text(draw, cx, 828 * s, "MIAMI  •  OPEN SOURCE", f_m, (166, 198, 202))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").resize((1080, 1080), Image.Resampling.LANCZOS).save(out_path, quality=95)


# ---------------------------------------------------------------------------
# LOGO 3 — Ivory Blueprint Sunrise ("305 LOCAL" — ultra-minimalist emblem)
# ---------------------------------------------------------------------------
def render_logo_03(out_path: Path) -> None:
    s = 2
    w = h = 1080 * s
    img = Image.new("RGBA", (w, h), (*IVORY_BG, 255))
    draw = ImageDraw.Draw(img)
    _draw_blueprint_grid(draw, w, h, 72 * s)

    cx, cy = w // 2, h // 2
    # Crisp circular badge with warm terracotta sunrise arc
    r1 = 390 * s
    draw.ellipse((cx - r1, cy - r1, cx + r1, cy + r1), fill=WARM_WHITE, outline=CHARCOAL, width=10 * s)

    # Top sunrise semicircle in peach + coral ring arc with crisp breathing gap
    r_sun = 186 * s
    draw.pieslice((cx - r_sun, 236 * s, cx + r_sun, 236 * s + r_sun * 2), start=180, end=360, fill=PEACH)
    draw.arc((cx - 244 * s, 178 * s, cx + 244 * s, 178 * s + 488 * s), start=205, end=335, fill=TERRACOTTA, width=10 * s)

    # Horizontal hairline horizon
    draw.line((cx - 290 * s, 422 * s, cx + 290 * s, 422 * s), fill=CHARCOAL, width=8 * s)

    # Clean geometric numeral + trademark-neutral subtitle
    _draw_centered_text(draw, cx, 434 * s, "305", _load_font(200 * s, "bold"), CHARCOAL)
    _draw_centered_text(draw, cx, 660 * s, "LOCAL LAB", _load_font(56 * s, "bold"), TERRACOTTA)
    _draw_centered_text(draw, cx, 742 * s, "EN  •  ES  •  KREYÒL", _load_font(28 * s, "semibold"), INK_SUB)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").resize((1080, 1080), Image.Resampling.LANCZOS).save(out_path, quality=95)


# ---------------------------------------------------------------------------
# BANNER 1 — Editorial Sand & Obsidian (safe-zone 1546x423 centered in 2048x1152)
# ---------------------------------------------------------------------------
def render_banner_01(out_path: Path) -> None:
    w, h = 2048, 1152
    img = Image.new("RGBA", (w, h), (*SAND_BG, 255))
    _paste_shadow_box(img, (270, 376, w - 270, 776), 36, OBSIDIAN, blur=24, offset_y=12, shadow_alpha=68)
    draw = ImageDraw.Draw(img)

    _draw_centered_text(draw, w // 2, 418, "MIAMI BEACH  •  INDEPENDENT MIT OPEN-SOURCE GUIDE", _load_font(22, "bold"), TERRACOTTA)
    _draw_centered_text(draw, w // 2, 462, "305 Open AI Lab", _load_font(90, "bold"), WARM_WHITE)

    hl = "Simple Local AI Diagrams for Everyday People & Developers  •  EN • ES • Kreyòl"
    f_sub = _load_font(25, "semibold")
    hw = _text_width(draw, hl, f_sub) + 46
    hx0 = (w - hw) // 2
    draw.rounded_rectangle((hx0, 594, hx0 + hw, 644), radius=14, fill=PEACH)
    _draw_centered_text(draw, w // 2, 601, hl, f_sub, OBSIDIAN)

    _draw_centered_text(
        draw,
        w // 2,
        676,
        "pablodd1.github.io/305-open-ai  •  aidynamic.pro  •  @racepreview  •  buildingapp.us  •  305business.llc",
        _load_font(20, "regular"),
        (206, 200, 190),
    )
    _draw_centered_text(
        draw,
        w // 2,
        720,
        "Educational community project — not affiliated with third-party tool or model vendors.",
        _load_font(16, "regular"),
        (146, 140, 132),
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(out_path, quality=95)


# ---------------------------------------------------------------------------
# BANNER 2 — Coastal Ocean Night ("305 Open Lab" — trademark-neutral)
# ---------------------------------------------------------------------------
def render_banner_02(out_path: Path) -> None:
    w, h = 2048, 1152
    img = Image.new("RGBA", (w, h), (*OCEAN_DARK, 255))
    draw = ImageDraw.Draw(img)

    # Full-width coastal horizon wave accents
    _draw_wave_arcs(draw, 0, w, 860, 28, (22, 62, 76), 6)
    _draw_wave_arcs(draw, 0, w, 910, 20, TEAL, 4)
    _draw_wave_arcs(draw, 0, w, 260, 18, (22, 62, 76), 4)

    # Safe-area card frame (1546x423 centered: x=251..1797, y=365..788)
    draw.rounded_rectangle((285, 384, w - 285, 768), radius=34, fill=OCEAN_CARD, outline=TEAL, width=4)

    # Left geometric 3-node open-source mark
    _draw_node_icon(draw, 455, 576, 96, TEAL_BRIGHT, TEAL)

    # Text block centered cleanly right of icon inside safe area
    left_x = 615
    draw.text((left_x, 426), "MIAMI BEACH  •  TRILINGUAL OPEN-SOURCE LAB", font=_load_font(22, "bold"), fill=CORAL_SOFT)
    draw.text((left_x, 466), "305 Open Lab", font=_load_font(86, "bold"), fill=SAND_LIGHT)
    draw.text(
        (left_x, 584),
        "Open Diagrams  •  Local-First AI Tools  •  GitHub, SourceForge & Codeberg",
        font=_load_font(25, "semibold"),
        fill=TEAL_BRIGHT,
    )

    # 3 language pill tags
    px = left_x
    for code, col in (("ENGLISH", SAND_LIGHT), ("ESPAÑOL", GOLD), ("KREYÒL", TEAL_BRIGHT)):
        pw = _text_width(draw, code, _load_font(18, "bold")) + 34
        draw.rounded_rectangle((px, 642, px + pw, 678), radius=16, fill=col)
        _draw_centered_text(draw, px + pw // 2, 648, code, _load_font(18, "bold"), OCEAN_DARK)
        px += pw + 16

    draw.text(
        (left_x, 704),
        "github.com/Pablodd1/305-open-ai  •  @racepreview  •  @aidynamicspro  •  @building.innovation",
        font=_load_font(19, "regular"),
        fill=(182, 206, 210),
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(out_path, quality=95)


# ---------------------------------------------------------------------------
# BANNER 3 — Ivory Architectural Blueprint ("305 Local Lab" — trademark-neutral)
# ---------------------------------------------------------------------------
def render_banner_03(out_path: Path) -> None:
    w, h = 2048, 1152
    img = Image.new("RGBA", (w, h), (*IVORY_BG, 255))
    draw = ImageDraw.Draw(img)
    _draw_blueprint_grid(draw, w, h, 48)

    # Outer architectural safe-zone frame
    draw.rounded_rectangle((280, 382, w - 280, 770), radius=30, fill=WARM_WHITE, outline=CHARCOAL, width=5)

    # Accent sunrise corner bar
    draw.rounded_rectangle((318, 418, 332, 734), radius=7, fill=TERRACOTTA)

    # Left typography stack
    tx = 376
    draw.text((tx, 424), "MIAMI BEACH (305)  •  INDEPENDENT EDUCATIONAL PROJECT", font=_load_font(21, "bold"), fill=TERRACOTTA)
    draw.text((tx, 464), "305 Local Lab", font=_load_font(88, "bold"), fill=CHARCOAL)
    draw.text(
        (tx, 586),
        "Plain-language visual guides for everyday people & open-source builders.",
        font=_load_font(26, "regular"),
        fill=INK_SUB,
    )
    draw.text(
        (tx, 642),
        "MIT Templates  •  Local-First Workflows  •  3D Race & Building Previews",
        font=_load_font(23, "semibold"),
        fill=CHARCOAL,
    )
    draw.text(
        (tx, 700),
        "EN  •  ES  •  KREYÒL  |  pablodd1.github.io/305-open-ai  |  aidynamic.pro  |  @racepreview",
        font=_load_font(19, "mono"),
        fill=INK_SUB,
    )

    # Right minimalist rising bar chart icon (mirrors carousel cover motif)
    bx_start = w - 585
    base_y = 700
    heights = [70, 118, 168, 224]
    tones = [(210, 203, 190), (168, 160, 148), (82, 78, 72), TERRACOTTA]
    for i, (bh, tone) in enumerate(zip(heights, tones)):
        bx0 = bx_start + i * 56
        draw.rounded_rectangle((bx0, base_y - bh, bx0 + 40, base_y), radius=10, fill=tone)
    draw.line((bx_start - 14, base_y, bx_start + 224, base_y), fill=CHARCOAL, width=4)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(out_path, quality=95)


def render_all_brand_options(out_dir: Path | None = None) -> dict[str, str]:
    target = out_dir or (Path(__file__).resolve().parents[1] / "ready-to-post" / "brand-options")
    target.mkdir(parents=True, exist_ok=True)
    files = {
        "logo_01": target / "logo_01_editorial_305_open_ai.png",
        "logo_02": target / "logo_02_coastal_305_open_lab.png",
        "logo_03": target / "logo_03_blueprint_305_local_lab.png",
        "banner_01": target / "banner_01_editorial_305_open_ai.png",
        "banner_02": target / "banner_02_coastal_305_open_lab.png",
        "banner_03": target / "banner_03_blueprint_305_local_lab.png",
    }
    render_logo_01(files["logo_01"])
    render_logo_02(files["logo_02"])
    render_logo_03(files["logo_03"])
    render_banner_01(files["banner_01"])
    render_banner_02(files["banner_02"])
    render_banner_03(files["banner_03"])
    return {k: str(v) for k, v in files.items()}


if __name__ == "__main__":
    import json

    print(json.dumps(render_all_brand_options(), indent=2))
