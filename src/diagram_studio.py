"""MIT-licensed Minimalist Diagram Carousel (3:4) & Animated Explanation Reel (9:16) Studio.

Inspired by top-performing editorial developer carousels (warm cream paper #EFECE4,
crisp ink #141414, dark-mode pipeline architecture cards #161513, floating agent cursors),
localized for Miami Beach (305) and accessible to both everyday users and developers.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from latin_audio import generate_mild_latin_bossa_wav

# Palette (Miami Sand + Editorial Charcoal + Sunset Terracotta)
BG_CREAM = (239, 236, 228)
INK_BLACK = (20, 20, 20)
INK_MUTED = (88, 84, 78)
PEACH_HIGHLIGHT = (247, 197, 168)
CARD_DARK = (22, 21, 19)
CARD_INNER = (33, 31, 28)
CARD_BORDER = (58, 54, 49)
PILL_WHITE = (252, 250, 245)
ACCENT_ORANGE = (224, 90, 43)
ACCENT_GOLD = (233, 196, 106)
TEXT_LIGHT = (245, 242, 235)
TEXT_DIM = (156, 150, 141)

CAROUSEL_W, CAROUSEL_H = 1080, 1440  # 3:4 tall Instagram carousel
REEL_W, REEL_H = 1080, 1920          # 9:16 vertical Reels & YouTube Shorts
SCALE = 2                            # 2x supersampling for crisp typography & curves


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
    import math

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
    y = h - 76 * SCALE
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
    # Bottom-right circular swipe arrow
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
    # Minimalist floating pointer triangle + rounded label pill (like OpenMontage slide)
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
    _draw_sparkle(draw, w - 135 * SCALE, h - 195 * SCALE, 44 * SCALE, (224, 219, 208))

    f_kicker = _load_font(20 * SCALE, "bold")
    f_title = _load_font(68 * SCALE, "bold")
    f_sub = _load_font(34 * SCALE, "regular")
    f_sub_b = _load_font(34 * SCALE, "bold")
    f_badge = _load_font(22 * SCALE, "bold")
    f_num = _load_font(22 * SCALE, "semibold")

    # Top Miami Beach pill
    brand = topic["brand_tag"]
    bw = _text_width(draw, brand, f_kicker) + 46 * SCALE
    bx0 = (w - bw) // 2
    draw.rounded_rectangle((bx0, 88 * SCALE, bx0 + bw, 134 * SCALE), radius=22 * SCALE, fill=PILL_WHITE, outline=(214, 208, 198), width=2 * SCALE)
    _draw_centered_text(draw, w // 2, 97 * SCALE, brand, f_kicker, ACCENT_ORANGE)

    # Top dark Git/Open-Source emblem badge
    _paste_shadow_box(img, (w // 2 - 48 * SCALE, 168 * SCALE, w // 2 + 48 * SCALE, 264 * SCALE), 24 * SCALE, CARD_DARK)
    draw = ImageDraw.Draw(img)
    _draw_centered_text(draw, w // 2, 194 * SCALE, "</>", _load_font(36 * SCALE, "mono"), TEXT_LIGHT)

    cover = topic["cover"]
    _draw_centered_text(draw, w // 2, 294 * SCALE, cover["title_line_1"], f_title, INK_BLACK)
    _draw_centered_text(draw, w // 2, 392 * SCALE, cover["subtitle_line_1"], f_sub, INK_MUTED)

    # Peach highlighter behind second subtitle line
    hl_text = cover["subtitle_highlight"]
    hl_w = _text_width(draw, hl_text, f_sub_b)
    hx0 = (w - hl_w) // 2 - 16 * SCALE
    draw.rounded_rectangle((hx0, 444 * SCALE, hx0 + hl_w + 32 * SCALE, 494 * SCALE), radius=12 * SCALE, fill=PEACH_HIGHLIGHT)
    _draw_centered_text(draw, w // 2, 444 * SCALE, hl_text, f_sub_b, INK_BLACK)

    # Ascending column chart (exact visual rhythm of Slide 1 reference)
    bars = cover["bars"]
    n = len(bars)
    chart_left, chart_right = 110 * SCALE, w - 110 * SCALE
    base_y = 1170 * SCALE
    max_bar_h = 500 * SCALE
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

        # Floating app icon square above each bar
        icon_s = 74 * SCALE
        iy0 = by0 - icon_s - 20 * SCALE
        _paste_shadow_box(img, (cx - icon_s // 2, iy0, cx + icon_s // 2, iy0 + icon_s), 18 * SCALE, CARD_DARK, blur=12, offset_y=8)
        draw = ImageDraw.Draw(img)
        _draw_centered_text(draw, cx, iy0 + 20 * SCALE, bar["short"], f_badge, TEXT_LIGHT)
        _draw_centered_text(draw, cx, base_y + 18 * SCALE, str(bar["rank"]), f_num, INK_BLACK)
        _draw_centered_text(draw, cx, base_y + 52 * SCALE, bar["label"], _load_font(17 * SCALE, "regular"), INK_MUTED)

    draw.line((chart_left - 16 * SCALE, base_y, chart_right + 16 * SCALE, base_y), fill=INK_BLACK, width=3 * SCALE)
    _draw_footer_dots(draw, w, h, 0, total_slides)
    return img.convert("RGB").resize((CAROUSEL_W, CAROUSEL_H), Image.Resampling.LANCZOS)


def render_item_slide(topic: dict, item: dict, slide_idx: int, total_slides: int) -> Image.Image:
    w, h = CAROUSEL_W * SCALE, CAROUSEL_H * SCALE
    img = Image.new("RGBA", (w, h), (*BG_CREAM, 255))
    draw = ImageDraw.Draw(img)
    _draw_sparkle(draw, w - 120 * SCALE, h - 180 * SCALE, 40 * SCALE, (224, 219, 208))

    f_icon = _load_font(38 * SCALE, "bold")
    f_title = _load_font(60 * SCALE, "bold")
    f_pill = _load_font(21 * SCALE, "bold")
    f_sub = _load_font(29 * SCALE, "regular")
    f_win_brand = _load_font(22 * SCALE, "bold")
    f_win_small = _load_font(17 * SCALE, "regular")
    f_center_h = _load_font(28 * SCALE, "bold")
    f_metric_v = _load_font(30 * SCALE, "bold")
    f_metric_l = _load_font(17 * SCALE, "regular")
    f_mono = _load_font(19 * SCALE, "mono")
    f_cursor = _load_font(18 * SCALE, "bold")

    # Top dark icon badge (exact Slide 7 header stack)
    _paste_shadow_box(img, (w // 2 - 54 * SCALE, 78 * SCALE, w // 2 + 54 * SCALE, 186 * SCALE), 26 * SCALE, CARD_DARK)
    draw = ImageDraw.Draw(img)
    _draw_centered_text(draw, w // 2, 106 * SCALE, item["icon_letters"], f_icon, TEXT_LIGHT)

    # Tool title
    _draw_centered_text(draw, w // 2, 206 * SCALE, item["name"], f_title, INK_BLACK)

    # White rounded pill badge (vector gold star + MIT License / Stars)
    badge_txt = item["badge"]
    tw = _text_width(draw, badge_txt, f_pill)
    pw = tw + 80 * SCALE
    px0 = (w - pw) // 2
    draw.rounded_rectangle((px0, 296 * SCALE, px0 + pw, 346 * SCALE), radius=25 * SCALE, fill=PILL_WHITE, outline=(215, 209, 198), width=2 * SCALE)
    _draw_star5(draw, px0 + 28 * SCALE, 321 * SCALE, 10 * SCALE, (218, 155, 28))
    draw.text((px0 + 48 * SCALE, 306 * SCALE), badge_txt, font=f_pill, fill=INK_BLACK)

    # Centered 2-line plain-English subtitle
    sub_lines = _wrap_lines(draw, item["subtitle"], f_sub, 860 * SCALE)
    sy = 370 * SCALE
    for line in sub_lines[:2]:
        _draw_centered_text(draw, w // 2, sy, line, f_sub, INK_MUTED)
        sy += 40 * SCALE

    # Dark-mode architecture window card (OpenMontage Slide 7 centerpiece)
    cx0, cy0, cx1, cy1 = 84 * SCALE, 486 * SCALE, w - 84 * SCALE, 1270 * SCALE
    _paste_shadow_box(img, (cx0, cy0, cx1, cy1), 32 * SCALE, CARD_DARK, blur=28, offset_y=18, shadow_alpha=68)
    draw = ImageDraw.Draw(img)

    # Top bar inside dark card
    draw.text((cx0 + 36 * SCALE, cy0 + 28 * SCALE), f"#{item['rank']}  {item['name']}", font=f_win_brand, fill=TEXT_LIGHT)
    status_w = _text_width(draw, item["window_status"], f_win_small)
    draw.text((cx1 - 36 * SCALE - status_w, cy0 + 33 * SCALE), item["window_status"], font=f_win_small, fill=TEXT_DIM)

    # Horizontal 6-node pipeline stepper with terracotta connectors & checkmarks
    steps = item["pipeline"]
    n_steps = len(steps)
    sx_left, sx_right = cx0 + 74 * SCALE, cx1 - 74 * SCALE
    step_y = cy0 + 118 * SCALE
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
        _draw_centered_text(draw, nx, step_y + 26 * SCALE, label, f_win_small, TEXT_LIGHT if i <= active_idx else TEXT_DIM)

    # Central interactive architecture stage box with terracotta bounding frame
    bx0, by0, bx1, by1 = cx0 + 70 * SCALE, cy0 + 210 * SCALE, cx1 - 70 * SCALE, cy0 + 520 * SCALE
    draw.rounded_rectangle((bx0, by0, bx1, by1), radius=22 * SCALE, fill=CARD_INNER, outline=ACCENT_ORANGE, width=3 * SCALE)
    _draw_centered_text(draw, w // 2, by0 + 34 * SCALE, item["center_headline"], f_center_h, TEXT_LIGHT)

    # 3 crisp metric cards inside the central stage
    metrics = item["center_metrics"]
    mw = (bx1 - bx0 - 96 * SCALE) // 3
    for m_idx, metric in enumerate(metrics):
        mx0 = bx0 + 24 * SCALE + m_idx * (mw + 24 * SCALE)
        my0, my1 = by0 + 108 * SCALE, by1 - 36 * SCALE
        draw.rounded_rectangle((mx0, my0, mx0 + mw, my1), radius=16 * SCALE, fill=CARD_DARK, outline=CARD_BORDER, width=2 * SCALE)
        _draw_centered_text(draw, mx0 + mw // 2, my0 + 30 * SCALE, metric["value"], f_metric_v, ACCENT_GOLD if m_idx == 0 else TEXT_LIGHT)
        _draw_centered_text(draw, mx0 + mw // 2, my0 + 84 * SCALE, metric["label"], f_metric_l, TEXT_DIM)

    # Dual track bars at bottom of dark window: Everyday No-Code + Developer CLI
    ty0 = cy0 + 566 * SCALE
    draw.rounded_rectangle((cx0 + 44 * SCALE, ty0, cx1 - 44 * SCALE, ty0 + 84 * SCALE), radius=16 * SCALE, fill=CARD_INNER, outline=CARD_BORDER, width=2 * SCALE)
    draw.text((cx0 + 68 * SCALE, ty0 + 26 * SCALE), item["everyday_path"], font=f_win_small, fill=TEXT_LIGHT)

    dy0 = ty0 + 104 * SCALE
    draw.rounded_rectangle((cx0 + 44 * SCALE, dy0, cx1 - 44 * SCALE, dy0 + 84 * SCALE), radius=16 * SCALE, fill=(15, 15, 14), outline=CARD_BORDER, width=2 * SCALE)
    draw.text((cx0 + 68 * SCALE, dy0 + 26 * SCALE), f"$ {item['dev_path']}", font=f_mono, fill=ACCENT_GOLD)

    # Floating colored agent/audience cursor tags around stage corners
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
    f_kicker = _load_font(20 * SCALE, "bold")
    f_title = _load_font(60 * SCALE, "bold")
    f_sub = _load_font(30 * SCALE, "regular")
    f_card_h = _load_font(34 * SCALE, "bold")
    f_small = _load_font(21 * SCALE, "regular")

    _draw_centered_text(draw, w // 2, 110 * SCALE, topic["brand_tag"], f_kicker, ACCENT_ORANGE)
    _draw_centered_text(draw, w // 2, 175 * SCALE, cta["title"], f_title, INK_BLACK)

    hl = cta["highlight"]
    hw = _text_width(draw, hl, _load_font(34 * SCALE, "bold"))
    hx0 = (w - hw) // 2 - 18 * SCALE
    draw.rounded_rectangle((hx0, 272 * SCALE, hx0 + hw + 36 * SCALE, 326 * SCALE), radius=14 * SCALE, fill=PEACH_HIGHLIGHT)
    _draw_centered_text(draw, w // 2, 274 * SCALE, hl, _load_font(34 * SCALE, "bold"), INK_BLACK)

    for idx, line in enumerate(_wrap_lines(draw, cta["subtitle"], f_sub, 840 * SCALE)[:2]):
        _draw_centered_text(draw, w // 2, 358 * SCALE + idx * 42 * SCALE, line, f_sub, INK_MUTED)

    _paste_shadow_box(img, (90 * SCALE, 480 * SCALE, w - 90 * SCALE, 1220 * SCALE), 32 * SCALE, CARD_DARK)
    draw = ImageDraw.Draw(img)
    _draw_centered_text(draw, w // 2, 540 * SCALE, f'Comment "{cta["keyword"]}" for Every Free Link', f_card_h, TEXT_LIGHT)
    _draw_centered_text(draw, w // 2, 602 * SCALE, "GitHub  •  SourceForge  •  Codeberg  •  Gitea  •  xAI Open Source", f_small, ACCENT_GOLD)

    bullets = [
        "1. 1-Click Everyday Local AI Guide (No Coding Required)",
        "2. MIT Open-Source Developer Stack (Ollama + Whisper + Gitea)",
        "3. Multi-Hub Mirrors (GitHub + Codeberg + SourceForge)",
        "4. Built in Miami Beach — Connecting Our Full 305 Ecosystem:",
    ]
    by = 690 * SCALE
    for b in bullets:
        draw.text((150 * SCALE, by), b, font=_load_font(23 * SCALE, "semibold"), fill=TEXT_LIGHT)
        by += 64 * SCALE

    # Miami ecosystem backlink wrap box inside dark card
    draw.rounded_rectangle((136 * SCALE, 965 * SCALE, w - 136 * SCALE, 1165 * SCALE), radius=20 * SCALE, fill=CARD_INNER, outline=ACCENT_ORANGE, width=2 * SCALE)
    ey = 995 * SCALE
    for line in _wrap_lines(draw, cta["ventures_line"], f_small, 740 * SCALE)[:4]:
        _draw_centered_text(draw, w // 2, ey, line, f_small, TEXT_DIM)
        ey += 36 * SCALE

    _draw_footer_dots(draw, w, h, total_slides - 1, total_slides)
    return img.convert("RGB").resize((CAROUSEL_W, CAROUSEL_H), Image.Resampling.LANCZOS)


def render_reel_keyframe(topic: dict, visible_steps: int, show_cta: bool) -> Image.Image:
    """Render a 1080x1920 (9:16) minimalist diagram keyframe for progressive animation."""
    w, h = REEL_W * SCALE, REEL_H * SCALE
    img = Image.new("RGBA", (w, h), (*BG_CREAM, 255))
    draw = ImageDraw.Draw(img)
    reel = topic["reel"]

    f_kicker = _load_font(21 * SCALE, "bold")
    f_title = _load_font(60 * SCALE, "bold")
    f_hl = _load_font(31 * SCALE, "bold")
    f_card_t = _load_font(32 * SCALE, "bold")
    f_step_n = _load_font(28 * SCALE, "bold")
    f_step_d = _load_font(22 * SCALE, "regular")
    f_tag = _load_font(18 * SCALE, "bold")
    f_cmd = _load_font(20 * SCALE, "mono")

    # Header inside safe zone (y >= 150px for Reels/Shorts UI)
    kw = _text_width(draw, reel["hook_kicker"], f_kicker) + 46 * SCALE
    kx0 = (w - kw) // 2
    draw.rounded_rectangle((kx0, 150 * SCALE, kx0 + kw, 198 * SCALE), radius=24 * SCALE, fill=PILL_WHITE, outline=(214, 208, 198), width=2 * SCALE)
    _draw_centered_text(draw, w // 2, 160 * SCALE, reel["hook_kicker"], f_kicker, ACCENT_ORANGE)

    _draw_centered_text(draw, w // 2, 224 * SCALE, reel["hook_title"], f_title, INK_BLACK)

    hl = reel["hook_highlight"]
    hw = _text_width(draw, hl, f_hl)
    hx0 = (w - hw) // 2 - 18 * SCALE
    draw.rounded_rectangle((hx0, 316 * SCALE, hx0 + hw + 36 * SCALE, 368 * SCALE), radius=14 * SCALE, fill=PEACH_HIGHLIGHT)
    _draw_centered_text(draw, w // 2, 318 * SCALE, hl, f_hl, INK_BLACK)

    # Central dark minimalist diagram board
    cx0, cy0, cx1, cy1 = 76 * SCALE, 416 * SCALE, w - 76 * SCALE, 1560 * SCALE
    _paste_shadow_box(img, (cx0, cy0, cx1, cy1), 34 * SCALE, CARD_DARK, blur=26, offset_y=16, shadow_alpha=68)
    draw = ImageDraw.Draw(img)

    _draw_centered_text(draw, w // 2, cy0 + 36 * SCALE, reel["card_title"], f_card_t, TEXT_LIGHT)
    f_badge_sub = _load_font(20 * SCALE, "semibold")
    rb_w = _text_width(draw, reel["card_badge"], f_badge_sub)
    rb_x = (w - (rb_w + 30 * SCALE)) // 2
    _draw_star5(draw, rb_x + 10 * SCALE, cy0 + 98 * SCALE, 9 * SCALE, ACCENT_GOLD)
    draw.text((rb_x + 28 * SCALE, cy0 + 84 * SCALE), reel["card_badge"], font=f_badge_sub, fill=ACCENT_GOLD)

    steps = reel["steps"]
    node_y0 = cy0 + 154 * SCALE
    row_h = 188 * SCALE
    for idx, st in enumerate(steps):
        ny = node_y0 + idx * row_h
        active = idx < visible_steps
        box_fill = CARD_INNER if active else (26, 25, 23)
        border_col = _hex_to_rgb(st["color"]) if active else CARD_BORDER

        # Vertical connector line to next step
        if idx < len(steps) - 1:
            line_col = ACCENT_ORANGE if idx + 1 < visible_steps else CARD_BORDER
            draw.line((cx0 + 86 * SCALE, ny + 128 * SCALE, cx0 + 86 * SCALE, ny + row_h + 12 * SCALE), fill=line_col, width=5 * SCALE)

        draw.rounded_rectangle((cx0 + 42 * SCALE, ny, cx1 - 42 * SCALE, ny + 144 * SCALE), radius=22 * SCALE, fill=box_fill, outline=border_col, width=3 * SCALE)

        # Left step circle
        ccx, ccy, cr = cx0 + 86 * SCALE, ny + 72 * SCALE, 26 * SCALE
        draw.ellipse((ccx - cr, ccy - cr, ccx + cr, ccy + cr), fill=border_col if active else CARD_DARK, outline=border_col, width=3 * SCALE)
        if active:
            _draw_checkmark(draw, ccx, ccy, 19 * SCALE, INK_BLACK, 4 * SCALE)
        else:
            _draw_centered_text(draw, ccx, ccy - 16 * SCALE, st["step"], _load_font(22 * SCALE, "bold"), TEXT_DIM)

        # Node title & plain-English explanation
        draw.text((cx0 + 132 * SCALE, ny + 26 * SCALE), st["name"], font=f_step_n, fill=TEXT_LIGHT if active else TEXT_DIM)
        draw.text((cx0 + 132 * SCALE, ny + 76 * SCALE), st["detail"], font=f_step_d, fill=TEXT_LIGHT if active else (105, 100, 94))

        if active:
            _draw_cursor_tag(draw, cx1 - 240 * SCALE, ny - 14 * SCALE, st["tag"], _hex_to_rgb(st["color"]), f_tag)

    # Dual Everyday + Dev quick-start bar at bottom of dark diagram card
    by0 = cy1 - 224 * SCALE
    draw.rounded_rectangle((cx0 + 42 * SCALE, by0, cx1 - 42 * SCALE, by0 + 82 * SCALE), radius=16 * SCALE, fill=CARD_INNER, outline=CARD_BORDER, width=2 * SCALE)
    draw.text((cx0 + 60 * SCALE, by0 + 26 * SCALE), reel["everyday_cmd"], font=_load_font(18 * SCALE, "semibold"), fill=TEXT_LIGHT)

    dy0 = by0 + 100 * SCALE
    draw.rounded_rectangle((cx0 + 42 * SCALE, dy0, cx1 - 42 * SCALE, dy0 + 82 * SCALE), radius=16 * SCALE, fill=(14, 14, 13), outline=CARD_BORDER, width=2 * SCALE)
    draw.text((cx0 + 64 * SCALE, dy0 + 25 * SCALE), reel["dev_cmd"], font=f_cmd, fill=ACCENT_GOLD)

    # Bottom safe-zone CTA banner
    if show_cta:
        draw.rounded_rectangle((76 * SCALE, 1604 * SCALE, w - 76 * SCALE, 1710 * SCALE), radius=24 * SCALE, fill=ACCENT_ORANGE)
        _draw_centered_text(draw, w // 2, 1635 * SCALE, reel["cta_text"], _load_font(26 * SCALE, "bold"), PILL_WHITE)
    else:
        _draw_centered_text(
            draw,
            w // 2,
            1625 * SCALE,
            "@aidynamicspro • @racepreview • @building.innovation • @cedexx • @305business",
            _load_font(20 * SCALE, "semibold"),
            INK_MUTED,
        )

    return img.convert("RGB").resize((REEL_W, REEL_H), Image.Resampling.LANCZOS)


def encode_animated_diagram_reel(topic: dict, out_dir: Path, fps: int = 30) -> Path:
    """Render progressive cross-faded 9:16 diagram explanation video + mild Latin bossa audio."""
    stages = [
        (0, False, 2.8),  # Hook + clean unlit blueprint
        (1, False, 3.8),  # Step 1 lights up
        (2, False, 3.8),  # Step 2 lights up
        (3, False, 3.8),  # Step 3 lights up
        (4, False, 4.2),  # Step 4 completes stack
        (4, True, 4.6),   # Final save/comment CTA banner
    ]
    keyframes = [render_reel_keyframe(topic, vis, cta) for vis, cta, _ in stages]
    total_duration = sum(d for _, _, d in stages)

    wav_path = out_dir / f"mild_latin_{topic['slug']}.wav"
    generate_mild_latin_bossa_wav(wav_path, duration_s=total_duration, bpm=84.0)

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
        str(wav_path),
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
        for idx, (_, _, dur_s) in enumerate(stages):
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
    ig_caption = """🌴 6 Free Local AI & Open-Source Tools. $0/month. Runs on your own laptop.

