"""MIT-licensed Minimalist Diagram Carousel (3:4) & Animated Explanation Reel (9:16) Studio.

Features the Miami Beach "305 Trilingual Ribbon" (English • Español • Kreyòl Ayisyen):
one unified visual diagram video/carousel with synced trilingual subtitles, 3 standalone
localized captions + 1 unified trilingual Miami caption (using 2026 5-hashtag SEO rules),
and time-synced EN/ES/HT .srt closed-caption tracks.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import subprocess
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from latin_audio import generate_dramatic_latin_pulse_wav, generate_mild_latin_bossa_wav
from voiceover import (
    DEFAULT_PITCH,
    DEFAULT_RATE,
    DEFAULT_VOICE,
    mix_voiceover_with_ducked_music,
    synthesize_voiceover_segments,
)

# Palette (Miami Sand + Editorial Charcoal + Sunset Terracotta + Coastal Teal)
BG_CREAM = (239, 236, 228)
INK_BLACK = (20, 20, 20)
INK_MUTED = (88, 84, 78)
PEACH_HIGHLIGHT = (247, 197, 168)
CARD_DARK = (22, 21, 19)
CARD_INNER = (33, 31, 28)
CARD_BORDER = (58, 54, 49)
PILL_WHITE = (252, 250, 245)
ACCENT_ORANGE = (224, 90, 43)
INK_ORANGE_AA = (181, 61, 21)  # 5.2:1 WCAG AA contrast on PILL_WHITE
ACCENT_GOLD = (233, 196, 106)
ACCENT_TEAL = (110, 198, 202)
INK_TEAL_DARK = (31, 106, 112)
TEXT_LIGHT = (245, 242, 235)
TEXT_DIM = (156, 150, 141)

CAROUSEL_W, CAROUSEL_H = 1080, 1440  # 3:4 tall Instagram carousel
REEL_W, REEL_H = 1080, 1920          # 9:16 vertical Reels & YouTube Shorts
SCALE = 2                            # 2x supersampling for crisp typography & curves

REEL_STAGES: list[tuple[int, bool, float]] = [
    (0, False, 4.5),  # Hook + trilingual intro (WCAG/SRT <= 20 CPS)
    (1, False, 4.5),  # Step 1
    (2, False, 4.5),  # Step 2
    (3, False, 4.5),  # Step 3
    (4, False, 4.5),  # Step 4
    (4, True, 4.8),   # Trilingual Save/Comment CTA
]


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    clean = hex_color.lstrip("#")
    return (int(clean[0:2], 16), int(clean[2:4], 16), int(clean[4:6], 16))


def _load_font(size: int, weight: str = "regular") -> ImageFont.FreeTypeFont:
    candidates = {
        "bold": ["C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"],
        "semibold": ["C:/Windows/Fonts/seguisb.ttf", "C:/Windows/Fonts/segoeuib.ttf"],
        "mono": ["C:/Windows/Fonts/CascadiaMono.ttf", "C:/Windows/Fonts/consolab.ttf"],
        "regular": ["C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"],
    }.get(weight, ["C:/Windows/Fonts/segoeui.ttf"])
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def _text_width(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont) -> int:
    bbox = draw.textbbox((0, 0), text, font=font)
    return int(bbox[2] - bbox[0])


def _fit_font(
    draw: ImageDraw.ImageDraw,
    text: str,
    base_size: int,
    weight: str,
    max_width: int,
    min_size: int = 16,
) -> ImageFont.FreeTypeFont:
    """Return the largest font <= base_size whose rendered width fits within max_width."""
    size = base_size
    min_scaled = min_size * SCALE
    step = max(2, 2 * SCALE)
    font = _load_font(size, weight)
    while size > min_scaled and _text_width(draw, text, font) > max_width:
        size = max(min_scaled, size - step)
        font = _load_font(size, weight)
    return font


def _draw_centered_text(
    draw: ImageDraw.ImageDraw,
    cx: int,
    y: int,
    text: str,
    font: ImageFont.FreeTypeFont,
    fill: tuple[int, int, int],
) -> int:
    bbox = draw.textbbox((0, 0), text, font=font)
    w = bbox[2] - bbox[0]
    h = bbox[3] - bbox[1]
    draw.text((cx - w // 2, y), text, font=font, fill=fill)
    return int(y + h)


def _wrap_lines(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont,
    max_width: int,
) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        trial = f"{current} {word}".strip()
        if _text_width(draw, trial, font) <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def _paste_shadow_box(
    canvas: Image.Image,
    rect: tuple[int, int, int, int],
    radius: int,
    fill: tuple[int, int, int],
    blur: int = 24,
    offset_y: int = 14,
    shadow_alpha: int = 52,
) -> None:
    x0, y0, x1, y1 = rect
    pad = blur * 3
    layer = Image.new("RGBA", (x1 - x0 + pad * 2, y1 - y0 + pad * 2), (0, 0, 0, 0))
    ldraw = ImageDraw.Draw(layer)
    ldraw.rounded_rectangle(
        (pad, pad + offset_y, pad + (x1 - x0), pad + offset_y + (y1 - y0)),
        radius=radius,
        fill=(0, 0, 0, shadow_alpha),
    )
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    ldraw = ImageDraw.Draw(layer)
    ldraw.rounded_rectangle(
        (pad, pad, pad + (x1 - x0), pad + (y1 - y0)),
        radius=radius,
        fill=(*fill, 255),
    )
    canvas.alpha_composite(layer, (x0 - pad, y0 - pad))


def _draw_sparkle(draw: ImageDraw.ImageDraw, cx: int, cy: int, r: int, color: tuple[int, int, int]) -> None:
    pts = [
        (cx, cy - r),
        (cx + r // 4, cy - r // 4),
        (cx + r, cy),
        (cx + r // 4, cy + r // 4),
        (cx, cy + r),
        (cx - r // 4, cy + r // 4),
        (cx - r, cy),
        (cx - r // 4, cy - r // 4),
    ]
    draw.polygon(pts, fill=color)


def _draw_star5(draw: ImageDraw.ImageDraw, cx: int, cy: int, outer_r: int, color: tuple[int, int, int]) -> None:
    inner_r = outer_r * 0.42
    pts: list[tuple[float, float]] = []
    for i in range(10):
        ang = -math.pi / 2 + i * (math.pi / 5)
        rad = outer_r if i % 2 == 0 else inner_r
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    draw.polygon(pts, fill=color)


def _draw_checkmark(
    draw: ImageDraw.ImageDraw,
    cx: int,
    cy: int,
    size: int,
    color: tuple[int, int, int],
    width: int,
) -> None:
    p1 = (cx - int(size * 0.48), cy + int(size * 0.04))
    p2 = (cx - int(size * 0.12), cy + int(size * 0.40))
    p3 = (cx + int(size * 0.52), cy - int(size * 0.36))
    draw.line([p1, p2, p3], fill=color, width=width, joint="curve")


def _draw_footer_dots(
    draw: ImageDraw.ImageDraw,
    w: int,
    h: int,
    current_idx: int,
    total_slides: int,
) -> None:
    dot_r = 7 * SCALE
    gap = 22 * SCALE
    total_w = (total_slides - 1) * gap
    start_x = (w - total_w) // 2
    y = h - 72 * SCALE
    for i in range(total_slides):
        cx = start_x + i * gap
        if i <= current_idx:
            draw.ellipse((cx - dot_r, y - dot_r, cx + dot_r, y + dot_r), fill=INK_BLACK)
        else:
            draw.ellipse(
                (cx - dot_r, y - dot_r, cx + dot_r, y + dot_r),
                outline=(150, 145, 136),
                width=2 * SCALE,
            )
    if current_idx < total_slides - 1:
        acx, acy, ar = w - 84 * SCALE, y, 26 * SCALE
        draw.ellipse((acx - ar, acy - ar, acx + ar, acy + ar), outline=INK_BLACK, width=3 * SCALE)
        draw.line((acx - 10 * SCALE, acy, acx + 10 * SCALE, acy), fill=INK_BLACK, width=3 * SCALE)
        draw.line((acx + 3 * SCALE, acy - 8 * SCALE, acx + 11 * SCALE, acy), fill=INK_BLACK, width=3 * SCALE)
        draw.line((acx + 3 * SCALE, acy + 8 * SCALE, acx + 11 * SCALE, acy), fill=INK_BLACK, width=3 * SCALE)


def _draw_cursor_tag(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    label: str,
    rgb: tuple[int, int, int],
    font: ImageFont.FreeTypeFont,
) -> None:
    ptr = [(x, y), (x + 18 * SCALE, y + 7 * SCALE), (x + 7 * SCALE, y + 18 * SCALE)]
    draw.polygon(ptr, fill=rgb)
    tw = _text_width(draw, label, font)
    px0, py0 = x + 14 * SCALE, y + 12 * SCALE
    px1, py1 = px0 + tw + 28 * SCALE, py0 + 38 * SCALE
    draw.rounded_rectangle((px0, py0, px1, py1), radius=18 * SCALE, fill=rgb)
    draw.text((px0 + 14 * SCALE, py0 + 6 * SCALE), label, font=font, fill=INK_BLACK)


def render_cover_slide(topic: dict, total_slides: int) -> Image.Image:
    w, h = CAROUSEL_W * SCALE, CAROUSEL_H * SCALE
    img = Image.new("RGBA", (w, h), (*BG_CREAM, 255))
    draw = ImageDraw.Draw(img)
    _draw_sparkle(draw, w - 135 * SCALE, h - 190 * SCALE, 44 * SCALE, (224, 219, 208))

    f_kicker = _load_font(19 * SCALE, "bold")
    f_title = _load_font(66 * SCALE, "bold")
    f_sub = _load_font(33 * SCALE, "regular")
    f_sub_b = _load_font(33 * SCALE, "bold")
    f_tri = _load_font(19 * SCALE, "semibold")
    f_badge = _load_font(22 * SCALE, "bold")
    f_num = _load_font(22 * SCALE, "semibold")

    brand = topic["brand_tag"]
    bw = _text_width(draw, brand, f_kicker) + 46 * SCALE
    bx0 = (w - bw) // 2
    draw.rounded_rectangle((bx0, 74 * SCALE, bx0 + bw, 118 * SCALE), radius=22 * SCALE, fill=PILL_WHITE, outline=(214, 208, 198), width=2 * SCALE)
    _draw_centered_text(draw, w // 2, 83 * SCALE, brand, f_kicker, ACCENT_ORANGE)

    _paste_shadow_box(img, (w // 2 - 46 * SCALE, 146 * SCALE, w // 2 + 46 * SCALE, 238 * SCALE), 23 * SCALE, CARD_DARK)
    draw = ImageDraw.Draw(img)
    _draw_centered_text(draw, w // 2, 170 * SCALE, "</>", _load_font(35 * SCALE, "mono"), TEXT_LIGHT)

    cover = topic["cover"]
    f_title_fit = _fit_font(draw, cover["title_line_1"], 66 * SCALE, "bold", 940 * SCALE)
    f_sub_fit = _fit_font(draw, cover["subtitle_line_1"], 33 * SCALE, "regular", 940 * SCALE)
    f_sub_b_fit = _fit_font(draw, cover["subtitle_highlight"], 33 * SCALE, "bold", 900 * SCALE)
    _draw_centered_text(draw, w // 2, 262 * SCALE, cover["title_line_1"], f_title_fit, INK_BLACK)
    _draw_centered_text(draw, w // 2, 356 * SCALE, cover["subtitle_line_1"], f_sub_fit, INK_MUTED)

    hl_text = cover["subtitle_highlight"]
    hl_w = _text_width(draw, hl_text, f_sub_b_fit)
    hx0 = (w - hl_w) // 2 - 16 * SCALE
    draw.rounded_rectangle((hx0, 406 * SCALE, hx0 + hl_w + 32 * SCALE, 456 * SCALE), radius=12 * SCALE, fill=PEACH_HIGHLIGHT)
    _draw_centered_text(draw, w // 2, 406 * SCALE, hl_text, f_sub_b_fit, INK_BLACK)

    # 305 Trilingual ES + HT micro-ribbon on Cover
    tri_tag = cover.get("trilingual_tag", "")
    if tri_tag:
        f_tri_fit = _fit_font(draw, tri_tag, 19 * SCALE, "semibold", 878 * SCALE, min_size=13)
        tw = min(920 * SCALE, _text_width(draw, tri_tag, f_tri_fit) + 42 * SCALE)
        tx0 = (w - tw) // 2
        draw.rounded_rectangle((tx0, 476 * SCALE, tx0 + tw, 518 * SCALE), radius=18 * SCALE, fill=PILL_WHITE, outline=(215, 209, 198), width=2 * SCALE)
        _draw_centered_text(draw, w // 2, 484 * SCALE, tri_tag, f_tri_fit, INK_TEAL_DARK)

    bars = cover["bars"]
    n = len(bars)
    chart_left, chart_right = 110 * SCALE, w - 110 * SCALE
    base_y = 1185 * SCALE
    max_bar_h = 480 * SCALE
    slot_w = (chart_right - chart_left) // n
    bar_w = int(slot_w * 0.68)

    bar_tones = [
        (211, 203, 190),
        (190, 180, 166),
        (158, 147, 134),
        (114, 105, 95),
        (68, 63, 58),
        ACCENT_ORANGE,
    ]

    for idx, bar in enumerate(bars):
        cx = chart_left + idx * slot_w + slot_w // 2
        bh = int(max_bar_h * (bar["score"] / 100.0))
        bx0, bx1 = cx - bar_w // 2, cx + bar_w // 2
        by0 = base_y - bh
        tone = bar_tones[min(idx, len(bar_tones) - 1)]
        draw.rounded_rectangle((bx0, by0, bx1, base_y), radius=18 * SCALE, fill=tone)

        icon_s = 72 * SCALE
        iy0 = by0 - icon_s - 18 * SCALE
        _paste_shadow_box(img, (cx - icon_s // 2, iy0, cx + icon_s // 2, iy0 + icon_s), 18 * SCALE, CARD_DARK, blur=12, offset_y=8)
        draw = ImageDraw.Draw(img)
        _draw_centered_text(draw, cx, iy0 + 19 * SCALE, bar["short"], f_badge, TEXT_LIGHT)
        _draw_centered_text(draw, cx, base_y + 16 * SCALE, str(bar["rank"]), f_num, INK_BLACK)
        _draw_centered_text(draw, cx, base_y + 50 * SCALE, bar["label"], _load_font(17 * SCALE, "regular"), INK_MUTED)

    draw.line((chart_left - 16 * SCALE, base_y, chart_right + 16 * SCALE, base_y), fill=INK_BLACK, width=3 * SCALE)
    _draw_footer_dots(draw, w, h, 0, total_slides)
    return img.convert("RGB").resize((CAROUSEL_W, CAROUSEL_H), Image.Resampling.LANCZOS)


def render_item_slide(topic: dict, item: dict, slide_idx: int, total_slides: int) -> Image.Image:
    w, h = CAROUSEL_W * SCALE, CAROUSEL_H * SCALE
    img = Image.new("RGBA", (w, h), (*BG_CREAM, 255))
    draw = ImageDraw.Draw(img)
    _draw_sparkle(draw, w - 120 * SCALE, h - 170 * SCALE, 40 * SCALE, (224, 219, 208))

    f_icon = _load_font(36 * SCALE, "bold")
    f_title = _load_font(56 * SCALE, "bold")
    f_pill = _load_font(20 * SCALE, "bold")
    f_sub = _load_font(26 * SCALE, "regular")
    f_tri = _load_font(18 * SCALE, "semibold")
    f_win_brand = _load_font(22 * SCALE, "bold")
    f_win_small = _load_font(17 * SCALE, "regular")
    f_center_h = _load_font(27 * SCALE, "bold")
    f_metric_v = _load_font(29 * SCALE, "bold")
    f_metric_l = _load_font(17 * SCALE, "regular")
    f_mono = _load_font(19 * SCALE, "mono")
    f_cursor = _load_font(18 * SCALE, "bold")

    _paste_shadow_box(img, (w // 2 - 50 * SCALE, 56 * SCALE, w // 2 + 50 * SCALE, 156 * SCALE), 24 * SCALE, CARD_DARK)
    draw = ImageDraw.Draw(img)
    _draw_centered_text(draw, w // 2, 82 * SCALE, item["icon_letters"], f_icon, TEXT_LIGHT)

    f_title_fit = _fit_font(draw, item["name"], 56 * SCALE, "bold", 940 * SCALE)
    _draw_centered_text(draw, w // 2, 172 * SCALE, item["name"], f_title_fit, INK_BLACK)

    badge_txt = item["badge"]
    tw = _text_width(draw, badge_txt, f_pill)
    pw = tw + 80 * SCALE
    px0 = (w - pw) // 2
    draw.rounded_rectangle((px0, 254 * SCALE, px0 + pw, 300 * SCALE), radius=23 * SCALE, fill=PILL_WHITE, outline=(215, 209, 198), width=2 * SCALE)
    _draw_star5(draw, px0 + 28 * SCALE, 277 * SCALE, 10 * SCALE, (218, 155, 28))
    draw.text((px0 + 48 * SCALE, 263 * SCALE), badge_txt, font=f_pill, fill=INK_BLACK)

    sub_lines = _wrap_lines(draw, item["subtitle"], f_sub, 880 * SCALE)
    sy = 316 * SCALE
    for line in sub_lines[:2]:
        _draw_centered_text(draw, w // 2, sy, line, f_sub, INK_MUTED)
        sy += 35 * SCALE

    # Sleek 2-line Miami Trilingual Ribbon (Español + Kreyòl) above the dark architecture card
    if item.get("sub_es") or item.get("sub_ht"):
        rx0, ry0, rx1, ry1 = 92 * SCALE, 398 * SCALE, w - 92 * SCALE, 474 * SCALE
        draw.rounded_rectangle((rx0, ry0, rx1, ry1), radius=16 * SCALE, fill=PILL_WHITE, outline=(216, 210, 199), width=2 * SCALE)
        if item.get("sub_es"):
            _draw_centered_text(draw, w // 2, ry0 + 10 * SCALE, item["sub_es"], f_tri, INK_ORANGE_AA)
        if item.get("sub_ht"):
            _draw_centered_text(draw, w // 2, ry0 + 40 * SCALE, item["sub_ht"], f_tri, INK_TEAL_DARK)

    # Dark-mode architecture window card
    cx0, cy0, cx1, cy1 = 84 * SCALE, 496 * SCALE, w - 84 * SCALE, 1284 * SCALE
    _paste_shadow_box(img, (cx0, cy0, cx1, cy1), 32 * SCALE, CARD_DARK, blur=28, offset_y=18, shadow_alpha=68)
    draw = ImageDraw.Draw(img)

    draw.text((cx0 + 36 * SCALE, cy0 + 26 * SCALE), f"#{item['rank']}  {item['name']}", font=f_win_brand, fill=TEXT_LIGHT)
    status_w = _text_width(draw, item["window_status"], f_win_small)
    draw.text((cx1 - 36 * SCALE - status_w, cy0 + 31 * SCALE), item["window_status"], font=f_win_small, fill=TEXT_DIM)

    steps = item["pipeline"]
    n_steps = len(steps)
    sx_left, sx_right = cx0 + 74 * SCALE, cx1 - 74 * SCALE
    step_y = cy0 + 114 * SCALE
    step_gap = (sx_right - sx_left) // max(1, n_steps - 1)
    active_idx = item["active_index"]

    for i in range(n_steps - 1):
        x_a = sx_left + i * step_gap
        x_b = sx_left + (i + 1) * step_gap
        line_col = ACCENT_ORANGE if i < active_idx else CARD_BORDER
        draw.line((x_a, step_y, x_b, step_y), fill=line_col, width=4 * SCALE)

    for i, label in enumerate(steps):
        nx = sx_left + i * step_gap
        nr = 18 * SCALE
        if i < active_idx:
            draw.ellipse((nx - nr, step_y - nr, nx + nr, step_y + nr), fill=ACCENT_ORANGE)
            _draw_checkmark(draw, nx, step_y, 14 * SCALE, INK_BLACK, 3 * SCALE)
        elif i == active_idx:
            draw.ellipse((nx - nr, step_y - nr, nx + nr, step_y + nr), fill=CARD_DARK, outline=ACCENT_ORANGE, width=4 * SCALE)
            draw.ellipse((nx - 7 * SCALE, step_y - 7 * SCALE, nx + 7 * SCALE, step_y + 7 * SCALE), fill=ACCENT_ORANGE)
        else:
            draw.ellipse((nx - nr, step_y - nr, nx + nr, step_y + nr), fill=CARD_INNER, outline=CARD_BORDER, width=3 * SCALE)
        _draw_centered_text(draw, nx, step_y + 25 * SCALE, label, f_win_small, TEXT_LIGHT if i <= active_idx else TEXT_DIM)

    bx0, by0, bx1, by1 = cx0 + 70 * SCALE, cy0 + 206 * SCALE, cx1 - 70 * SCALE, cy0 + 516 * SCALE
    draw.rounded_rectangle((bx0, by0, bx1, by1), radius=22 * SCALE, fill=CARD_INNER, outline=ACCENT_ORANGE, width=3 * SCALE)
    _draw_centered_text(draw, w // 2, by0 + 32 * SCALE, item["center_headline"], f_center_h, TEXT_LIGHT)

    metrics = item["center_metrics"]
    mw = (bx1 - bx0 - 96 * SCALE) // 3
    for m_idx, metric in enumerate(metrics):
        mx0 = bx0 + 24 * SCALE + m_idx * (mw + 24 * SCALE)
        my0, my1 = by0 + 104 * SCALE, by1 - 34 * SCALE
        draw.rounded_rectangle((mx0, my0, mx0 + mw, my1), radius=16 * SCALE, fill=CARD_DARK, outline=CARD_BORDER, width=2 * SCALE)
        _draw_centered_text(draw, mx0 + mw // 2, my0 + 28 * SCALE, metric["value"], f_metric_v, ACCENT_GOLD if m_idx == 0 else TEXT_LIGHT)
        _draw_centered_text(draw, mx0 + mw // 2, my0 + 82 * SCALE, metric["label"], f_metric_l, TEXT_DIM)

    ty0 = cy0 + 566 * SCALE
    draw.rounded_rectangle((cx0 + 44 * SCALE, ty0, cx1 - 44 * SCALE, ty0 + 82 * SCALE), radius=16 * SCALE, fill=CARD_INNER, outline=CARD_BORDER, width=2 * SCALE)
    draw.text((cx0 + 68 * SCALE, ty0 + 26 * SCALE), item["everyday_path"], font=f_win_small, fill=TEXT_LIGHT)

    dy0 = ty0 + 102 * SCALE
    draw.rounded_rectangle((cx0 + 44 * SCALE, dy0, cx1 - 44 * SCALE, dy0 + 82 * SCALE), radius=16 * SCALE, fill=(15, 15, 14), outline=CARD_BORDER, width=2 * SCALE)
    draw.text((cx0 + 68 * SCALE, dy0 + 26 * SCALE), f"$ {item['dev_path']}", font=f_mono, fill=ACCENT_GOLD)

    cursor_coords = {
        "top_left": (bx0 - 38 * SCALE, by0 - 20 * SCALE),
        "top_right": (bx1 - 150 * SCALE, by0 - 22 * SCALE),
        "bottom_right": (bx1 - 160 * SCALE, by1 - 16 * SCALE),
        "bottom_left": (bx0 - 24 * SCALE, by1 - 16 * SCALE),
    }
    for cur in item["cursors"]:
        px, py = cursor_coords.get(cur["pos"], (bx0, by0))
        _draw_cursor_tag(draw, px, py, cur["label"], _hex_to_rgb(cur["color"]), f_cursor)

    _draw_footer_dots(draw, w, h, slide_idx, total_slides)
    return img.convert("RGB").resize((CAROUSEL_W, CAROUSEL_H), Image.Resampling.LANCZOS)


def render_cta_slide(topic: dict, total_slides: int) -> Image.Image:
    w, h = CAROUSEL_W * SCALE, CAROUSEL_H * SCALE
    img = Image.new("RGBA", (w, h), (*BG_CREAM, 255))
    draw = ImageDraw.Draw(img)

    cta = topic["cta_slide"]
    kw = cta["keyword"]
    f_kicker = _load_font(19 * SCALE, "bold")
    f_title = _load_font(58 * SCALE, "bold")
    f_sub = _load_font(28 * SCALE, "regular")
    f_card_h = _load_font(31 * SCALE, "bold")
    f_small = _load_font(20 * SCALE, "regular")

    _draw_centered_text(draw, w // 2, 95 * SCALE, topic["brand_tag"], f_kicker, ACCENT_ORANGE)
    f_cta_title_fit = _fit_font(draw, cta["title"], 58 * SCALE, "bold", 940 * SCALE)
    _draw_centered_text(draw, w // 2, 155 * SCALE, cta["title"], f_cta_title_fit, INK_BLACK)

    hl = cta["highlight"]
    f_cta_hl_fit = _fit_font(draw, hl, 32 * SCALE, "bold", 900 * SCALE)
    hw = _text_width(draw, hl, f_cta_hl_fit)
    hx0 = (w - hw) // 2 - 18 * SCALE
    draw.rounded_rectangle((hx0, 248 * SCALE, hx0 + hw + 36 * SCALE, 300 * SCALE), radius=14 * SCALE, fill=PEACH_HIGHLIGHT)
    _draw_centered_text(draw, w // 2, 250 * SCALE, hl, f_cta_hl_fit, INK_BLACK)

    for idx, line in enumerate(_wrap_lines(draw, cta["subtitle"], f_sub, 860 * SCALE)[:2]):
        _draw_centered_text(draw, w // 2, 326 * SCALE + idx * 38 * SCALE, line, f_sub, INK_MUTED)

    _paste_shadow_box(img, (86 * SCALE, 438 * SCALE, w - 86 * SCALE, 1254 * SCALE), 32 * SCALE, CARD_DARK)
    draw = ImageDraw.Draw(img)
    _draw_centered_text(draw, w // 2, 484 * SCALE, f'Comment • Comenta • Kòmante "{kw}"', f_card_h, TEXT_LIGHT)
    _draw_centered_text(draw, w // 2, 540 * SCALE, "github.com/Pablodd1/305-open-ai  •  SourceForge  •  Codeberg  •  xAI", f_small, ACCENT_GOLD)

    tri_ctas = [
        ("EN", PILL_WHITE, f'Save this guide & comment "{kw}" for every free MIT link.'),
        ("ES", ACCENT_GOLD, f'Guarda esta guía y comenta "{kw}" para todos los enlaces gratis.'),
        ("HT", ACCENT_TEAL, f'Anrejistre gid sa a epi kòmante "{kw}" pou tout lyen MIT gratis yo.'),
    ]
    ty = 612 * SCALE
    for code, col, sentence in tri_ctas:
        draw.rounded_rectangle((132 * SCALE, ty, w - 132 * SCALE, ty + 82 * SCALE), radius=18 * SCALE, fill=CARD_INNER, outline=CARD_BORDER, width=2 * SCALE)
        draw.rounded_rectangle((150 * SCALE, ty + 18 * SCALE, 214 * SCALE, ty + 64 * SCALE), radius=12 * SCALE, fill=col)
        _draw_centered_text(draw, 182 * SCALE, ty + 27 * SCALE, code, _load_font(20 * SCALE, "bold"), INK_BLACK)
        draw.text((234 * SCALE, ty + 26 * SCALE), sentence, font=_load_font(20 * SCALE, "semibold"), fill=TEXT_LIGHT)
        ty += 102 * SCALE

    draw.rounded_rectangle((132 * SCALE, 944 * SCALE, w - 132 * SCALE, 1204 * SCALE), radius=20 * SCALE, fill=CARD_INNER, outline=ACCENT_ORANGE, width=2 * SCALE)
    _draw_centered_text(draw, w // 2, 966 * SCALE, "Miami Beach 305 AI, 3D & Race Reconnaissance Ecosystem", _load_font(21 * SCALE, "bold"), ACCENT_GOLD)
    ey = 1012 * SCALE
    for line in _wrap_lines(draw, cta["ventures_line"], f_small, 740 * SCALE)[:4]:
        _draw_centered_text(draw, w // 2, ey, line, f_small, TEXT_DIM)
        ey += 36 * SCALE

    _draw_footer_dots(draw, w, h, total_slides - 1, total_slides)
    return img.convert("RGB").resize((CAROUSEL_W, CAROUSEL_H), Image.Resampling.LANCZOS)


def _current_reel_subs(reel: dict, visible_steps: int, show_cta: bool) -> dict[str, str]:
    if show_cta:
        return reel["cta_subs"]
    if visible_steps <= 0:
        return reel["hook_subs"]
    return reel["steps"][min(visible_steps - 1, len(reel["steps"]) - 1)]["subs"]


def render_reel_keyframe(topic: dict, visible_steps: int, show_cta: bool) -> Image.Image:
    """Render a 1080x1920 (9:16) minimalist diagram keyframe with synced 305 Trilingual Subtitles."""
    w, h = REEL_W * SCALE, REEL_H * SCALE
    img = Image.new("RGBA", (w, h), (*BG_CREAM, 255))
    draw = ImageDraw.Draw(img)
    reel = topic["reel"]

    f_kicker = _load_font(20 * SCALE, "bold")
    f_title = _load_font(56 * SCALE, "bold")
    f_hl = _load_font(29 * SCALE, "bold")
    f_card_t = _load_font(30 * SCALE, "bold")
    f_step_n = _load_font(26 * SCALE, "bold")
    f_step_d = _load_font(21 * SCALE, "regular")
    f_tag = _load_font(17 * SCALE, "bold")
    f_cmd = _load_font(19 * SCALE, "mono")

    kw = _text_width(draw, reel["hook_kicker"], f_kicker) + 44 * SCALE
    kx0 = (w - kw) // 2
    draw.rounded_rectangle((kx0, 116 * SCALE, kx0 + kw, 160 * SCALE), radius=22 * SCALE, fill=PILL_WHITE, outline=(214, 208, 198), width=2 * SCALE)
    _draw_centered_text(draw, w // 2, 125 * SCALE, reel["hook_kicker"], f_kicker, ACCENT_ORANGE)

    f_reel_title_fit = _fit_font(draw, reel["hook_title"], 56 * SCALE, "bold", 940 * SCALE)
    _draw_centered_text(draw, w // 2, 178 * SCALE, reel["hook_title"], f_reel_title_fit, INK_BLACK)

    hl = reel["hook_highlight"]
    f_reel_hl_fit = _fit_font(draw, hl, 29 * SCALE, "bold", 900 * SCALE)
    hw = _text_width(draw, hl, f_reel_hl_fit)
    hx0 = (w - hw) // 2 - 18 * SCALE
    draw.rounded_rectangle((hx0, 264 * SCALE, hx0 + hw + 36 * SCALE, 314 * SCALE), radius=14 * SCALE, fill=PEACH_HIGHLIGHT)
    _draw_centered_text(draw, w // 2, 266 * SCALE, hl, f_reel_hl_fit, INK_BLACK)

    # Central dark minimalist diagram board
    cx0, cy0, cx1, cy1 = 72 * SCALE, 344 * SCALE, w - 72 * SCALE, 1430 * SCALE
    _paste_shadow_box(img, (cx0, cy0, cx1, cy1), 32 * SCALE, CARD_DARK, blur=24, offset_y=14, shadow_alpha=68)
    draw = ImageDraw.Draw(img)

    f_card_t_fit = _fit_font(draw, reel["card_title"], 30 * SCALE, "bold", 860 * SCALE)
    _draw_centered_text(draw, w // 2, cy0 + 28 * SCALE, reel["card_title"], f_card_t_fit, TEXT_LIGHT)
    f_badge_sub = _load_font(19 * SCALE, "semibold")
    rb_w = _text_width(draw, reel["card_badge"], f_badge_sub)
    rb_x = (w - (rb_w + 30 * SCALE)) // 2
    _draw_star5(draw, rb_x + 10 * SCALE, cy0 + 88 * SCALE, 9 * SCALE, ACCENT_GOLD)
    draw.text((rb_x + 28 * SCALE, cy0 + 74 * SCALE), reel["card_badge"], font=f_badge_sub, fill=ACCENT_GOLD)

    steps = reel["steps"]
    node_y0 = cy0 + 132 * SCALE
    row_h = 178 * SCALE
    for idx, st in enumerate(steps):
        ny = node_y0 + idx * row_h
        active = idx < visible_steps
        box_fill = CARD_INNER if active else (26, 25, 23)
        border_col = _hex_to_rgb(st["color"]) if active else CARD_BORDER

        if idx < len(steps) - 1:
            line_col = ACCENT_ORANGE if idx + 1 < visible_steps else CARD_BORDER
            draw.line((cx0 + 84 * SCALE, ny + 124 * SCALE, cx0 + 84 * SCALE, ny + row_h + 10 * SCALE), fill=line_col, width=5 * SCALE)

        draw.rounded_rectangle((cx0 + 40 * SCALE, ny, cx1 - 40 * SCALE, ny + 136 * SCALE), radius=20 * SCALE, fill=box_fill, outline=border_col, width=3 * SCALE)

        ccx, ccy, cr = cx0 + 84 * SCALE, ny + 68 * SCALE, 25 * SCALE
        draw.ellipse((ccx - cr, ccy - cr, ccx + cr, ccy + cr), fill=border_col if active else CARD_DARK, outline=border_col, width=3 * SCALE)
        if active:
            _draw_checkmark(draw, ccx, ccy, 18 * SCALE, INK_BLACK, 4 * SCALE)
        else:
            _draw_centered_text(draw, ccx, ccy - 15 * SCALE, st["step"], _load_font(21 * SCALE, "bold"), TEXT_DIM)

        draw.text((cx0 + 128 * SCALE, ny + 22 * SCALE), st["name"], font=f_step_n, fill=TEXT_LIGHT if active else TEXT_DIM)
        draw.text((cx0 + 128 * SCALE, ny + 72 * SCALE), st["detail"], font=f_step_d, fill=TEXT_LIGHT if active else (105, 100, 94))

        if active:
            _draw_cursor_tag(draw, cx1 - 238 * SCALE, ny - 14 * SCALE, st["tag"], _hex_to_rgb(st["color"]), f_tag)

    # Dual Everyday + Dev quick-start bar at bottom of dark diagram card
    by0 = cy1 - 208 * SCALE
    draw.rounded_rectangle((cx0 + 40 * SCALE, by0, cx1 - 40 * SCALE, by0 + 76 * SCALE), radius=15 * SCALE, fill=CARD_INNER, outline=CARD_BORDER, width=2 * SCALE)
    draw.text((cx0 + 58 * SCALE, by0 + 23 * SCALE), reel["everyday_cmd"], font=_load_font(19 * SCALE, "semibold"), fill=TEXT_LIGHT)

    dy0 = by0 + 92 * SCALE
    draw.rounded_rectangle((cx0 + 40 * SCALE, dy0, cx1 - 40 * SCALE, dy0 + 76 * SCALE), radius=15 * SCALE, fill=(14, 14, 13), outline=CARD_BORDER, width=2 * SCALE)
    draw.text((cx0 + 58 * SCALE, dy0 + 23 * SCALE), reel["dev_cmd"], font=f_cmd, fill=ACCENT_GOLD)

    # Synced 305 Trilingual Subtitle Card (EN • ES • HT) — Signature Miami Beach Differentiation
    subs = _current_reel_subs(reel, visible_steps, show_cta)
    sx0, sy0, sx1, sy1 = 72 * SCALE, 1462 * SCALE, w - 72 * SCALE, 1694 * SCALE
    border_sub = ACCENT_ORANGE if show_cta else CARD_BORDER
    _paste_shadow_box(img, (sx0, sy0, sx1, sy1), 26 * SCALE, CARD_DARK, blur=16, offset_y=10, shadow_alpha=55)
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((sx0, sy0, sx1, sy1), radius=26 * SCALE, outline=border_sub, width=3 * SCALE)

    rows = [
        ("EN", PILL_WHITE, TEXT_LIGHT, subs["en"]),
        ("ES", ACCENT_GOLD, ACCENT_GOLD, subs["es"]),
        ("HT", ACCENT_TEAL, ACCENT_TEAL, subs["ht"]),
    ]
    f_code = _load_font(17 * SCALE, "bold")
    f_sub_line = _load_font(20 * SCALE, "semibold")
    for r_i, (code, badge_col, txt_col, line_txt) in enumerate(rows):
        ry = sy0 + 22 * SCALE + r_i * 68 * SCALE
        draw.rounded_rectangle((sx0 + 26 * SCALE, ry, sx0 + 82 * SCALE, ry + 42 * SCALE), radius=11 * SCALE, fill=badge_col)
        _draw_centered_text(draw, sx0 + 54 * SCALE, ry + 8 * SCALE, code, f_code, INK_BLACK)
        draw.text((sx0 + 100 * SCALE, ry + 6 * SCALE), line_txt, font=f_sub_line, fill=txt_col)

    # Bottom safe-zone CTA or Venture Strip
    if show_cta:
        draw.rounded_rectangle((72 * SCALE, 1718 * SCALE, w - 72 * SCALE, 1796 * SCALE), radius=22 * SCALE, fill=ACCENT_ORANGE)
        _draw_centered_text(draw, w // 2, 1739 * SCALE, reel["cta_text"], _load_font(24 * SCALE, "bold"), PILL_WHITE)
    else:
        _draw_centered_text(
            draw,
            w // 2,
            1735 * SCALE,
            "@aidynamicspro • @racepreview • @building.innovation • @cedexx • @305business",
            _load_font(19 * SCALE, "semibold"),
            INK_MUTED,
        )

    return img.convert("RGB").resize((REEL_W, REEL_H), Image.Resampling.LANCZOS)


def _fmt_srt_time(seconds: float) -> str:
    ms_total = int(round(seconds * 1000))
    hrs = ms_total // 3_600_000
    rem = ms_total % 3_600_000
    mins = rem // 60_000
    rem %= 60_000
    secs = rem // 1000
    ms = rem % 1000
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{ms:03d}"


def write_trilingual_srt_files(
    topic: dict,
    out_dir: Path,
    stage_durations: list[float] | None = None,
) -> None:
    """Write time-synced subtitles_en.srt, subtitles_es.srt, and subtitles_ht.srt for accessible captions."""
    reel = topic["reel"]
    durations = stage_durations if stage_durations else [d for _, _, d in REEL_STAGES]
    for lang in ("en", "es", "ht"):
        entries: list[str] = []
        t_cursor = 0.0
        for idx, ((vis, cta, _), dur_s) in enumerate(zip(REEL_STAGES, durations), start=1):
            subs = _current_reel_subs(reel, vis, cta)
            t_end = t_cursor + dur_s
            entries.append(f"{idx}\n{_fmt_srt_time(t_cursor)} --> {_fmt_srt_time(t_end)}\n{subs[lang]}\n")
            t_cursor = t_end
        (out_dir / f"subtitles_{lang}.srt").write_text("\n".join(entries), encoding="utf-8")


def encode_animated_diagram_reel(
    topic: dict,
    out_dir: Path,
    fps: int = 30,
    with_voice: bool = True,
    voice: str = DEFAULT_VOICE,
    rate: str = DEFAULT_RATE,
    pitch: str = DEFAULT_PITCH,
) -> Path:
    """Render progressive cross-faded 9:16 diagram video + humanized voiceover + ducked Latin bossa."""
    keyframes = [render_reel_keyframe(topic, vis, cta) for vis, cta, _ in REEL_STAGES]
    base_durations = [d for _, _, d in REEL_STAGES]

    if with_voice:
        voice_dir = out_dir / "_voice_segments"
        voice_segs, stage_durations, voice_script = synthesize_voiceover_segments(
            topic,
            work_dir=voice_dir,
            voice=voice,
            rate=rate,
            pitch=pitch,
            fallback_durations=base_durations,
        )
        (out_dir / "voice_script_en.txt").write_text("\n".join(voice_script) + "\n", encoding="utf-8")
    else:
        voice_segs = []
        stage_durations = base_durations

    total_duration = sum(stage_durations)
    music_wav_path = out_dir / f"dramatic_latin_{topic['slug']}.wav"
    if with_voice:
        generate_dramatic_latin_pulse_wav(music_wav_path, duration_s=total_duration, bpm=96.0)
    else:
        generate_mild_latin_bossa_wav(music_wav_path, duration_s=total_duration, bpm=84.0)
    write_trilingual_srt_files(topic, out_dir, stage_durations=stage_durations)

    if with_voice:
        audio_track_path = out_dir / f"audio_mix_{topic['slug']}.wav"
        mix_voiceover_with_ducked_music(voice_segs, stage_durations, music_wav_path, audio_track_path)
    else:
        audio_track_path = music_wav_path

    mp4_path = out_dir / f"reel_{topic['slug']}.mp4"
    cmd = [
        "ffmpeg",
        "-y",
        "-nostats",
        "-loglevel",
        "error",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{REEL_W}x{REEL_H}",
        "-r",
        str(fps),
        "-i",
        "-",
        "-i",
        str(audio_track_path),
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "18",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-shortest",
        "-movflags",
        "+faststart",
        str(mp4_path),
    ]

    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None
    fade_frames = int(0.45 * fps)

    try:
        for idx, dur_s in enumerate(stage_durations):
            n_frames = int(round(dur_s * fps))
            curr_img = keyframes[idx]
            curr_bytes = curr_img.tobytes()
            prev_img = keyframes[idx - 1] if idx > 0 else None

            for f_i in range(n_frames):
                if prev_img is not None and f_i < fade_frames:
                    alpha = (f_i + 1) / float(fade_frames)
                    blended = Image.blend(prev_img, curr_img, alpha)
                    proc.stdin.write(blended.tobytes())
                else:
                    proc.stdin.write(curr_bytes)
    finally:
        proc.stdin.close()
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"FFmpeg exited with non-zero status {ret}")

    return mp4_path


def write_social_captions(topic: dict, out_dir: Path) -> None:
    """Write 3 standalone localized captions (EN, ES, HT) + 1 unified 305 Trilingual Miami caption."""
    caps = topic["captions"]
    kw = topic.get("keyword", topic["cta_slide"]["keyword"])

    ecosystem_block = """Miami Beach 305 AI, 3D & Race Reconnaissance Ecosystem (by @jasmelacosta):
