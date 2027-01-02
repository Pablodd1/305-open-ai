"""MIT-licensed Style 2 (Miami Deco Magazine Poster) Carousel (3:4) & Reel (9:16) Studio.

Brand: Jas305 AI Culture (@jas305aiculture) — Miami Beach (305)
Aesthetic: Sunlit bone paper, deep cobalt mastheads, bold coral rules & italics,
high-contrast Georgia editorial serif headlines, sun-gold issue numbers, and
synced EN / ES / Kreyòl Ayisyen trilingual blocks with 1.5x deep human male voiceover
and low-volume dramatic minor-key Latin pulse audio.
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

# Style 2 — Miami Deco Magazine Poster Palette
BG_CREAM = (250, 245, 235)       # Sunlit editorial bone paper
COBALT = (24, 52, 94)            # Deep Deco navy masthead & primary blocks
CORAL = (230, 57, 70)            # Bold Miami coral accent & italics
SUN_GOLD = (244, 162, 97)        # Warm coastal sun gold
INK_BLACK = (18, 22, 28)         # Editorial ink
INK_MUTED = (68, 72, 82)         # Secondary serif caption ink
RULE_LIGHT = (212, 204, 190)     # Soft hairline border on bone paper
PILL_WHITE = (255, 252, 246)     # Clean card paper
CARD_DARK = COBALT               # Mapped for backwards compatibility
CARD_INNER = (18, 40, 74)        # Slightly deeper cobalt inner box
CARD_BORDER = (56, 86, 130)      # Crisp cobalt hairline
PEACH_HIGHLIGHT = (252, 222, 206)
ACCENT_ORANGE = CORAL
INK_ORANGE_AA = (176, 36, 48)    # High-contrast coral-red (>= 5.5:1 on cream)
ACCENT_GOLD = SUN_GOLD
ACCENT_TEAL = (118, 206, 202)
INK_TEAL_DARK = (24, 88, 92)
TEXT_LIGHT = (250, 245, 235)
TEXT_DIM = (188, 198, 214)

CAROUSEL_W, CAROUSEL_H = 1080, 1440  # 3:4 tall Instagram carousel
REEL_W, REEL_H = 1080, 1920          # 9:16 vertical Reels / TikTok / FB Reels
SCALE = 2                            # 2x supersampling for crisp print-grade edges

REEL_STAGES: list[tuple[int, bool, float]] = [
    (0, False, 3.6),  # Hook + trilingual intro
    (1, False, 3.6),  # Step 1
    (2, False, 3.6),  # Step 2
    (3, False, 3.6),  # Step 3
    (4, False, 3.6),  # Step 4
    (4, True, 4.0),   # Trilingual Save/Comment CTA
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
        "serif_bold": ["C:/Windows/Fonts/georgiab.ttf", "C:/Windows/Fonts/timesbd.ttf"],
        "serif_italic": ["C:/Windows/Fonts/georgiaz.ttf", "C:/Windows/Fonts/georgiai.ttf"],
        "serif": ["C:/Windows/Fonts/georgia.ttf", "C:/Windows/Fonts/times.ttf"],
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
    blur: int = 20,
    offset_y: int = 10,
    shadow_alpha: int = 44,
) -> None:
    x0, y0, x1, y1 = rect
    pad = blur * 3
    layer = Image.new("RGBA", (x1 - x0 + pad * 2, y1 - y0 + pad * 2), (0, 0, 0, 0))
    ldraw = ImageDraw.Draw(layer)
    ldraw.rounded_rectangle(
        (pad, pad + offset_y, pad + (x1 - x0), pad + offset_y + (y1 - y0)),
        radius=radius,
        fill=(18, 22, 28, shadow_alpha),
    )
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    ldraw = ImageDraw.Draw(layer)
    ldraw.rounded_rectangle(
        (pad, pad, pad + (x1 - x0), pad + (y1 - y0)),
        radius=radius,
        fill=(*fill, 255),
    )
    canvas.alpha_composite(layer, (x0 - pad, y0 - pad))


def _draw_masthead(draw: ImageDraw.ImageDraw, w: int, left_text: str, right_text: str = "JAS305 AI CULTURE", top_h: int = 112) -> int:
    """Draw the signature Style 2 cobalt masthead + coral divider rule."""
    mh = top_h * SCALE
    draw.rectangle((0, 0, w, mh), fill=COBALT)
    f_m = _load_font(22 * SCALE, "bold")
    y_txt = (mh - 26 * SCALE) // 2
    draw.text((70 * SCALE, y_txt), left_text, font=f_m, fill=SUN_GOLD)
    rw = _text_width(draw, right_text, f_m)
    draw.text((w - 70 * SCALE - rw, y_txt), right_text, font=f_m, fill=BG_CREAM)
    rule_h = 14 * SCALE
    draw.rectangle((0, mh, w, mh + rule_h), fill=CORAL)
    return mh + rule_h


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
    y = h - 62 * SCALE
    for i in range(total_slides):
        cx = start_x + i * gap
        if i == current_idx:
            draw.ellipse((cx - dot_r, y - dot_r, cx + dot_r, y + dot_r), fill=CORAL)
        elif i < current_idx:
            draw.ellipse((cx - dot_r, y - dot_r, cx + dot_r, y + dot_r), fill=COBALT)
        else:
            draw.ellipse((cx - dot_r, y - dot_r, cx + dot_r, y + dot_r), outline=COBALT, width=2 * SCALE)
    if current_idx < total_slides - 1:
        acx, acy, ar = w - 80 * SCALE, y, 24 * SCALE
        draw.ellipse((acx - ar, acy - ar, acx + ar, acy + ar), outline=COBALT, width=3 * SCALE)
        draw.line((acx - 9 * SCALE, acy, acx + 9 * SCALE, acy), fill=CORAL, width=3 * SCALE)
        draw.line((acx + 2 * SCALE, acy - 7 * SCALE, acx + 10 * SCALE, acy), fill=CORAL, width=3 * SCALE)
        draw.line((acx + 2 * SCALE, acy + 7 * SCALE, acx + 10 * SCALE, acy), fill=CORAL, width=3 * SCALE)


def _draw_cursor_tag(
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    label: str,
    rgb: tuple[int, int, int],
    font: ImageFont.FreeTypeFont,
) -> None:
    tw = _text_width(draw, label, font)
    px0, py0 = x, y
    px1, py1 = px0 + tw + 26 * SCALE, py0 + 34 * SCALE
    draw.rectangle((px0, py0, px1, py1), fill=rgb, outline=INK_BLACK, width=2 * SCALE)
    lum = 0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]
    txt_col = INK_BLACK if lum > 145 else PILL_WHITE
    draw.text((px0 + 13 * SCALE, py0 + 5 * SCALE), label, font=font, fill=txt_col)


def render_cover_slide(topic: dict, total_slides: int) -> Image.Image:
    w, h = CAROUSEL_W * SCALE, CAROUSEL_H * SCALE
    img = Image.new("RGBA", (w, h), (*BG_CREAM, 255))
    draw = ImageDraw.Draw(img)

    content_top = _draw_masthead(draw, w, f"MIAMI BEACH ISSUE  •  KW: {topic['keyword']}", "JAS305 AI CULTURE", top_h=96)
    cover = topic["cover"]

    # High-contrast magazine serif headline
    f_title = _fit_font(draw, cover["title_line_1"], 76 * SCALE, "serif_bold", 940 * SCALE)
    _draw_centered_text(draw, w // 2, content_top + 48 * SCALE, cover["title_line_1"], f_title, INK_BLACK)

    f_sub = _fit_font(draw, cover["subtitle_line_1"], 34 * SCALE, "serif", 940 * SCALE)
    _draw_centered_text(draw, w // 2, content_top + 152 * SCALE, cover["subtitle_line_1"], f_sub, INK_MUTED)

    hl_text = cover["subtitle_highlight"]
    f_hl = _fit_font(draw, hl_text, 40 * SCALE, "serif_italic", 900 * SCALE)
    _draw_centered_text(draw, w // 2, content_top + 204 * SCALE, hl_text, f_hl, CORAL)

    draw.line((70 * SCALE, content_top + 278 * SCALE, w - 70 * SCALE, content_top + 278 * SCALE), fill=INK_BLACK, width=4 * SCALE)

    tri_tag = cover.get("trilingual_tag", "")
    if tri_tag:
        f_tri = _fit_font(draw, tri_tag, 20 * SCALE, "semibold", 900 * SCALE, min_size=13)
        draw.rectangle((70 * SCALE, content_top + 300 * SCALE, w - 70 * SCALE, content_top + 348 * SCALE), fill=COBALT)
        _draw_centered_text(draw, w // 2, content_top + 310 * SCALE, tri_tag, f_tri, SUN_GOLD)

    # Editorial ranked bar chart in cobalt / coral / ink magazine palette
    bars = cover["bars"]
    n = len(bars)
    chart_left, chart_right = 94 * SCALE, w - 94 * SCALE
    base_y = 1176 * SCALE
    max_bar_h = 540 * SCALE
    slot_w = (chart_right - chart_left) // n
    bar_w = int(slot_w * 0.68)

    bar_tones = [
        (206, 198, 184),
        (162, 168, 180),
        (92, 114, 146),
        (46, 76, 120),
        COBALT,
        CORAL,
    ]

    for idx, bar in enumerate(bars):
        cx = chart_left + idx * slot_w + slot_w // 2
        bh = int(max_bar_h * (bar["score"] / 100.0))
        bx0, bx1 = cx - bar_w // 2, cx + bar_w // 2
        by0 = base_y - bh
        tone = bar_tones[min(idx, len(bar_tones) - 1)]
        draw.rectangle((bx0, by0, bx1, base_y), fill=tone, outline=INK_BLACK, width=3 * SCALE)

        # Crisp white serif monogram badge sitting above each bar
        bs = 66 * SCALE
        iy0 = by0 - bs - 14 * SCALE
        draw.rectangle((cx - bs // 2, iy0, cx + bs // 2, iy0 + bs), fill=PILL_WHITE, outline=INK_BLACK, width=3 * SCALE)
        _draw_centered_text(draw, cx, iy0 + 16 * SCALE, bar["short"], _load_font(23 * SCALE, "serif_bold"), CORAL if idx == n - 1 else COBALT)

        _draw_centered_text(draw, cx, base_y + 14 * SCALE, f"0{bar['rank']}", _load_font(22 * SCALE, "serif_bold"), CORAL if idx == n - 1 else COBALT)
        _draw_centered_text(draw, cx, base_y + 46 * SCALE, bar["label"], _load_font(17 * SCALE, "semibold"), INK_MUTED)

    draw.line((chart_left - 16 * SCALE, base_y, chart_right + 16 * SCALE, base_y), fill=INK_BLACK, width=5 * SCALE)

    # Bottom issue ribbon
    draw.rectangle((0, h - 148 * SCALE, w, h - 98 * SCALE), fill=COBALT)
    _center_txt = "ENGLISH  •  ESPAÑOL  •  KREYÒL AYISYEN  |  @JAS305AICULTURE"
    _draw_centered_text(draw, w // 2, h - 134 * SCALE, _center_txt, _load_font(19 * SCALE, "bold"), SUN_GOLD)
    _draw_footer_dots(draw, w, h, 0, total_slides)
    return img.convert("RGB").resize((CAROUSEL_W, CAROUSEL_H), Image.Resampling.LANCZOS)


def render_item_slide(topic: dict, item: dict, slide_idx: int, total_slides: int) -> Image.Image:
    w, h = CAROUSEL_W * SCALE, CAROUSEL_H * SCALE
    img = Image.new("RGBA", (w, h), (*BG_CREAM, 255))
    draw = ImageDraw.Draw(img)

    content_top = _draw_masthead(draw, w, f"FEATURE  0{item['rank']}  •  {topic['keyword']}", "JAS305 AI CULTURE", top_h=88)

    # Oversized editorial index numeral + serif title
    draw.text((70 * SCALE, content_top + 28 * SCALE), f"0{item['rank']}", font=_load_font(96 * SCALE, "serif_bold"), fill=CORAL)
    f_title = _fit_font(draw, item["name"], 54 * SCALE, "serif_bold", 730 * SCALE)
    draw.text((228 * SCALE, content_top + 38 * SCALE), item["name"], font=f_title, fill=INK_BLACK)

    badge_txt = item["badge"]
    f_pill = _fit_font(draw, badge_txt, 19 * SCALE, "bold", 710 * SCALE)
    pw = _text_width(draw, badge_txt, f_pill) + 52 * SCALE
    draw.rectangle((228 * SCALE, content_top + 112 * SCALE, 228 * SCALE + pw, content_top + 150 * SCALE), fill=COBALT)
    draw.text((254 * SCALE, content_top + 118 * SCALE), badge_txt, font=f_pill, fill=SUN_GOLD)

    draw.line((70 * SCALE, content_top + 178 * SCALE, w - 70 * SCALE, content_top + 178 * SCALE), fill=INK_BLACK, width=4 * SCALE)

    f_sub = _load_font(26 * SCALE, "serif")
    sy = content_top + 196 * SCALE
    for line in _wrap_lines(draw, item["subtitle"], f_sub, 930 * SCALE)[:2]:
        draw.text((70 * SCALE, sy), line, font=f_sub, fill=INK_MUTED)
        sy += 36 * SCALE

    # Trilingual editorial callout bar
    if item.get("sub_es") or item.get("sub_ht"):
        rx0, ry0, rx1, ry1 = 70 * SCALE, content_top + 282 * SCALE, w - 70 * SCALE, content_top + 362 * SCALE
        draw.rectangle((rx0, ry0, rx1, ry1), fill=PILL_WHITE, outline=INK_BLACK, width=3 * SCALE)
        draw.rectangle((rx0, ry0, rx0 + 12 * SCALE, ry1), fill=CORAL)
        if item.get("sub_es"):
            f_es = _fit_font(draw, item["sub_es"], 19 * SCALE, "semibold", 890 * SCALE)
            draw.text((rx0 + 28 * SCALE, ry0 + 12 * SCALE), item["sub_es"], font=f_es, fill=INK_ORANGE_AA)
        if item.get("sub_ht"):
            f_ht = _fit_font(draw, item["sub_ht"], 19 * SCALE, "semibold", 890 * SCALE)
            draw.text((rx0 + 28 * SCALE, ry0 + 42 * SCALE), item["sub_ht"], font=f_ht, fill=INK_TEAL_DARK)

    # Magazine Cobalt Feature Box (editorial architecture card)
    cx0, cy0, cx1, cy1 = 70 * SCALE, content_top + 388 * SCALE, w - 70 * SCALE, 1296 * SCALE
    draw.rectangle((cx0 + 10 * SCALE, cy0 + 10 * SCALE, cx1 + 10 * SCALE, cy1 + 10 * SCALE), fill=INK_BLACK)
    draw.rectangle((cx0, cy0, cx1, cy1), fill=COBALT, outline=INK_BLACK, width=4 * SCALE)
    draw.rectangle((cx0, cy0, cx1, cy0 + 10 * SCALE), fill=SUN_GOLD)

    draw.text((cx0 + 36 * SCALE, cy0 + 28 * SCALE), f"0{item['rank']}  •  {item['name']}", font=_load_font(23 * SCALE, "bold"), fill=TEXT_LIGHT)
    status_w = _text_width(draw, item["window_status"], _load_font(17 * SCALE, "regular"))
    draw.text((cx1 - 36 * SCALE - status_w, cy0 + 33 * SCALE), item["window_status"], font=_load_font(17 * SCALE, "regular"), fill=SUN_GOLD)

    # Pipeline nodes
    steps = item["pipeline"]
    n_steps = len(steps)
    sx_left, sx_right = cx0 + 74 * SCALE, cx1 - 74 * SCALE
    step_y = cy0 + 114 * SCALE
    step_gap = (sx_right - sx_left) // max(1, n_steps - 1)
    active_idx = item["active_index"]

    for i in range(n_steps - 1):
        x_a = sx_left + i * step_gap
        x_b = sx_left + (i + 1) * step_gap
        draw.line((x_a, step_y, x_b, step_y), fill=CORAL if i < active_idx else CARD_BORDER, width=5 * SCALE)

    for i, label in enumerate(steps):
        nx = sx_left + i * step_gap
        nr = 18 * SCALE
        if i < active_idx:
            draw.ellipse((nx - nr, step_y - nr, nx + nr, step_y + nr), fill=CORAL)
            _draw_checkmark(draw, nx, step_y, 14 * SCALE, BG_CREAM, 3 * SCALE)
        elif i == active_idx:
            draw.ellipse((nx - nr, step_y - nr, nx + nr, step_y + nr), fill=SUN_GOLD, outline=BG_CREAM, width=3 * SCALE)
        else:
            draw.ellipse((nx - nr, step_y - nr, nx + nr, step_y + nr), fill=CARD_INNER, outline=CARD_BORDER, width=3 * SCALE)
        _draw_centered_text(draw, nx, step_y + 26 * SCALE, label, _load_font(16 * SCALE, "semibold"), TEXT_LIGHT if i <= active_idx else TEXT_DIM)

    # Center highlighted editorial metrics box
    bx0, by0, bx1, by1 = cx0 + 54 * SCALE, cy0 + 198 * SCALE, cx1 - 54 * SCALE, cy0 + 506 * SCALE
    draw.rectangle((bx0, by0, bx1, by1), fill=PILL_WHITE, outline=SUN_GOLD, width=4 * SCALE)
    f_ch = _fit_font(draw, item["center_headline"], 30 * SCALE, "serif_bold", bx1 - bx0 - 48 * SCALE)
    _draw_centered_text(draw, w // 2, by0 + 34 * SCALE, item["center_headline"], f_ch, INK_BLACK)

    metrics = item["center_metrics"]
    mw = (bx1 - bx0 - 80 * SCALE) // 3
    for m_idx, metric in enumerate(metrics):
        mx0 = bx0 + 20 * SCALE + m_idx * (mw + 20 * SCALE)
        my0, my1 = by0 + 106 * SCALE, by1 - 32 * SCALE
        box_bg = CORAL if m_idx == 0 else COBALT
        draw.rectangle((mx0, my0, mx0 + mw, my1), fill=box_bg, outline=INK_BLACK, width=3 * SCALE)
        f_mv = _fit_font(draw, metric["value"], 30 * SCALE, "serif_bold", mw - 24 * SCALE)
        _draw_centered_text(draw, mx0 + mw // 2, my0 + 34 * SCALE, metric["value"], f_mv, BG_CREAM)
        _draw_centered_text(draw, mx0 + mw // 2, my0 + 96 * SCALE, metric["label"], _load_font(17 * SCALE, "semibold"), SUN_GOLD if m_idx != 0 else BG_CREAM)

    # Everyday + Dev bars
    ty0 = cy0 + 548 * SCALE
    draw.rectangle((cx0 + 44 * SCALE, ty0, cx1 - 44 * SCALE, ty0 + 78 * SCALE), fill=CARD_INNER, outline=RULE_LIGHT, width=2 * SCALE)
    draw.text((cx0 + 66 * SCALE, ty0 + 24 * SCALE), item["everyday_path"], font=_fit_font(draw, item["everyday_path"], 19 * SCALE, "semibold", cx1 - cx0 - 130 * SCALE), fill=TEXT_LIGHT)

    dy0 = ty0 + 96 * SCALE
    draw.rectangle((cx0 + 44 * SCALE, dy0, cx1 - 44 * SCALE, dy0 + 78 * SCALE), fill=INK_BLACK, outline=SUN_GOLD, width=2 * SCALE)
    draw.text((cx0 + 66 * SCALE, dy0 + 24 * SCALE), f"$ {item['dev_path']}", font=_fit_font(draw, f"$ {item['dev_path']}", 19 * SCALE, "mono", cx1 - cx0 - 130 * SCALE), fill=SUN_GOLD)

    # Subtle sticker callouts
    cursor_coords = {
        "top_left": (bx0 - 12 * SCALE, by0 - 20 * SCALE),
        "top_right": (bx1 - 156 * SCALE, by0 - 20 * SCALE),
        "bottom_right": (bx1 - 156 * SCALE, by1 - 16 * SCALE),
        "bottom_left": (bx0 - 12 * SCALE, by1 - 16 * SCALE),
    }
    for cur in item["cursors"]:
        px, py = cursor_coords.get(cur["pos"], (bx0, by0))
        _draw_cursor_tag(draw, px, py, cur["label"], _hex_to_rgb(cur["color"]), _load_font(17 * SCALE, "bold"))

    _draw_footer_dots(draw, w, h, slide_idx, total_slides)
    return img.convert("RGB").resize((CAROUSEL_W, CAROUSEL_H), Image.Resampling.LANCZOS)


def render_cta_slide(topic: dict, total_slides: int) -> Image.Image:
    w, h = CAROUSEL_W * SCALE, CAROUSEL_H * SCALE
    img = Image.new("RGBA", (w, h), (*BG_CREAM, 255))
    draw = ImageDraw.Draw(img)

    content_top = _draw_masthead(draw, w, "TAKEAWAY & FREE LINKS", "JAS305 AI CULTURE", top_h=96)
    cta = topic["cta_slide"]
    kw = cta["keyword"]

    f_t = _fit_font(draw, cta["title"], 64 * SCALE, "serif_bold", 940 * SCALE)
    _draw_centered_text(draw, w // 2, content_top + 48 * SCALE, cta["title"], f_t, INK_BLACK)

    f_hl = _fit_font(draw, cta["highlight"], 32 * SCALE, "serif_italic", 900 * SCALE)
    _draw_centered_text(draw, w // 2, content_top + 138 * SCALE, cta["highlight"], f_hl, CORAL)
    draw.line((70 * SCALE, content_top + 196 * SCALE, w - 70 * SCALE, content_top + 196 * SCALE), fill=INK_BLACK, width=4 * SCALE)

    for idx, line in enumerate(_wrap_lines(draw, cta["subtitle"], _load_font(28 * SCALE, "serif"), 880 * SCALE)[:2]):
        _draw_centered_text(draw, w // 2, content_top + 216 * SCALE + idx * 38 * SCALE, line, _load_font(28 * SCALE, "serif"), INK_MUTED)

    # Big Cobalt Editorial Card
    cx0, cy0, cx1, cy1 = 70 * SCALE, content_top + 322 * SCALE, w - 70 * SCALE, 1270 * SCALE
    draw.rectangle((cx0 + 10 * SCALE, cy0 + 10 * SCALE, cx1 + 10 * SCALE, cy1 + 10 * SCALE), fill=INK_BLACK)
    draw.rectangle((cx0, cy0, cx1, cy1), fill=COBALT, outline=INK_BLACK, width=4 * SCALE)
    draw.rectangle((cx0, cy0, cx1, cy0 + 14 * SCALE), fill=CORAL)

    _draw_centered_text(draw, w // 2, cy0 + 48 * SCALE, f'Comment • Comenta • Kòmante "{kw}"', _load_font(34 * SCALE, "serif_bold"), BG_CREAM)
    _draw_centered_text(draw, w // 2, cy0 + 104 * SCALE, "pablodd1.github.io/305-open-ai  •  @jas305aiculture", _load_font(21 * SCALE, "bold"), SUN_GOLD)

    tri_ctas = [
        ("EN", BG_CREAM, f'Save this issue & comment "{kw}" for every free MIT link.'),
        ("ES", SUN_GOLD, f'Guarda esta guía y comenta "{kw}" para todos los enlaces gratis.'),
        ("HT", ACCENT_TEAL, f'Anrejistre gid sa a epi kòmante "{kw}" pou tout lyen gratis yo.'),
    ]
    ty = cy0 + 178 * SCALE
    for code, col, sentence in tri_ctas:
        draw.rectangle((cx0 + 48 * SCALE, ty, cx1 - 48 * SCALE, ty + 88 * SCALE), fill=CARD_INNER, outline=RULE_LIGHT, width=2 * SCALE)
        draw.rectangle((cx0 + 66 * SCALE, ty + 20 * SCALE, cx0 + 132 * SCALE, ty + 68 * SCALE), fill=col)
        _draw_centered_text(draw, cx0 + 99 * SCALE, ty + 29 * SCALE, code, _load_font(21 * SCALE, "bold"), INK_BLACK)
        f_s = _fit_font(draw, sentence, 22 * SCALE, "semibold", cx1 - cx0 - 230 * SCALE)
        draw.text((cx0 + 152 * SCALE, ty + 28 * SCALE), sentence, font=f_s, fill=BG_CREAM)
        ty += 110 * SCALE

    draw.rectangle((cx0 + 48 * SCALE, cy0 + 528 * SCALE, cx1 - 48 * SCALE, cy1 - 52 * SCALE), fill=CORAL, outline=INK_BLACK, width=3 * SCALE)
    _draw_centered_text(draw, w // 2, cy0 + 556 * SCALE, "MIAMI BEACH 305 ECOSYSTEM  •  @JAS305AICULTURE", _load_font(22 * SCALE, "bold"), BG_CREAM)
    ey = cy0 + 606 * SCALE
    for line in _wrap_lines(draw, cta["ventures_line"], _load_font(20 * SCALE, "serif"), 760 * SCALE)[:3]:
        _draw_centered_text(draw, w // 2, ey, line, _load_font(20 * SCALE, "serif"), BG_CREAM)
        ey += 34 * SCALE
    _draw_centered_text(
        draw,
        w // 2,
        cy1 - 92 * SCALE,
        "Independent MIT education — not affiliated with third-party AI vendors.",
        _load_font(16 * SCALE, "serif_italic"),
        (252, 232, 226),
    )

    _draw_footer_dots(draw, w, h, total_slides - 1, total_slides)
    return img.convert("RGB").resize((CAROUSEL_W, CAROUSEL_H), Image.Resampling.LANCZOS)


def _current_reel_subs(reel: dict, visible_steps: int, show_cta: bool) -> dict[str, str]:
    if show_cta:
        return reel["cta_subs"]
    if visible_steps <= 0:
        return reel["hook_subs"]
    return reel["steps"][min(visible_steps - 1, len(reel["steps"]) - 1)]["subs"]


def render_reel_keyframe(topic: dict, visible_steps: int, show_cta: bool) -> Image.Image:
    """Render a 1080x1920 (9:16) Style 2 Miami Deco Magazine Reel frame with synced EN/ES/HT subtitles."""
    w, h = REEL_W * SCALE, REEL_H * SCALE
    img = Image.new("RGBA", (w, h), (*BG_CREAM, 255))
    draw = ImageDraw.Draw(img)
    reel = topic["reel"]

    content_top = _draw_masthead(draw, w, f"MIAMI BEACH ISSUE  •  {topic['keyword']}", "JAS305 AI CULTURE", top_h=126)

    # Editorial serif headline stack
    f_title = _fit_font(draw, reel["hook_title"], 64 * SCALE, "serif_bold", 940 * SCALE)
    _draw_centered_text(draw, w // 2, content_top + 40 * SCALE, reel["hook_title"], f_title, INK_BLACK)

    f_hl = _fit_font(draw, reel["hook_highlight"], 36 * SCALE, "serif_italic", 920 * SCALE)
    _draw_centered_text(draw, w // 2, content_top + 128 * SCALE, reel["hook_highlight"], f_hl, CORAL)
    draw.line((72 * SCALE, content_top + 190 * SCALE, w - 72 * SCALE, content_top + 190 * SCALE), fill=INK_BLACK, width=5 * SCALE)

    # Subtle issue subtitle
    f_card_t = _fit_font(draw, reel["card_title"], 30 * SCALE, "serif", 920 * SCALE)
    _draw_centered_text(draw, w // 2, content_top + 206 * SCALE, reel["card_title"], f_card_t, INK_MUTED)

    # 4 Bold Color-Blocked Magazine Rows (Cobalt / Coral / Outlined Bone / Cobalt)
    steps = reel["steps"]
    row_styles = [
        (COBALT, BG_CREAM, SUN_GOLD),
        (CORAL, BG_CREAM, BG_CREAM),
        (PILL_WHITE, INK_BLACK, CORAL),
        (COBALT, BG_CREAM, SUN_GOLD),
    ]
    ry = content_top + 268 * SCALE
    row_h = 196 * SCALE
    row_gap = 24 * SCALE
    for idx, st in enumerate(steps):
        active = idx < visible_steps
        fill_c, txt_c, num_c = row_styles[idx % len(row_styles)]
        if not active:
            # Inactive preview state: muted editorial outline so progressive reveal pops crisply!
            fill_c = (242, 236, 224)
            txt_c = (130, 130, 136)
            num_c = (182, 174, 160)
            outline_c = (198, 190, 176)
        else:
            outline_c = INK_BLACK

        x0, x1 = 72 * SCALE, w - 72 * SCALE
        y0, y1 = ry, ry + row_h
        if active:
            draw.rectangle((x0 + 8 * SCALE, y0 + 8 * SCALE, x1 + 8 * SCALE, y1 + 8 * SCALE), fill=INK_BLACK)
        draw.rectangle((x0, y0, x1, y1), fill=fill_c, outline=outline_c, width=4 * SCALE)

        # Oversized serif numeral
        draw.text((x0 + 34 * SCALE, y0 + 26 * SCALE), st["step"], font=_load_font(84 * SCALE, "serif_bold"), fill=num_c)

        # Active checkmark badge or tag
        if active:
            draw.rectangle((x1 - 216 * SCALE, y0 + 18 * SCALE, x1 - 24 * SCALE, y0 + 54 * SCALE), fill=SUN_GOLD if fill_c != PILL_WHITE else COBALT)
            tag_txt_c = INK_BLACK if fill_c != PILL_WHITE else BG_CREAM
            _draw_centered_text(draw, x1 - 120 * SCALE, y0 + 24 * SCALE, st["tag"].upper(), _load_font(16 * SCALE, "bold"), tag_txt_c)

        f_st = _fit_font(draw, st["name"].upper(), 32 * SCALE, "bold", 550 * SCALE)
        draw.text((x0 + 188 * SCALE, y0 + 36 * SCALE), st["name"].upper(), font=f_st, fill=txt_c)

        f_sd = _load_font(25 * SCALE, "serif")
        dy = y0 + 88 * SCALE
        for line in _wrap_lines(draw, st["detail"], f_sd, 700 * SCALE)[:2]:
            draw.text((x0 + 188 * SCALE, dy), line, font=f_sd, fill=txt_c)
            dy += 34 * SCALE

        ry += row_h + row_gap

    # Compact Everyday + Dev path strip
    cmd_y = ry + 4 * SCALE
    draw.rectangle((72 * SCALE, cmd_y, w - 72 * SCALE, cmd_y + 124 * SCALE), fill=PILL_WHITE, outline=INK_BLACK, width=4 * SCALE)
    draw.rectangle((72 * SCALE, cmd_y, 88 * SCALE, cmd_y + 124 * SCALE), fill=CORAL)
    f_ec = _fit_font(draw, reel["everyday_cmd"], 21 * SCALE, "semibold", 870 * SCALE)
    draw.text((112 * SCALE, cmd_y + 22 * SCALE), reel["everyday_cmd"], font=f_ec, fill=INK_BLACK)
    f_dc = _fit_font(draw, reel["dev_cmd"], 20 * SCALE, "mono", 870 * SCALE)
    draw.text((112 * SCALE, cmd_y + 68 * SCALE), reel["dev_cmd"], font=f_dc, fill=COBALT)

    # Signature Cobalt Trilingual Subtitle Band (EN • ES • HT)
    subs = _current_reel_subs(reel, visible_steps, show_cta)
    sy0, sy1 = 1480 * SCALE, 1712 * SCALE
    draw.rectangle((0, sy0, w, sy1), fill=COBALT)
    draw.rectangle((0, sy0, w, sy0 + 8 * SCALE), fill=CORAL if show_cta else SUN_GOLD)

    rows = [
        ("EN", BG_CREAM, BG_CREAM, subs["en"]),
        ("ES", SUN_GOLD, SUN_GOLD, subs["es"]),
        ("HT", ACCENT_TEAL, ACCENT_TEAL, subs["ht"]),
    ]
    for r_i, (code, badge_col, txt_col, line_txt) in enumerate(rows):
        ly = sy0 + 28 * SCALE + r_i * 66 * SCALE
        draw.rectangle((72 * SCALE, ly, 134 * SCALE, ly + 42 * SCALE), fill=badge_col)
        _draw_centered_text(draw, 103 * SCALE, ly + 8 * SCALE, code, _load_font(18 * SCALE, "bold"), INK_BLACK)
        f_sub_line = _fit_font(draw, line_txt, 22 * SCALE, "semibold", 856 * SCALE, min_size=14)
        draw.text((156 * SCALE, ly + 6 * SCALE), line_txt, font=f_sub_line, fill=txt_col)

    # Bottom clean CTA bar (inside Reels safe zone above bottom icons)
    if show_cta:
        draw.rectangle((72 * SCALE, 1738 * SCALE, w - 72 * SCALE, 1814 * SCALE), fill=CORAL, outline=INK_BLACK, width=3 * SCALE)
        f_cta = _fit_font(draw, reel["cta_text"], 26 * SCALE, "bold", 880 * SCALE)
        _draw_centered_text(draw, w // 2, 1758 * SCALE, reel["cta_text"], f_cta, BG_CREAM)
    else:
        _draw_centered_text(draw, w // 2, 1758 * SCALE, "SAVE THIS ISSUE  •  @JAS305AICULTURE", _load_font(25 * SCALE, "bold"), CORAL)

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
        generate_dramatic_latin_pulse_wav(music_wav_path, duration_s=total_duration, bpm=102.0)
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
    fade_frames = int(0.32 * fps)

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
    """Write 3 standalone localized captions (EN, ES, HT) + unified trilingual caption (5-hashtag cap)."""
    caps = topic["captions"]
    kw = topic.get("keyword", topic["cta_slide"]["keyword"])

    ecosystem_note = (
        "Jas305 AI Culture — Independent Miami Beach AI & Open-Source Education "
        "(by @aidynamicspro • not affiliated with OpenAI, xAI, or third-party vendors)."
    )

    file_map = [
        ("en", "caption_01_english.txt"),
        ("es", "caption_02_espanol.txt"),
        ("ht", "caption_03_kreyol.txt"),
    ]
    for lang_key, filename in file_map:
        c = caps[lang_key]
        tags_5 = " ".join(c["hashtags"][:5])
        single_text = f"""{c['hook']}

