"""Generate 3 distinct single-language voiced explainer MP4s (English, Español, Kreyòl Ayisyen)
for the same topic using Option 1 (305 Open AI Lab) Editorial Sand & Obsidian styling.

Each video has:
  - Fully localized headline, highlight, 4 diagram steps, Everyday/Dev paths, subtitle box & CTA
  - Matching neural voiceover (edge-tts) with automatic sidechain-ducked Latin bossa guitar bed
  - Broadcast loudness normalization (-16 LUFS target) and accessible .srt subtitle track
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess
from PIL import Image, ImageDraw

from diagram_studio import (
    ACCENT_GOLD,
    ACCENT_ORANGE,
    ACCENT_TEAL,
    BG_CREAM,
    CARD_BORDER,
    CARD_DARK,
    CARD_INNER,
    INK_BLACK,
    INK_MUTED,
    PEACH_HIGHLIGHT,
    PILL_WHITE,
    REEL_H,
    REEL_W,
    SCALE,
    TEXT_DIM,
    TEXT_LIGHT,
    _draw_centered_text,
    _draw_checkmark,
    _draw_cursor_tag,
    _draw_star5,
    _fit_font,
    _fmt_srt_time,
    _hex_to_rgb,
    _load_font,
    _paste_shadow_box,
    _text_width,
)
from latin_audio import generate_mild_latin_bossa_wav
from voiceover import (
    LEAD_IN_S,
    mix_voiceover_with_ducked_music,
    synthesize_voiceover_segments,
)

# Fully localized Pack 01 scripts (compliance-safe, neutral, zero risky claims)
PACK_01_LOCALIZED: dict[str, dict] = {
    "en": {
        "file_stem": "01_english",
        "lang_label": "ENGLISH",
        "badge_color": PILL_WHITE,
        "text_color": TEXT_LIGHT,
        "voice": "en-US-BrianNeural",
        "rate": "+6%",
        "pitch": "+1Hz",
        "kicker": "MIAMI BEACH  •  305 OPEN AI LAB  •  ENGLISH",
        "hook_title": "Run AI Free on Your Laptop",
        "hook_highlight": "Free Core Tools • MIT Open Source",
        "card_title": "Local-First AI Blueprint",
        "card_badge": "MIT & Apache-2.0 • Everyday + Dev Friendly",
        "steps": [
            ("01", "Open Hubs", "GitHub • SourceForge • Codeberg • xAI", "Open Access", "#7BAE7F"),
            ("02", "Easy Engine", "Jan.ai / LM Studio (No-Code) or Ollama", "Everyday + Dev", "#E07A5F"),
            ("03", "Open Weights", "Qwen 3 • Llama • Faster-Whisper Locally", "Local-First", "#E9C46A"),
            ("04", "Own Your Stack", "Self-host code & notes with Gitea (MIT)", "Miami 305", "#5B9BD5"),
        ],
        "everyday_cmd": "Everyday: Jan.ai or LM Studio — no coding required",
        "dev_cmd": "Dev CLI: ollama run qwen3  |  git clone (MIT)",
        "cta_text": "Save this guide • Comment \"LOCAL\" • Link in bio",
        "captions": [
            "Run local-first AI on your laptop with free core software.",
            "1. Explore GitHub, SourceForge, Codeberg & xAI open releases.",
            "2. Use Jan.ai / LM Studio (no code) or Ollama for developers.",
            "3. Run Qwen 3, Llama & Whisper locally to cut cloud reliance.",
            "4. Organize your own code & docs with MIT-licensed Gitea.",
            "Save this guide & comment \"LOCAL\" — links in @305openai bio.",
        ],
        "voice_script": [
            "Hey Miami! Welcome to 305 Open AI Lab. Here is how to run AI tools right on your own laptop — with free core open-source software!",
            "Step one: explore independent hubs like GitHub, SourceForge, Codeberg, and xAI public releases — no single vendor lock-in.",
            "Step two: pick your path. Everyday users love Jan.ai or LM Studio with no coding needed, while developers can launch Ollama in seconds.",
            "Step three: download open weights like Qwen 3, Llama, or Faster-Whisper to process text and audio locally and cut down cloud reliance.",
            "And step four: organize your own code and notes locally with MIT-licensed Gitea. Simple, practical, and built for you!",
            "Save this blueprint right now, drop LOCAL in the comments, and explore the starter links in our bio at 305 Open AI Lab!",
        ],
    },
    "es": {
        "file_stem": "02_spanish",
        "lang_label": "ESPAÑOL",
        "badge_color": ACCENT_GOLD,
        "text_color": ACCENT_GOLD,
        "voice": "es-US-AlonsoNeural",
        "rate": "+5%",
        "pitch": "+1Hz",
        "kicker": "MIAMI BEACH  •  305 OPEN AI LAB  •  ESPAÑOL",
        "hook_title": "Usa IA Gratis en Tu Laptop",
        "hook_highlight": "Software Base Gratis • Código Abierto MIT",
        "card_title": "Mapa de IA Local y Abierta",
        "card_badge": "MIT y Apache-2.0 • Para Todos y Programadores",
        "steps": [
            ("01", "Plataformas Abiertas", "GitHub • SourceForge • Codeberg • xAI", "Acceso Libre", "#7BAE7F"),
            ("02", "Motor Fácil", "Jan.ai / LM Studio (Sin Código) u Ollama", "Todos + Dev", "#E07A5F"),
            ("03", "Modelos Abiertos", "Qwen 3 • Llama • Faster-Whisper en tu PC", "Uso Local", "#E9C46A"),
            ("04", "Tu Propio Control", "Organiza código y notas con Gitea (MIT)", "Miami 305", "#5B9BD5"),
        ],
        "everyday_cmd": "Sin código: Jan.ai o LM Studio — fácil en tu PC",
        "dev_cmd": "Dev CLI: ollama run qwen3  |  git clone (MIT)",
        "cta_text": "Guarda esto • Comenta \"LOCAL\" • Link en bio",
        "captions": [
            "Usa IA local en tu laptop con software base gratuito.",
            "1. Explora GitHub, SourceForge, Codeberg y código abierto xAI.",
            "2. Usa Jan.ai / LM Studio (sin código) u Ollama para devs.",
            "3. Corre Qwen 3, Llama y Whisper local para depender menos de la nube.",
            "4. Guarda tu código y guías en Gitea (licencia MIT) en tu PC.",
            "Guarda esta guía y comenta \"LOCAL\" — enlaces en @305openai.",
        ],
        "voice_script": [
            "¡Hola Miami! Bienvenidos a 305 Open AI Lab. Así puedes usar herramientas de inteligencia artificial en tu propia laptop, con software base gratuito.",
            "Paso uno: explora plataformas independientes como GitHub, SourceForge, Codeberg y lanzamientos públicos de xAI, sin depender de un solo proveedor.",
            "Paso dos: elige tu camino. Si no programas, usa Jan.ai o LM Studio en pocos clics. Si desarrollas, inicia Ollama en segundos.",
            "Paso tres: prueba modelos abiertos como Qwen 3, Llama o Faster-Whisper directamente en tu computadora para reducir costos en la nube.",
            "Y paso cuatro: organiza tu propio código y notas de forma local con Gitea, bajo licencia MIT. Simple, práctico y listo para empezar.",
            "Guarda esta guía hoy mismo, comenta LOCAL y revisa todos los enlaces en nuestra bio de 305 Open AI Lab.",
        ],
    },
    "ht": {
        "file_stem": "03_creole",
        "lang_label": "KREYÒL",
        "badge_color": ACCENT_TEAL,
        "text_color": ACCENT_TEAL,
        # Note: edge-tts has no native ht-HT voice; Meta mms-tts-hat is CC-BY-NC-4.0 (non-commercial).
        # fr-FR-HenriNeural is used as a clearly documented phonetic demo voice alongside native Kreyòl text.
        "voice": "fr-FR-HenriNeural",
        "rate": "+0%",
        "pitch": "+0Hz",
        "kicker": "MIAMI BEACH  •  305 OPEN AI LAB  •  KREYÒL AYISYEN",
        "hook_title": "Sèvi ak IA Gratis sou Laptop Ou",
        "hook_highlight": "Lojisyèl Baz Gratis • Kòd Ouvè MIT",
        "card_title": "Plan IA Lokal pou Tout Moun",
        "card_badge": "MIT & Apache-2.0 • San Kòd + Devlopè",
        "steps": [
            ("01", "Platfòm Ouvè", "GitHub • SourceForge • Codeberg • xAI", "Aksè Lib", "#7BAE7F"),
            ("02", "Motè Fasil", "Jan.ai / LM Studio (San Kòd) oswa Ollama", "Tout + Dev", "#E07A5F"),
            ("03", "Modèl Ouvè", "Qwen 3 • Llama • Faster-Whisper sou PC w", "Lokal", "#E9C46A"),
            ("04", "Pwòp Kontwòl Ou", "Jere kòd ak nòt ou ak Gitea (MIT)", "Miami 305", "#5B9BD5"),
        ],
        "everyday_cmd": "San kòd: Jan.ai oswa LM Studio — fasil sou PC w",
        "dev_cmd": "Dev CLI: ollama run qwen3  |  git clone (MIT)",
        "cta_text": "Anrejistre sa • Kòmante \"LOCAL\" • Lyen nan bio",
        "captions": [
            "Sèvi ak IA lokal sou laptop ou ak lojisyèl baz gratis.",
            "1. Eksplore GitHub, SourceForge, Codeberg ak pwojè ouvè xAI.",
            "2. Sèvi ak Jan.ai / LM Studio (san kòd) oswa Ollama pou dev.",
            "3. Kouri Qwen 3, Llama ak Whisper lokal pou redwi frè entènèt.",
            "4. Kenbe kòd ak dokiman w yo sou Gitea (lisans MIT) lakay ou.",
            "Anrejistre gid sa a epi kòmante \"LOCAL\" — lyen nan @305openai.",
        ],
        "voice_script": [
            "Bonjou Miami! Byenveni nan 305 Open AI Lab. Men kijan pou w kouri zouti entèlijans atifisyèl sou pwòp laptop ou, ak lojisyèl baz gratis.",
            "Premye etap: eksplore platfòm ouvè tankou GitHub, SourceForge, Codeberg, ak pwojè piblik xAI yo.",
            "Dezyèm etap: chwazi chemen pa w. Si w pa kode, sèvi ak Jan.ai oswa LM Studio. Si w se devlopè, kòmanse ak Ollama.",
            "Twazyèm etap: telechaje modèl ouvè tankou Qwen 3, Llama, oswa Faster-Whisper pou travay lokalman epi redwi frè sou entènèt.",
            "Katriyèm etap: òganize pwòp kòd ak nòt ou yo ak Gitea, anba lisans MIT. Senp, pratik, epi fasil pou aprann.",
            "Anrejistre gid sa a jodi a, kòmante LOCAL, epi gade tout lyen yo nan bio 305 Open AI Lab!",
        ],
    },
}


def _render_single_lang_frame(spec: dict, visible_steps: int, show_cta: bool, stage_idx: int) -> Image.Image:
    w, h = REEL_W * SCALE, REEL_H * SCALE
    img = Image.new("RGBA", (w, h), (*BG_CREAM, 255))
    draw = ImageDraw.Draw(img)

    f_kicker = _load_font(20 * SCALE, "bold")
    kw = _text_width(draw, spec["kicker"], f_kicker) + 48 * SCALE
    kx0 = (w - kw) // 2
    draw.rounded_rectangle((kx0, 120 * SCALE, kx0 + kw, 166 * SCALE), radius=23 * SCALE, fill=PILL_WHITE, outline=(214, 208, 198), width=2 * SCALE)
    _draw_centered_text(draw, w // 2, 130 * SCALE, spec["kicker"], f_kicker, ACCENT_ORANGE)

    f_title = _fit_font(draw, spec["hook_title"], 58 * SCALE, "bold", 940 * SCALE)
    _draw_centered_text(draw, w // 2, 190 * SCALE, spec["hook_title"], f_title, INK_BLACK)

    f_hl = _fit_font(draw, spec["hook_highlight"], 29 * SCALE, "bold", 900 * SCALE)
    hw = _text_width(draw, spec["hook_highlight"], f_hl)
    hx0 = (w - hw) // 2 - 18 * SCALE
    draw.rounded_rectangle((hx0, 276 * SCALE, hx0 + hw + 36 * SCALE, 326 * SCALE), radius=14 * SCALE, fill=PEACH_HIGHLIGHT)
    _draw_centered_text(draw, w // 2, 278 * SCALE, spec["hook_highlight"], f_hl, INK_BLACK)

    # Central Obsidian diagram board
    cx0, cy0, cx1, cy1 = 72 * SCALE, 360 * SCALE, w - 72 * SCALE, 1468 * SCALE
    _paste_shadow_box(img, (cx0, cy0, cx1, cy1), 32 * SCALE, CARD_DARK, blur=24, offset_y=14, shadow_alpha=68)
    draw = ImageDraw.Draw(img)

    f_ct = _fit_font(draw, spec["card_title"], 32 * SCALE, "bold", 860 * SCALE)
    _draw_centered_text(draw, w // 2, cy0 + 30 * SCALE, spec["card_title"], f_ct, TEXT_LIGHT)
    f_bs = _load_font(19 * SCALE, "semibold")
    rb_w = _text_width(draw, spec["card_badge"], f_bs)
    rb_x = (w - (rb_w + 30 * SCALE)) // 2
    _draw_star5(draw, rb_x + 10 * SCALE, cy0 + 90 * SCALE, 9 * SCALE, ACCENT_GOLD)
    draw.text((rb_x + 28 * SCALE, cy0 + 76 * SCALE), spec["card_badge"], font=f_bs, fill=ACCENT_GOLD)

    steps = spec["steps"]
    node_y0 = cy0 + 138 * SCALE
    row_h = 180 * SCALE
    for idx, (num, title, detail, tag, color_hex) in enumerate(steps):
        ny = node_y0 + idx * row_h
        active = idx < visible_steps
        box_fill = CARD_INNER if active else (26, 25, 23)
        border_col = _hex_to_rgb(color_hex) if active else CARD_BORDER

        if idx < len(steps) - 1:
            line_col = ACCENT_ORANGE if idx + 1 < visible_steps else CARD_BORDER
            draw.line((cx0 + 84 * SCALE, ny + 124 * SCALE, cx0 + 84 * SCALE, ny + row_h + 10 * SCALE), fill=line_col, width=5 * SCALE)

        draw.rounded_rectangle((cx0 + 40 * SCALE, ny, cx1 - 40 * SCALE, ny + 136 * SCALE), radius=20 * SCALE, fill=box_fill, outline=border_col, width=3 * SCALE)
        ccx, ccy, cr = cx0 + 84 * SCALE, ny + 68 * SCALE, 25 * SCALE
        draw.ellipse((ccx - cr, ccy - cr, ccx + cr, ccy + cr), fill=border_col if active else CARD_DARK, outline=border_col, width=3 * SCALE)
        if active:
            _draw_checkmark(draw, ccx, ccy, 18 * SCALE, INK_BLACK, 4 * SCALE)
        else:
            _draw_centered_text(draw, ccx, ccy - 15 * SCALE, num, _load_font(21 * SCALE, "bold"), TEXT_DIM)

        draw.text((cx0 + 128 * SCALE, ny + 22 * SCALE), title, font=_load_font(26 * SCALE, "bold"), fill=TEXT_LIGHT if active else TEXT_DIM)
        draw.text((cx0 + 128 * SCALE, ny + 72 * SCALE), detail, font=_load_font(21 * SCALE, "regular"), fill=TEXT_LIGHT if active else (105, 100, 94))
        if active:
            _draw_cursor_tag(draw, cx1 - 238 * SCALE, ny - 14 * SCALE, tag, _hex_to_rgb(color_hex), _load_font(17 * SCALE, "bold"))

    by0 = cy1 - 208 * SCALE
    draw.rounded_rectangle((cx0 + 40 * SCALE, by0, cx1 - 40 * SCALE, by0 + 76 * SCALE), radius=15 * SCALE, fill=CARD_INNER, outline=CARD_BORDER, width=2 * SCALE)
    draw.text((cx0 + 58 * SCALE, by0 + 23 * SCALE), spec["everyday_cmd"], font=_load_font(19 * SCALE, "semibold"), fill=TEXT_LIGHT)

    dy0 = by0 + 92 * SCALE
    draw.rounded_rectangle((cx0 + 40 * SCALE, dy0, cx1 - 40 * SCALE, dy0 + 76 * SCALE), radius=15 * SCALE, fill=(14, 14, 13), outline=CARD_BORDER, width=2 * SCALE)
    draw.text((cx0 + 58 * SCALE, dy0 + 23 * SCALE), spec["dev_cmd"], font=_load_font(19 * SCALE, "mono"), fill=ACCENT_GOLD)

    # Large, clean, high-contrast single-language subtitle card (AAA WCAG contrast)
    sub_text = spec["captions"][stage_idx]
    sx0, sy0, sx1, sy1 = 72 * SCALE, 1506 * SCALE, w - 72 * SCALE, 1656 * SCALE
    _paste_shadow_box(img, (sx0, sy0, sx1, sy1), 24 * SCALE, CARD_DARK, blur=16, offset_y=10, shadow_alpha=55)
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle((sx0, sy0, sx1, sy1), radius=24 * SCALE, outline=ACCENT_ORANGE if show_cta else CARD_BORDER, width=3 * SCALE)

    f_badge = _load_font(18 * SCALE, "bold")
    bw = _text_width(draw, spec["lang_label"], f_badge) + 36 * SCALE
    draw.rounded_rectangle((sx0 + 28 * SCALE, sy0 + 48 * SCALE, sx0 + 28 * SCALE + bw, sy0 + 102 * SCALE), radius=14 * SCALE, fill=spec["badge_color"])
    _draw_centered_text(draw, sx0 + 28 * SCALE + bw // 2, sy0 + 61 * SCALE, spec["lang_label"], f_badge, INK_BLACK)

    max_sub_w = (sx1 - 32 * SCALE) - (sx0 + 48 * SCALE + bw)
    f_sub = _fit_font(draw, sub_text, 25 * SCALE, "semibold", max_sub_w)
    draw.text((sx0 + 48 * SCALE + bw, sy0 + 56 * SCALE), sub_text, font=f_sub, fill=spec["text_color"])

    # Bottom safe-zone CTA / ecosystem strip
    if show_cta:
        draw.rounded_rectangle((72 * SCALE, 1692 * SCALE, w - 72 * SCALE, 1784 * SCALE), radius=22 * SCALE, fill=ACCENT_ORANGE)
        _draw_centered_text(draw, w // 2, 1719 * SCALE, spec["cta_text"], _load_font(26 * SCALE, "bold"), PILL_WHITE)
    else:
        _draw_centered_text(
            draw,
            w // 2,
            1720 * SCALE,
            "305 Open AI Lab  •  @aidynamicspro  •  @racepreview  •  @building.innovation  •  @305business",
            _load_font(18 * SCALE, "semibold"),
            INK_MUTED,
        )

    return img.convert("RGB").resize((REEL_W, REEL_H), Image.Resampling.LANCZOS)


def render_language_video(lang: str, out_dir: Path, fps: int = 30) -> dict[str, object]:
    spec = PACK_01_LOCALIZED[lang]
    lang_dir = out_dir / spec["file_stem"]
    lang_dir.mkdir(parents=True, exist_ok=True)

    stage_specs = [(0, False), (1, False), (2, False), (3, False), (4, False), (4, True)]
    keyframes = [_render_single_lang_frame(spec, vis, cta, i) for i, (vis, cta) in enumerate(stage_specs)]

    fake_topic = {"keyword": "LOCAL", "cta_slide": {"keyword": "LOCAL"}, "reel": {"voice_script": spec["voice_script"]}}
    voice_segs, stage_durations, scripts = synthesize_voiceover_segments(
        fake_topic,
        work_dir=lang_dir / "_voice",
        voice=spec["voice"],
        rate=spec["rate"],
        pitch=spec["pitch"],
        fallback_durations=[4.5, 4.5, 4.5, 4.5, 4.5, 4.8],
    )
    (lang_dir / f"script_{lang}.txt").write_text("\n".join(scripts) + "\n", encoding="utf-8")

    total_duration = sum(stage_durations)
    music_wav = lang_dir / f"music_{lang}.wav"
    generate_mild_latin_bossa_wav(music_wav, duration_s=total_duration, bpm=84.0)

    mix_wav = lang_dir / f"mix_{lang}.wav"
    mix_voiceover_with_ducked_music(voice_segs, stage_durations, music_wav, mix_wav)

    # Write matching accessible SRT
    srt_entries: list[str] = []
    t_cur = 0.0
    max_cps = 0.0
    for idx, (cap_text, dur_s) in enumerate(zip(spec["captions"], stage_durations), start=1):
        srt_entries.append(f"{idx}\n{_fmt_srt_time(t_cur)} --> {_fmt_srt_time(t_cur + dur_s)}\n{cap_text}\n")
        max_cps = max(max_cps, len(cap_text) / dur_s)
        t_cur += dur_s
    (lang_dir / f"subtitles_{lang}.srt").write_text("\n".join(srt_entries), encoding="utf-8")

    mp4_path = out_dir / f"video_{spec['file_stem']}_305_open_ai_lab.mp4"
    cmd = [
        "ffmpeg", "-y", "-nostats", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{REEL_W}x{REEL_H}", "-r", str(fps), "-i", "-",
        "-i", str(mix_wav),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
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
                    proc.stdin.write(Image.blend(prev_img, curr_img, (f_i + 1) / float(fade_frames)).tobytes())
                else:
                    proc.stdin.write(curr_bytes)
    finally:
        proc.stdin.close()
        if proc.wait() != 0:
            raise RuntimeError(f"FFmpeg failed for {lang}")

    return {
        "lang": lang,
        "voice": spec["voice"],
        "mp4": str(mp4_path),
        "duration_s": round(total_duration, 2),
        "size_mb": round(mp4_path.stat().st_size / (1024 * 1024), 2),
        "max_srt_cps": round(max_cps, 1),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Render English, Spanish, and Haitian Creole voiced explainer examples.")
    parser.add_argument(
        "--out",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "ready-to-post" / "language-examples-pack01",
    )
    args = parser.parse_args()
    results = [render_language_video(lang, args.out) for lang in ("en", "es", "ht")]
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