• AI Systems: @aidynamicspro
• 3D Race Preview & Course Reconnaissance (RacePath3D): @racepreview • @apexstridelab • @miamiendurancetesting
• 3D Structural & Building AI: @building.innovation
• Healthcare & Clinical AI: @cedexx • @aiscribers • @medicalbillingmiami
• Hospitality & Miami Business: @hotelrateintel • @305business"""

    # 1. Standalone English, Spanish, and Haitian Creole captions (each strictly 5 researched hashtags)
    file_map = [
        ("en", "caption_01_english.txt"),
        ("es", "caption_02_espanol.txt"),
        ("ht", "caption_03_kreyol.txt"),
    ]
    for lang_key, filename in file_map:
        c = caps[lang_key]
        tags_5 = " ".join(c["hashtags"][:5])
        single_text = f"""🌴 {c['hook']}

{c['body']}

👇 {c['cta']} 📌

{ecosystem_block}

{tags_5}
"""
        (out_dir / filename).write_text(single_text.strip() + "\n", encoding="utf-8")

    # 2. Recommended Unified 305 Trilingual Miami Caption (1 video -> 3 Miami communities -> 5 optimal tags)
    tri_tags_5 = "#MiamiTech #OpenSourceAI #InteligenciaArtificial #Teknoloji #MiamiBeach"
    unified_ig = f"""🌴 [EN] {caps['en']['hook']}
{caps['en']['body']}

