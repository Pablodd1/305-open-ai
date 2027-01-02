# Jas305 AI Culture — Free-Core Local AI, Verified Open-Source Guide & Minimalist Diagram Studio 🌴

> **MIT-Licensed Repository • Local-First Guides • Humanized Voice + Mild Latin Bossa Audio • Built in Miami Beach (`305`)**
> **Public Repository:** [https://github.com/Pablodd1/305-open-ai](https://github.com/Pablodd1/305-open-ai) | **Web Hub (GitHub Pages):** [https://pablodd1.github.io/305-open-ai/](https://pablodd1.github.io/305-open-ai/) | **Instagram / Threads:** @jas305aiculture *(formerly 305 Open AI Lab)* | **YouTube:** Permanently Closed *(no replacement channel)*

Many teams compare paid cloud subscriptions against running **MIT and Apache-2.0 open-source AI models locally for $0**—privately, offline, and without sending personal or business data to third-party servers.

This open-source repository provides:
1. **A Plain-English Directory of Free Local AI Tools** (with both **1-Click No-Code Apps** for everyday users and **CLI / Docker Stacks** for developers).
2. **A Guide to GitHub & Independent Open-Source Code Hubs** (**SourceForge**, **Codeberg**, **Gitea**, **Hugging Face**, and **xAI public releases's Origin & Grok Build** open-source releases).
3. **An Automated "305 Trilingual" Minimalist Diagram Content Factory (`src/`)** that generates `1080×1440` (`3:4`) diagram carousels and `1080×1920` (`9:16`) step-by-step animated diagram explanation videos featuring synced **English • Español • Kreyòl Ayisyen** Miami subtitle bars, **3 standalone localized captions + 1 unified trilingual caption** (with 2026 5-hashtag SEO sets), `.srt` tracks, and **very mild procedural Latin / bossa acoustic guitar music** (`0` copyright risk).

---

## 🧭 1. Run Free Local AI Today (Everyday Users vs. Developers)

| What You Want to Do | Everyday User (No Coding — Desktop App) | Developer / Builder (CLI & Self-Hosted) | Verified License |
| :--- | :--- | :--- | :--- |
| **Local AI Chat on Your Laptop** | [**LM Studio**](https://lmstudio.ai) *(Proprietary Freeware; internal biz OK)* or [**Jan.ai**](https://github.com/janhq/jan) *(Apache-2.0)* | [**Ollama**](https://github.com/ollama/ollama) (`ollama run qwen3`) + [**Open WebUI**](https://github.com/open-webui/open-webui) *(branding clause >50 users)* | **MIT** (Ollama) / **Apache-2.0** (Jan) |
| **Transcribe Meetings, Audio & Video** | [**Buzz**](https://github.com/chidiwilliams/buzz) *(MIT desktop speech-to-text)* | [**Faster-Whisper**](https://github.com/SYSTRAN/faster-whisper) (`distil-large-v3`) | **MIT** |
| **Local Workflows & Automation** | [**n8n**](https://github.com/n8n-io/n8n) *(internal use OK; no hosted workflow SaaS)* | n8n + Ollama + [**AnythingLLM**](https://github.com/Mintplex-Labs/anything-llm) | **SUL** (n8n) / **MIT** (AnythingLLM) |
| **Visuals, 3D & Video** | [**ComfyUI**](https://github.com/Comfy-Org/ComfyUI) *(GPL-3.0)* & [**Blender**](https://www.blender.org) *(GPL)* | [**FLUX.1-schnell**](https://github.com/black-forest-labs/flux) *(Apache-2.0; `dev` is non-commercial)* + FFmpeg | **GPL-3.0** / **Apache-2.0** |
| **Host Your Own Code & Docs** | [**Codeberg.org**](https://codeberg.org) / [**SourceForge**](https://sourceforge.net) | [**Gitea**](https://github.com/go-gitea/gitea) (self-hosted in 1 binary) | **MIT** (Gitea) |
| **AI Coding & Agentic Repos** | Desktop AI editors connected to local Ollama | [**xAI Grok Build**](https://github.com/xai-org/grok-build) & **Grok-1** | **Apache-2.0** |
| **Fast Local Search & Web Analytics** | Self-hosted dashboard templates | [**Meilisearch**](https://github.com/meilisearch/meilisearch) *(MIT core / BSL-1.1 EE)* & [**Umami**](https://github.com/umami-software/umami) *(MIT)* | **MIT core** / **MIT** |

---

## 🌐 2. Beyond GitHub: Open-Source & Agentic Repository Hubs

Don't rely on a single platform. Every tool and template in this project is **MIT-licensed** and designed to mirror cleanly across:
- **GitHub** ([`https://github.com/Pablodd1/305-open-ai`](https://github.com/Pablodd1/305-open-ai)) — Main developer discovery & star graph.
- **Origin & xAI Open Source (`xai-org` / `Grok Build` / `Grokipedia`)** — Third-party Apache-2.0 agent-era Git & open-weights releases (`grok-1`, `grok-build`).
- **SourceForge (`sourceforge.net`)** — Classic open-source powerhouse (founded 1999) with direct desktop downloads for non-coders and automatic GitHub sync.
- **Codeberg (`codeberg.org`)** — Non-profit open-source Git host powered by Forgejo, dedicated strictly to free/open-source licenses (MIT, Apache, GPL).
- **Gitea (`gitea.com`)** — MIT-licensed self-hosted Git platform you can run on your own local server or Miami VPS.
- **Hugging Face (`huggingface.co`)** — Open-weights hub for downloading free local models (`Qwen`, `Llama`, `DeepSeek`, `Mistral`, `Whisper`, `Flux`).

---

## 🎨 3. Quick Start — Minimalist Diagram Carousel & Mild Latin Video Generator

Generate crisp `1080×1440` (`3:4`) minimalist diagram carousels and `1080×1920` (`9:16`) silent animated diagram reels with gentle procedural Latin bossa guitar audio:

```powershell
# Render a full 3:4 carousel + 9:16 animated diagram reel + mild Latin WAV/MP4 from any topic JSON:
python src/diagram_studio.py --topic topics/01_free_local_ai_stack.json --out outputs/01_free_local_ai_stack
```

### Output Structure
- `outputs/<slug>/carousel/slide_01_cover.png` ... — High-resolution `1080×1440` (`3:4`) minimalist warm-cream + dark-architecture-card carousel slides with `EN / ES / HT` trilingual ribbons.
- `outputs/<slug>/reel_<slug>.mp4` — `1080×1920` (`9:16`) H.264 + AAC animated diagram explanation video with synced **305 Trilingual Subtitle Card (`EN • ES • HT`)** and mild nylon-string Latin bossa background audio (`-21.7 dBFS`).
- `outputs/<slug>/caption_trilingual_305.txt` — Unified Miami `EN + ES + KREYÒL` caption (plus `caption_01_english.txt`, `caption_02_espanol.txt`, `caption_03_kreyol.txt`, and `caption_youtube.txt`, each obeying 2026's 5-hashtag classification cap).
- `outputs/<slug>/subtitles_en.srt`, `subtitles_es.srt`, `subtitles_ht.srt` — Time-synced closed-caption tracks for YouTube Multi-Language Subtitles.
- See [`TRILINGUAL_MIAMI_STRATEGY.md`](./TRILINGUAL_MIAMI_STRATEGY.md) for the full Miami `EN / ES / HT` retention & hashtag research study.
- See [`POSTING_CALENDAR_30_DAYS.md`](./POSTING_CALENDAR_30_DAYS.md) for the 30-day account-safe rollout across all **10 trilingual topic packs (`topics/01_*.json` – `topics/10_*.json`)**.
- Mirror to GitHub, Codeberg, SourceForge & self-hosted Gitea with [`scripts/mirror_sync.ps1`](./scripts/mirror_sync.ps1) (`.\scripts\mirror_sync.ps1 -DryRun`).

---

## 🔗 4. Miami Beach AI & 3D Builder Ecosystem (Backlinks & Projects)

Created in **Miami Beach, FL (`305`)** by **Jasmel Acosta** ([`@jasmelacosta`](https://www.instagram.com/jasmelacosta/) | [YouTube `@jasmelacosta3420`](https://www.youtube.com/@jasmelacosta3420)) and the **AI Dynamic Pro** engineering ecosystem:

- **AI Dynamic Pro / AI Dynamics** — Enterprise & SMB AI Systems: [https://www.aidynamic.pro](https://www.aidynamic.pro) | [https://aidynamics.art](https://aidynamics.art) | IG [`@aidynamicspro`](https://www.instagram.com/aidynamicspro/)
- **RacePath3D — 3D Race Preview & Course Reconnaissance** — 3D marathon, half-marathon & triathlon elevation reconnaissance: IG [`@racepreview`](https://www.instagram.com/racepreview/) | YouTube [`@Cuasarx2`](https://www.youtube.com/@Cuasarx2) | Endurance Lab [https://apexstridelab.com](https://apexstridelab.com) ([`@apexstridelab`](https://www.instagram.com/apexstridelab/), [`@miamiendurancetesting`](https://www.instagram.com/miamiendurancetesting/))
- **Building Innovation AI (3D Structural & Property AI)** — [https://buildingapp.us](https://buildingapp.us) | [https://www.building-innovation.us](https://www.building-innovation.us) | IG [`@building.innovation`](https://www.instagram.com/building.innovation/)
- **CEDEXX** — Healthcare & Operations Intelligence: [https://www.cedexx.net](https://www.cedexx.net) | IG [`@cedexx`](https://www.instagram.com/cedexx/) | YouTube [`@Cedexx-bettercare`](https://www.youtube.com/@Cedexx-bettercare)
- **AI Medical Scribers (AIMS)** — Ambient Clinical Documentation AI: [https://aimedicalscriber.com](https://aimedicalscriber.com) | [https://aiscribers.com](https://aiscribers.com) | IG [`@aiscribers`](https://www.instagram.com/aiscribers/)
- **Miami Beach Medical Billing (MBMB)** — Revenue Cycle & Medical Billing: [https://medicalbillingmb.com](https://medicalbillingmb.com) | IG [`@medicalbillingmiami`](https://www.instagram.com/medicalbillingmiami/) | YouTube [`@MiamiBeachMB`](https://www.youtube.com/@MiamiBeachMB)
- **HotelRateIntel** — Hospitality Rate & Competitive Intelligence: [https://hotelrateintel.com](https://hotelrateintel.com) | IG [`@hotelrateintel`](https://www.instagram.com/hotelrateintel/)
- **305 Business** — Miami Business Formation & Growth: [https://305business.llc](https://305business.llc) | IG [`@305business`](https://www.instagram.com/305business/)

---

## 📄 License & Independence Disclaimer

Released under the [**MIT License**](./LICENSE) — free for commercial, personal, educational, and local use.

> **Disclaimer:** **Jas305 AI Culture** is an independent educational community project based in Miami Beach, FL. It is **not affiliated with, sponsored by, or endorsed by** OpenAI, Inc., xAI, Microsoft, GitHub, SourceForge, Codeberg, or any other listed third-party organization. All product names and trademarks belong to their respective owners. Guides are informational only and do not constitute legal, medical, regulatory, or financial compliance advice; always review software licenses and organizational policies before deployment.