Most people don't realize you don't need $200/mo in cloud subscriptions to use serious AI. Whether you're an everyday business owner (1-click desktop apps, zero coding) or a developer (MIT & Apache-2.0 repos across GitHub, SourceForge, Codeberg, Gitea & xAI's open-source releases), you can run private AI locally in minutes.

The Miami Beach rule? Start with #1 (LM Studio / Ollama), get one quick offline win today, and build from there. 🧠

Want the MIT starter pack + direct setup links for all 6?
👇 Comment "LOCAL" (full free MIT hub in @305openai bio: github.com/Pablodd1/305-open-ai) and save this blueprint for your next build. 📌

Miami 305 AI, 3D & Endurance Ecosystem (by @jasmelacosta):
• AI Systems: @aidynamicspro
• 3D Race Preview & Course Reconnaissance (RacePath3D): @racepreview • @apexstridelab • @miamiendurancetesting
• 3D Building & Structural AI: @building.innovation
• Healthcare & Clinical AI: @cedexx • @aiscribers • @medicalbillingmiami
• Hospitality & Miami Business: @hotelrateintel • @305business

#OpenSourceAI #LocalLLM #MiamiTech #MiamiBeach #GitHubRepos #Ollama #MITLicense #BuildWithAI #AIDynamicPro #RacePath3D #RacePreview #RaceReconnaissance #BuildingInnovationAI #CEDEXX #305Business
"""
    yt_caption = """Run AI Free on Your Laptop — Zero Cloud Bills (MIT & Open-Source Blueprint) 🌴