🌎 [ES] {caps['es']['hook']}
{caps['es']['body']}

🇭🇹 [KREYÒL] {caps['ht']['hook']}
{caps['ht']['body']}

👇 Comment / Comenta / Kòmante "{kw}" — Free MIT Starter Pack in @305openai bio (github.com/Pablodd1/305-open-ai) 📌

{ecosystem_block}

{tri_tags_5}
"""
    (out_dir / "caption_trilingual_305.txt").write_text(unified_ig.strip() + "\n", encoding="utf-8")
    (out_dir / "caption_instagram.txt").write_text(unified_ig.strip() + "\n", encoding="utf-8")

    # 3. Safe New-Channel YouTube Trilingual Description (1 single trusted GitHub hub URL + @YouTubeHandles)
    yt_caption = f"""{caps['en']['hook']} | ESPAÑOL & KREYÒL 🌴

[EN] {caps['en']['body']}
[ES] {caps['es']['hook']} {caps['es']['cta']}
[HT] {caps['ht']['hook']} {caps['ht']['cta']}

📦 Free MIT Open-Source Hub & All Project Links (305 Open AI):
https://github.com/Pablodd1/305-open-ai

🌴 Miami Beach AI, 3D & Race Reconnaissance Ecosystem (by Jasmel Acosta | @jasmelacosta3420):
• RacePath3D (3D Race Preview & Course Recon): @Cuasarx2 | IG @racepreview & @apexstridelab
• Healthcare & Operations AI: @Cedexx-bettercare | @MiamiBeachMB | IG @aiscribers
• AI Systems, 3D Structural AI & Miami Business: IG @aidynamicspro • @building.innovation • @hotelrateintel • @305business

