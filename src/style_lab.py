"""Generate 3 distinct visual style prototypes (1080x1920) plus a dedicated
"AI & LLM Questions Only" (Q&A Series) prototype for Jas305 AI Culture.

Styles:
  1. Neo-Terminal / Dev Cheat Sheet (Dark Navy, Monospace, Window Chrome, Tree Diagram)
  2. Miami Deco Magazine Poster (Sunlit Bone, Bold Coral & Cobalt Blocks, Serif Editorial)
  3. Clean Blueprint Whiteboard (Drafting Grid, Sticky-Note Index Cards, Sketch Connectors)
  4. Q&A Series ("305 AI Q&A" — Real Questions About AI & LLMs, Plain Trilingual Answers)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
S = 2  # 2x supersampling


def _font(size: int, family: str = "sans_bold") -> ImageFont.FreeTypeFont:
    paths = {
        "sans_bold": ["C:/Windows/Fonts/segoeuib.ttf", "C:/Windows/Fonts/arialbd.ttf"],
        "sans": ["C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"],
        "mono_bold": ["C:/Windows/Fonts/consolab.ttf", "C:/Windows/Fonts/CascadiaMono.ttf"],
        "mono": ["C:/Windows/Fonts/CascadiaMono.ttf", "C:/Windows/Fonts/consola.ttf"],
        "serif_bold": ["C:/Windows/Fonts/georgiab.ttf", "C:/Windows/Fonts/timesbd.ttf"],
        "serif_italic": ["C:/Windows/Fonts/georgiaz.ttf", "C:/Windows/Fonts/georgiai.ttf"],
        "serif": ["C:/Windows/Fonts/georgia.ttf", "C:/Windows/Fonts/times.ttf"],
    }.get(family, ["C:/Windows/Fonts/segoeui.ttf"])
    for p in paths:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def _tw(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont) -> int:
    b = draw.textbbox((0, 0), text, font=font)
    return int(b[2] - b[0])


def _center(draw: ImageDraw.ImageDraw, cx: int, y: int, text: str, font: ImageFont.FreeTypeFont, color: tuple[int, int, int]) -> None:
    draw.text((cx - _tw(draw, text, font) // 2, y), text, font=font, fill=color)


def _wrap(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    lines: list[str] = []
    cur = ""
    for word in text.split():
        cand = f"{cur} {word}".strip()
        if _tw(draw, cand, font) <= max_w or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def _dashed_line(
    draw: ImageDraw.ImageDraw,
    p0: tuple[int, int],
    p1: tuple[int, int],
    color: tuple[int, int, int],
    width: int,
    dash: int = 18,
    gap: int = 12,
) -> None:
    x0, y0 = p0
    x1, y1 = p1
    dist = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
    if dist < 1:
        return
    step = dash + gap
    n = int(dist // step) + 1
    for i in range(n):
        t0 = (i * step) / dist
        t1 = min(1.0, (i * step + dash) / dist)
        draw.line(
            (int(x0 + (x1 - x0) * t0), int(y0 + (y1 - y0) * t0), int(x0 + (x1 - x0) * t1), int(y0 + (y1 - y0) * t1)),
            fill=color,
            width=width,
        )


# ---------------------------------------------------------------------------
# STYLE 1 — NEO-TERMINAL / DEV CHEAT SHEET
# ---------------------------------------------------------------------------
def render_style_01_terminal(out_path: Path) -> None:
    w, h = W * S, H * S
    bg = (10, 14, 20)
    panel = (17, 24, 34)
    border = (38, 52, 70)
    cyan = (56, 189, 248)
    lime = (163, 230, 53)
    amber = (251, 191, 36)
    white = (232, 238, 245)
    dim = (130, 148, 168)

    img = Image.new("RGB", (w, h), bg)
    draw = ImageDraw.Draw(img)

    # Subtle scanline grid
    for gy in range(0, h, 48 * S):
        draw.line((0, gy, w, gy), fill=(15, 22, 32), width=1 * S)
    for gx in range(0, w, 48 * S):
        draw.line((gx, 0, gx, h), fill=(15, 22, 32), width=1 * S)

    # Header terminal tag
    draw.text((82 * S, 130 * S), "~/jas305-ai-culture $ explain --local", font=_font(26 * S, "mono_bold"), fill=lime)
    draw.line((82 * S, 182 * S, w - 82 * S, 182 * S), fill=border, width=3 * S)

    # Big asymmetric left-aligned headline
    draw.text((82 * S, 214 * S), "LOCAL AI STACK", font=_font(78 * S, "mono_bold"), fill=white)
    draw.text((82 * S, 310 * S), "NO CLOUD REQUIRED_", font=_font(50 * S, "mono_bold"), fill=cyan)

    # Terminal window card
    tx0, ty0, tx1, ty1 = 80 * S, 420 * S, w - 80 * S, 1410 * S
    draw.rounded_rectangle((tx0, ty0, tx1, ty1), radius=24 * S, fill=panel, outline=border, width=3 * S)
    draw.rounded_rectangle((tx0, ty0, tx1, ty0 + 68 * S), radius=24 * S, fill=(24, 34, 48))
    draw.rectangle((tx0, ty0 + 40 * S, tx1, ty0 + 68 * S), fill=(24, 34, 48))
    # Window dots
    for i, col in enumerate(((255, 95, 86), (255, 189, 46), (39, 201, 63))):
        dx = tx0 + 38 * S + i * 32 * S
        draw.ellipse((dx - 9 * S, ty0 + 25 * S, dx + 9 * S, ty0 + 43 * S), fill=col)
    draw.text((tx0 + 150 * S, ty0 + 21 * S), "architecture.sh  •  MIT / Apache-2.0", font=_font(22 * S, "mono"), fill=dim)

    # ASCII/Tree architecture lines
    rows = [
        ("├── [01] CODE HUBS", "github  •  sourceforge  •  codeberg", cyan),
        ("├── [02] DESKTOP APP", "jan.ai (Apache-2.0)  |  lm-studio", white),
        ("├── [03] CLI RUNTIME", "$ ollama run qwen3:8b", lime),
        ("├── [04] LOCAL AUDIO", "$ faster-whisper --model distil-v3", white),
        ("└── [05] OWN REPOS", "$ docker run gitea/gitea  (MIT)", amber),
    ]
    ry = ty0 + 122 * S
    for branch, cmd, col in rows:
        draw.text((tx0 + 44 * S, ry), branch, font=_font(28 * S, "mono_bold"), fill=dim)
        draw.rounded_rectangle((tx0 + 44 * S, ry + 48 * S, tx1 - 44 * S, ry + 124 * S), radius=12 * S, fill=(10, 14, 20), outline=border, width=2 * S)
        draw.text((tx0 + 68 * S, ry + 68 * S), cmd, font=_font(26 * S, "mono_bold"), fill=col)
        ry += 164 * S

    # Bottom status line in terminal
    draw.rounded_rectangle((80 * S, 1468 * S, w - 80 * S, 1660 * S), radius=20 * S, fill=panel, outline=cyan, width=3 * S)
    draw.text((112 * S, 1502 * S), "EN  Run open models right on your own laptop.", font=_font(25 * S, "mono_bold"), fill=white)
    draw.text((112 * S, 1548 * S), "ES  Corre modelos abiertos directo en tu PC.", font=_font(25 * S, "mono"), fill=amber)
    draw.text((112 * S, 1594 * S), "HT  Kouri modèl ouvè dirèkteman sou PC w.", font=_font(25 * S, "mono"), fill=lime)

    # Crisp footer prompt
    draw.text((82 * S, 1716 * S), "> SAVE FOR YOUR NEXT BUILD  •  @jas305aiculture", font=_font(26 * S, "mono_bold"), fill=cyan)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.resize((W, H), Image.Resampling.LANCZOS).save(out_path, quality=95)


# ---------------------------------------------------------------------------
# STYLE 2 — MIAMI DECO MAGAZINE POSTER
# ---------------------------------------------------------------------------
def render_style_02_magazine(out_path: Path) -> None:
    w, h = W * S, H * S
    bone = (250, 245, 235)
    cobalt = (24, 52, 94)
    coral = (230, 57, 70)
    sun = (244, 162, 97)
    ink = (18, 22, 28)

    img = Image.new("RGB", (w, h), bone)
    draw = ImageDraw.Draw(img)

    # Top cobalt magazine masthead band
    draw.rectangle((0, 0, w, 176 * S), fill=cobalt)
    draw.text((74 * S, 76 * S), "MIAMI BEACH ISSUE  •  VOL. 01", font=_font(24 * S, "sans_bold"), fill=sun)
    tag_r = "JAS305 AI CULTURE"
    draw.text((w - 74 * S - _tw(draw, tag_r, _font(24 * S, "sans_bold")), 76 * S), tag_r, font=_font(24 * S, "sans_bold"), fill=bone)

    # Coral accent rule
    draw.rectangle((0, 176 * S, w, 194 * S), fill=coral)

    # Bold editorial serif headline
    draw.text((74 * S, 246 * S), "Why Developers", font=_font(90 * S, "serif_bold"), fill=ink)
    draw.text((74 * S, 352 * S), "are running AI", font=_font(90 * S, "serif_italic"), fill=coral)
    draw.text((74 * S, 458 * S), "at home.", font=_font(90 * S, "serif_bold"), fill=cobalt)

    draw.line((74 * S, 594 * S, w - 74 * S, 594 * S), fill=ink, width=5 * S)
    draw.text((74 * S, 622 * S), "A plain-English field guide for everyday Miami builders.", font=_font(31 * S, "serif"), fill=(60, 62, 68))

    # 3 bold color-blocked editorial rows
    blocks = [
        ("01", "LOWER RELIANCE", "Keep drafts and experiments on your own machine with Jan.ai, LM Studio, or Ollama.", cobalt, bone, sun),
        ("02", "OPEN LICENSES", "Verify every tool: MIT for Ollama & Gitea, Apache-2.0 for Jan & Qwen 3, SUL for n8n.", coral, bone, bone),
        ("03", "OWN YOUR CODE", "Mirror projects beyond one platform using Codeberg, SourceForge, and self-hosted Git.", bone, ink, coral),
    ]
    by = 708 * S
    for num, head, body, fill_c, txt_c, num_c in blocks:
        outline_c = ink if fill_c == bone else fill_c
        draw.rectangle((74 * S, by, w - 74 * S, by + 236 * S), fill=fill_c, outline=outline_c, width=4 * S)
        draw.text((112 * S, by + 32 * S), num, font=_font(96 * S, "serif_bold"), fill=num_c)
        draw.text((274 * S, by + 40 * S), head, font=_font(36 * S, "sans_bold"), fill=txt_c)
        ly = by + 98 * S
        for line in _wrap(draw, body, _font(26 * S, "serif"), 650 * S)[:3]:
            draw.text((274 * S, ly), line, font=_font(26 * S, "serif"), fill=txt_c)
            ly += 38 * S
        by += 264 * S

    # Bottom cobalt trilingual ribbon
    draw.rectangle((0, 1528 * S, w, 1730 * S), fill=cobalt)
    _center(draw, w // 2, 1564 * S, "ENGLISH  •  ESPAÑOL  •  KREYÒL AYISYEN", _font(28 * S, "sans_bold"), sun)
    _center(draw, w // 2, 1626 * S, "One idea. Three communities. Read & share in your language.", _font(27 * S, "serif_italic"), bone)
    _center(draw, w // 2, 1786 * S, "SAVE THIS ISSUE  •  @JAS305AICULTURE", _font(26 * S, "sans_bold"), coral)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.resize((W, H), Image.Resampling.LANCZOS).save(out_path, quality=95)


# ---------------------------------------------------------------------------
# STYLE 3 — CLEAN WHITEBOARD / DRAFTING BLUEPRINT (INDEX CARDS)
# ---------------------------------------------------------------------------
def render_style_03_whiteboard(out_path: Path) -> None:
    w, h = W * S, H * S
    paper = (242, 246, 244)
    grid = (218, 228, 222)
    forest = (22, 66, 56)
    mint = (196, 232, 218)
    butter = (254, 240, 184)
    peach = (255, 214, 198)
    sky = (206, 230, 250)
    ink = (26, 36, 33)

    img = Image.new("RGB", (w, h), paper)
    draw = ImageDraw.Draw(img)

    # Drafting graph paper
    for gx in range(0, w, 54 * S):
        draw.line((gx, 0, gx, h), fill=grid, width=2 * S)
    for gy in range(0, h, 54 * S):
        draw.line((0, gy, w, gy), fill=grid, width=2 * S)

    # Top hand-style marker badge
    draw.rounded_rectangle((84 * S, 124 * S, 470 * S, 186 * S), radius=14 * S, fill=butter, outline=ink, width=4 * S)
    _center(draw, 277 * S, 138 * S, "WHITEBOARD #01  •  305", _font(24 * S, "sans_bold"), ink)

    draw.text((84 * S, 224 * S), "How Local AI", font=_font(80 * S, "sans_bold"), fill=forest)
    # Yellow highlighter swipe under second line
    draw.rounded_rectangle((76 * S, 326 * S, 760 * S, 412 * S), radius=18 * S, fill=butter)
    draw.text((84 * S, 318 * S), "Actually Works", font=_font(80 * S, "sans_bold"), fill=ink)

    # Connected sticky-note cards with dashed arrows
    cards = [
        (88 * S, 466 * S, 992 * S, 680 * S, mint, "1. YOU TYPE OR SPEAK", "Your question stays inside an app on your laptop (Jan.ai, LM Studio, or Buzz)."),
        (88 * S, 746 * S, 992 * S, 960 * S, butter, "2. LOCAL MODEL THINKS", "Open weights (Qwen 3 or Llama) run on your CPU/GPU — no cloud call needed."),
        (88 * S, 1026 * S, 992 * S, 1240 * S, sky, "3. YOU GET THE ANSWER", "Drafts, summaries, translations & code stay editable in your own files."),
        (88 * S, 1306 * S, 992 * S, 1520 * S, peach, "4. WHEN TO USE CLOUD", "Need huge scale or team apps? That's when hybrid/custom AI makes sense."),
    ]
    for i, (x0, y0, x1, y1, col, head, body) in enumerate(cards):
        # Hard offset comic/note drop shadow
        draw.rounded_rectangle((x0 + 10 * S, y0 + 10 * S, x1 + 10 * S, y1 + 10 * S), radius=24 * S, fill=ink)
        draw.rounded_rectangle((x0, y0, x1, y1), radius=24 * S, fill=col, outline=ink, width=5 * S)
        # Tape strip at top center
        draw.rectangle((w // 2 - 70 * S, y0 - 16 * S, w // 2 + 70 * S, y0 + 14 * S), fill=(255, 255, 255), outline=ink, width=2 * S)
        draw.text((x0 + 44 * S, y0 + 36 * S), head, font=_font(34 * S, "sans_bold"), fill=ink)
        ly = y0 + 96 * S
        for line in _wrap(draw, body, _font(27 * S, "sans"), 810 * S)[:2]:
            draw.text((x0 + 44 * S, ly), line, font=_font(27 * S, "sans"), fill=ink)
            ly += 38 * S
        if i < len(cards) - 1:
            _dashed_line(draw, (w // 2, y1 + 12 * S), (w // 2, y1 + 56 * S), forest, width=6 * S, dash=10 * S, gap=8 * S)
            draw.polygon([(w // 2 - 14 * S, y1 + 48 * S), (w // 2 + 14 * S, y1 + 48 * S), (w // 2, y1 + 66 * S)], fill=forest)

    # Bottom simple takeaway pill
    draw.rounded_rectangle((88 * S, 1590 * S, 992 * S, 1732 * S), radius=28 * S, fill=forest)
    _center(draw, w // 2, 1620 * S, "SAVE THIS SKETCH  •  EN  |  ES  |  KREYÒL", _font(28 * S, "sans_bold"), butter)
    _center(draw, w // 2, 1668 * S, "Simple diagrams anyone in Miami can understand  •  @jas305aiculture", _font(23 * S, "sans"), paper)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.resize((W, H), Image.Resampling.LANCZOS).save(out_path, quality=95)


# ---------------------------------------------------------------------------
# NEW IDEA — "305 AI Q&A" (QUESTIONS-ONLY SERIES ABOUT AI & LLMs)
# ---------------------------------------------------------------------------
def render_style_04_ai_qa_series(out_path: Path) -> None:
    w, h = W * S, H * S
    bg = (18, 17, 24)
    card = (29, 27, 38)
    edge = (68, 62, 92)
    violet = (167, 139, 250)
    gold = (250, 204, 21)
    teal = (94, 234, 212)
    white = (248, 247, 252)
    muted = (176, 172, 194)

    img = Image.new("RGB", (w, h), bg)
    draw = ImageDraw.Draw(img)

    # Giant subtle watermark "?" behind
    _center(draw, w // 2 + 230 * S, 100 * S, "?", _font(640 * S, "serif_bold"), (26, 24, 35))

    # Series pill
    draw.rounded_rectangle((78 * S, 128 * S, 510 * S, 184 * S), radius=28 * S, fill=violet)
    _center(draw, 294 * S, 140 * S, "JAS305 Q&A  •  Q #01 OF 10", _font(22 * S, "sans_bold"), bg)

    # Huge Question Headline
    q_lines = ["Can an AI LLM", "really run without", "the internet?"]
    qy = 238 * S
    for line in q_lines:
        draw.text((78 * S, qy), line, font=_font(82 * S, "sans_bold"), fill=white)
        qy += 98 * S

    # Trilingual micro-question bar
    draw.rounded_rectangle((78 * S, 566 * S, w - 78 * S, 686 * S), radius=22 * S, fill=card, outline=edge, width=3 * S)
    draw.text((112 * S, 588 * S), "ES:  ¿Un modelo de IA puede funcionar sin internet?", font=_font(25 * S, "sans_bold"), fill=gold)
    draw.text((112 * S, 634 * S), "HT:  Èske yon modèl IA ka mache san entènèt?", font=_font(25 * S, "sans_bold"), fill=teal)

    # Direct Plain-English Answer Card
    draw.rounded_rectangle((78 * S, 738 * S, w - 78 * S, 1086 * S), radius=28 * S, fill=card, outline=violet, width=4 * S)
    draw.text((118 * S, 774 * S), "SHORT ANSWER:  YES — WITH A CATCH.", font=_font(30 * S, "sans_bold"), fill=violet)
    ans = (
        "Once you download an open-weight model (like Qwen 3 or Llama) onto your laptop, "
        "it runs locally with Wi-Fi off. The catch? Smaller laptops run smaller, faster models — "
        "so speed and memory depend on your RAM."
    )
    ay = 842 * S
    for line in _wrap(draw, ans, _font(30 * S, "sans"), 840 * S):
        draw.text((118 * S, ay), line, font=_font(30 * S, "sans"), fill=white)
        ay += 44 * S

    # Two follow-up poll / viewer prompt bubbles
    draw.text((78 * S, 1138 * S), "ASK US IN THE COMMENTS (EN • ES • KREYÒL):", font=_font(24 * S, "sans_bold"), fill=muted)

    polls = [
        ("A", "Wait — what IS a parameter (7B vs 70B)?", gold),
        ("B", "Why do AI models sometimes make things up?", teal),
        ("C", "What's the difference between an LLM & an Agent?", violet),
    ]
    py = 1194 * S
    for letter, qtxt, col in polls:
        draw.rounded_rectangle((78 * S, py, w - 78 * S, py + 104 * S), radius=22 * S, fill=card, outline=col, width=3 * S)
        draw.ellipse((110 * S, py + 24 * S, 166 * S, py + 80 * S), fill=col)
        _center(draw, 138 * S, py + 34 * S, letter, _font(28 * S, "sans_bold"), bg)
        draw.text((192 * S, py + 33 * S), qtxt, font=_font(28 * S, "sans_bold"), fill=white)
        py += 128 * S

    # CTA bar
    draw.rounded_rectangle((78 * S, 1612 * S, w - 78 * S, 1732 * S), radius=26 * S, fill=gold)
    _center(draw, w // 2, 1636 * S, "COMMENT A, B, OR C — WE ANSWER NEXT", _font(28 * S, "sans_bold"), bg)
    _center(draw, w // 2, 1682 * S, "@jas305aiculture  •  Independent AI & LLM Q&A Series", _font(22 * S, "sans_bold"), (58, 48, 12))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.resize((W, H), Image.Resampling.LANCZOS).save(out_path, quality=95)


def render_all_style_prototypes(out_dir: Path | None = None) -> dict[str, str]:
    target = out_dir or (Path(__file__).resolve().parents[1] / "ready-to-post" / "style-lab")
    target.mkdir(parents=True, exist_ok=True)
    paths = {
        "style_01_terminal": target / "style_01_neo_terminal.png",
        "style_02_magazine": target / "style_02_miami_magazine.png",
        "style_03_whiteboard": target / "style_03_whiteboard_sketch.png",
        "style_04_ai_qa": target / "style_04_ai_llm_qa_series.png",
    }
    render_style_01_terminal(paths["style_01_terminal"])
    render_style_02_magazine(paths["style_02_magazine"])
    render_style_03_whiteboard(paths["style_03_whiteboard"])
    render_style_04_ai_qa_series(paths["style_04_ai_qa"])
    return {k: str(v) for k, v in paths.items()}


if __name__ == "__main__":
    print(json.dumps(render_all_style_prototypes(), indent=2))