Everyday users (1-click no-code apps) and developers (CLI & self-hosted MIT repos) can run fast, private AI locally for $0/month using open tools across GitHub, SourceForge, Codeberg, Gitea, Hugging Face, and xAI open-source releases.

📦 Free MIT Open-Source Hub (305 Open AI): https://github.com/Pablodd1/305-open-ai

🔗 Miami Beach AI, 3D & Race Reconnaissance Ecosystem (by Jasmel Acosta — @jasmelacosta3420):
• AI Dynamic Pro / AI Dynamics: https://www.aidynamic.pro | https://aidynamics.art
• RacePath3D (3D Race Preview & Course Reconnaissance): https://www.youtube.com/@Cuasarx2 | IG @racepreview | https://apexstridelab.com
• Building Innovation AI (3D): https://buildingapp.us | https://www.building-innovation.us
• CEDEXX: https://www.cedexx.net | https://www.youtube.com/@Cedexx-bettercare
• AI Medical Scribers (AIMS): https://aimedicalscriber.com | https://aiscribers.com
• Miami Beach Medical Billing (MBMB): https://medicalbillingmb.com | https://www.youtube.com/@MiamiBeachMB
• HotelRateIntel: https://hotelrateintel.com
• 305 Business: https://305business.llc

#OpenSourceAI #LocalAI #MiamiTech #Ollama #GitHub #MITLicense #RacePath3D #RacePreview #AIDynamicPro #305Business
"""
    (out_dir / "caption_instagram.txt").write_text(ig_caption.strip() + "\n", encoding="utf-8")
    (out_dir / "caption_youtube.txt").write_text(yt_caption.strip() + "\n", encoding="utf-8")


def build_topic_pack(topic_path: Path, out_dir: Path) -> dict[str, str]:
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

    mp4_path = encode_animated_diagram_reel(topic, out_dir)
    write_social_captions(topic, out_dir)
    return {
        "carousel_dir": str(carousel_dir),
        "cover_slide": str(cover_path),
        "reel_mp4": str(mp4_path),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Render 3:4 minimalist carousels & 9:16 Latin-chill diagram reels.")
    parser.add_argument("--topic", type=Path, required=True, help="Path to topic JSON file.")
    parser.add_argument("--out", type=Path, required=True, help="Output folder for rendered assets.")
    args = parser.parse_args()
    summary = build_topic_pack(args.topic, args.out)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