{tri_tags_5}
"""
    (out_dir / "caption_youtube.txt").write_text(yt_caption.strip() + "\n", encoding="utf-8")


def build_topic_pack(
    topic_path: Path,
    out_dir: Path,
    with_voice: bool = True,
    voice: str = DEFAULT_VOICE,
) -> dict[str, str]:
    topic = json.loads(topic_path.read_text(encoding="utf-8"))
    carousel_dir = out_dir / "carousel"
    carousel_dir.mkdir(parents=True, exist_ok=True)

    items = topic["items"]
    total_slides = len(items) + 2

    cover_path = carousel_dir / "slide_01_cover.png"
    render_cover_slide(topic, total_slides).save(cover_path, quality=95)

    for idx, item in enumerate(items, start=1):
        slide_path = carousel_dir / f"slide_{idx + 1:02d}_{topic['slug']}_{idx}.png"
        render_item_slide(topic, item, idx, total_slides).save(slide_path, quality=95)

    cta_path = carousel_dir / f"slide_{total_slides:02d}_cta.png"
    render_cta_slide(topic, total_slides).save(cta_path, quality=95)

    mp4_path = encode_animated_diagram_reel(topic, out_dir, with_voice=with_voice, voice=voice)
    write_social_captions(topic, out_dir)
    return {
        "carousel_dir": str(carousel_dir),
        "cover_slide": str(cover_path),
        "reel_mp4": str(mp4_path),
        "voice_enabled": str(with_voice),
        "voice_name": voice if with_voice else "none",
        "trilingual_caption": str(out_dir / "caption_trilingual_305.txt"),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Render 3:4 trilingual carousels & 9:16 voiced Latin-chill diagram reels.")
    parser.add_argument("--topic", type=Path, required=True, help="Path to topic JSON file.")
    parser.add_argument("--out", type=Path, required=True, help="Output folder for rendered assets.")
    parser.add_argument("--no-voice", action="store_true", help="Render pure instrumental mild Latin bossa audio.")
    parser.add_argument("--voice", default=DEFAULT_VOICE, help="Neural voice name for edge-tts narration.")
    args = parser.parse_args()
    summary = build_topic_pack(args.topic, args.out, with_voice=not args.no_voice, voice=args.voice)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
