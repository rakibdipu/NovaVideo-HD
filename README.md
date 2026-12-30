# 🎬 NovaVideo Studio HD v2.0

> **Autonomous End-to-End High-Definition (1080p/4K) AI Video Production Studio.**
> 100% free, open-source, and zero-API-key pipeline for creating short-form Reels/Shorts (30–60s) and long-form videos (2–3 min) in both English and Bengali.

---

## 🌟 Key Features (v2.0)

### 1. Flexible Video Durations
- **📱 Reel / Short (30–60 sec):** 6–8 fast-paced scenes optimized for Instagram Reels, TikTok, and YouTube Shorts.
- **🎬 Long-Form Video (2–3 min):** 16–22 detailed scenes with intro, structured chapters, explanations, and outro for YouTube.
- **⚡ Quick Teaser (15–25 sec):** 3–4 punchy scenes for announcements and teasers.
- **📝 Custom Script:** Paste any script line by line to automatically generate a matching scene sequence.

### 2. Smart Multi-Tier Image Sourcing
- **User Custom Images:** Point to your own image folder to auto-crop, fit, and animate your photos.
- **Online AI Visuals:** Generates stylized artwork via Pollinations AI (Flux & Turbo).
- **Wikimedia Commons Stock:** Automatically falls back to real-world high-resolution stock photos (nature, wildlife, history, science) when AI rate limits apply.
- **10-Style Procedural HD Canvas:** Generates procedural canvas art offline using Pillow + NumPy when no internet connection is available.

### 3. Visual Art Styles (10)
1. 🎬 **Cinematic 8K Realism** — 35mm film aesthetic, anamorphic flare, volumetric lighting.
2. 🌸 **Anime & Aesthetic (Shinkai / Ghibli)** — Vibrant skies, painterly clouds, warm highlights.
3. ⚡ **Cyberpunk & Sci-Fi Neon** — Electric cyan and magenta neon accents.
4. 🧸 **3D Animation (Pixar / Unreal 5)** — Soft studio lighting and clean stylized 3D look.
5. 📜 **National Geographic Documentary** — Natural-light editorial documentary photography.
6. 📻 **Vintage & Retro 70s Film** — Warm Kodachrome tones with subtle film grain.
7. 💥 **Comic Book & Graphic Novel** — Bold outlines with halftone texture patterns.
8. 🎨 **Watercolor & Oil Painting** — Textured painterly brush aesthetics.
9. 🌑 **Dark Fantasy & Gothic Mystery** — Chiaroscuro shadows, atmospheric fog, moody contrast.
10. 📐 **Clean Modern Minimalist** — Crisp vector-style geometry and pastel palettes.

### 4. Animated Subtitle Styles (7, ASS)
- ✨ **Alex Hormozi Viral Gold** — Bold yellow with black outline and drop shadow.
- ⚡ **Cyberpunk Neon Cyan** — Glowing electric cyan text.
- ⚪ **Cinematic Clean White** — Crisp minimalist white typography.
- 🔥 **Fire Coral Red** — High-energy coral red captions.
- 🍏 **Matrix & Anime Green** — Neon green glow aesthetic.
- 🔮 **Sunset Violet / Lavender** — Soft pastel pink/lavender styling.
- ⬛ **High Contrast Boxed** — Bright yellow text on a solid dark caption box.

### 5. Harmonic BGM Moods (6)
- 🌌 **Ambient Cinematic Pad** — Deep space and reflective storytelling.
- ⚡ **Cyber Synthwave** — AI, coding, and futuristic topics.
- ☕ **Lofi Chill Beat** — Lifestyle, travel, and calm vlogs.
- 🏆 **Epic & Heroic Inspiration** — Motivational and milestone stories.
- 🕵️ **Suspense & Mystery Drone** — Thrillers, mysteries, and investigative topics.
- 🌿 **Serene Acoustic Nature** — Wildlife, landscapes, and relaxing visuals.

---

## 🚀 Quick Start

### 1. Launch the Web Studio (UI Dashboard)
```bash
./start_studio.sh
```
Then open **`http://localhost:7860`** in your browser.

### 2. Generate Videos via CLI

**30–60s English Anime Reel:**
```bash
./run.sh --topic "The Hidden Dragon Spirit of Tokyo" --lang en --duration reel --visual-style anime --bgm-style lofi_chill --sub-style neon_green
```

**2–3 min Long-Form Documentary (16:9):**
```bash
./run.sh --topic "The Most Mysterious Black Holes in the Universe" --lang en --duration long --visual-style cinematic --ratio 16:9
```

**Cyberpunk AI Reel:**
```bash
./run.sh --topic "The Future of Artificial Intelligence in 2026" --lang en --duration reel --visual-style cyberpunk --bgm-style synthwave_cyber --sub-style cyberpunk_cyan
```

**Bengali Reel (supported natively):**
```bash
./run.sh --topic "The Royal Bengal Tiger of Sundarbans" --lang bn --duration reel --visual-style documentary --bgm-style serene_nature
```

**Using Your Own Photos:**
```bash
./run.sh --topic "My Travel Story" --lang en --images-dir /path/to/my/photos
```

---

## 💻 CPU & Memory Optimization
- **Multi-threading:** Automatically utilizes available CPU cores (no dedicated GPU required).
- **Smart Caching:** Reuses generated/fetched images for identical prompts.
- **Auto-Cleanup:** Removes temporary render artifacts after each run to keep memory and disk usage low.