{c['body']}

{c['cta']}

{ecosystem_note}

{tags_5}"""
        (out_dir / filename).write_text(single_text.strip() + "\n", encoding="utf-8")

    tri_tags_5 = "#MiamiTech #OpenSourceAI #InteligenciaArtificial #Teknoloji #MiamiBeach"
    unified_ig = f"""[EN] {caps['en']['hook']}
{caps['en']['body']}

[ES] {caps['es']['hook']}
{caps['es']['body']}

[KREYÒL] {caps['ht']['hook']}
{caps['ht']['body']}

Comment / Comenta / Kòmante "{kw}" — Free MIT starter pack in @jas305aiculture bio (pablodd1.github.io/305-open-ai)

{ecosystem_note}

{tri_tags_5}
"""
    (out_dir / "caption_trilingual_305.txt").write_text(unified_ig.strip() + "\n", encoding="utf-8")
    (out_dir / "caption_instagram.txt").write_text(unified_ig.strip() + "\n", encoding="utf-8")

    # Archive copy (YouTube channel permanently closed — do NOT upload to YouTube)
    yt_caption = f"""[ARCHIVE ONLY — DO NOT UPLOAD TO YOUTUBE]
{caps['en']['hook']} | ESPAÑOL & KREYÒL

[EN] {caps['en']['body']}
[ES] {caps['es']['hook']} {caps['es']['cta']}
[HT] {caps['ht']['hook']} {caps['ht']['cta']}

Free MIT Open-Source Hub (Jas305 AI Culture):
https://pablodd1.github.io/305-open-ai/

{ecosystem_note}

{tri_tags_5}
"""
    (out_dir / "caption_youtube.txt").write_text(yt_caption.strip() + "\n", encoding="utf-8")


def build_topic_pack(
    topic_path: Path,
    out_dir: Path,
    with_voice: bool = True,
    voice: str = DEFAULT_VOICE,
    rate: str = DEFAULT_RATE,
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

    mp4_path = encode_animated_diagram_reel(topic, out_dir, with_voice=with_voice, voice=voice, rate=rate)
    write_social_captions(topic, out_dir)
    return {
        "carousel_dir": str(carousel_dir),
        "cover_slide": str(cover_path),
        "reel_mp4": str(mp4_path),
        "voice_enabled": str(with_voice),
        "voice_name": voice if with_voice else "none",
        "voice_rate": rate if with_voice else "none",
        "trilingual_caption": str(out_dir / "caption_trilingual_305.txt"),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Render Style 2 (Miami Deco Magazine) carousels & 1.5x voiced reels for Jas305 AI Culture.")
    parser.add_argument("--topic", type=Path, required=True, help="Path to topic JSON file.")
    parser.add_argument("--out", type=Path, required=True, help="Output folder for rendered assets.")
    parser.add_argument("--no-voice", action="store_true", help="Render pure instrumental mild Latin bossa audio.")
    parser.add_argument("--voice", default=DEFAULT_VOICE, help="Neural voice name for edge-tts narration.")
    parser.add_argument("--rate", default=DEFAULT_RATE, help="edge-tts playback rate (default +50% = 1.5x).")
    args = parser.parse_args()
    summary = build_topic_pack(args.topic, args.out, with_voice=not args.no_voice, voice=args.voice, rate=args.rate)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
