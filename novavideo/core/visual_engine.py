import hashlib
import json
import os
import random
import re
import shutil
import subprocess
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from novavideo.config import CACHE_DIR, FFMPEG_BIN, VISUAL_STYLES


class VisualEngine:
    """
    Multi-Source High-Definition Visual Engine & Cinematic Camera Animator.
    Supports:
    1. User Custom Images (local file or URL)
    2. Online AI Generation with 10 Visual Styles (Pollinations Flux & Turbo)
    3. Open Web Stock Search (Wikimedia Commons / Wikipedia)
    4. 10 Style-Matched Procedural HD Canvas Generators (Offline Fallback)
    """

    @classmethod
    def get_or_generate_image(
        cls,
        prompt: str,
        width: int = 1080,
        height: int = 1920,
        output_path: Optional[Path] = None,
        use_ai: bool = True,
        visual_style: str = "cinematic",
        custom_image_path: Optional[str] = None,
    ) -> Path:
        """
        Retrieves or generates a high-definition visual for the scene.
        """
        if output_path is None:
            cache_key = hashlib.sha256(f"{prompt}_{visual_style}_{width}x{height}".encode()).hexdigest()[:16]
            output_path = CACHE_DIR / f"img_{cache_key}.jpg"

        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        # ── Priority 1: User's Custom Image ───────────────────────────────────
        if custom_image_path and os.path.exists(custom_image_path):
            try:
                cls._fit_and_save_image(Path(custom_image_path), width, height, output_path)
                return output_path
            except Exception as exc:
                print(f"[VisualEngine] Custom image warning: {exc}. Continuing to online fetch.")

        # ── Priority 2: Cache Check ───────────────────────────────────────────
        if output_path.exists() and output_path.stat().st_size > 5000:
            return output_path

        # ── Priority 3: Online AI Generation (Pollinations) ───────────────────
        if use_ai:
            ai_img = cls._fetch_ai_image(prompt, width, height, visual_style, output_path)
            if ai_img and ai_img.exists() and ai_img.stat().st_size > 5000:
                return ai_img

        # ── Priority 4: Open Web Stock Search (Wikimedia Commons) ────────────
        web_img = cls._fetch_web_stock_image(prompt, width, height, output_path)
        if web_img and web_img.exists() and web_img.stat().st_size > 5000:
            return web_img

        # ── Priority 5: Style-Matched Procedural HD Canvas ───────────────────
        cls._generate_procedural_hd(prompt, width, height, output_path, visual_style)
        return output_path

    # ─────────────────────────────────────────────────────────────────────────
    # Online AI Generation
    # ─────────────────────────────────────────────────────────────────────────
    @classmethod
    def _fetch_ai_image(
        cls,
        prompt: str,
        width: int,
        height: int,
        visual_style: str,
        output_path: Path
    ) -> Optional[Path]:
        """Fetches AI image with style booster keywords, fallback models, and retries."""
        style_info = VISUAL_STYLES.get(visual_style, VISUAL_STYLES["cinematic"])
        booster = style_info.get("prompt_booster", "cinematic 8k masterpiece")

        # Build clean enhanced prompt
        clean_prompt = re.sub(r'[\r\n\t]+', ' ', prompt).strip()
        enhanced_prompt = f"{clean_prompt}, {booster}"
        encoded = urllib.parse.quote(enhanced_prompt[:350])

        headers = {
            "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
        }

        # Try flux model, then turbo model as fallback
        models = ["flux", "turbo"]
        for model in models:
            seed = random.randint(1000, 999_999)
            url = f"https://image.pollinations.ai/prompt/{encoded}?width={width}&height={height}&nologo=true&seed={seed}&model={model}"
            try:
                req = urllib.request.Request(url, headers=headers)
                with urllib.request.urlopen(req, timeout=20) as resp:
                    if resp.status == 200:
                        content = resp.read()
                        if len(content) > 5000:
                            output_path.write_bytes(content)
                            return output_path
            except Exception as exc:
                print(f"[VisualEngine] AI model {model} attempt notice: {exc}")
                time.sleep(1.0)

        return None

    # ─────────────────────────────────────────────────────────────────────────
    # Open Web Stock Search (Wikimedia Commons / Wikipedia)
    # ─────────────────────────────────────────────────────────────────────────
    @classmethod
    def _fetch_web_stock_image(
        cls,
        prompt: str,
        width: int,
        height: int,
        output_path: Path
    ) -> Optional[Path]:
        """
        Searches real, high-resolution authentic photographs from Wikimedia Commons.
        """
        # Extract meaningful subject keywords from the prompt
        stopwords = {
            "ultra", "realistic", "8k", "cinematic", "lighting", "photorealistic",
            "masterpiece", "high", "quality", "sharp", "focus", "scene", "view",
            "photograph", "breathtaking", "epic", "stunning", "detailed", "style",
            "contrasting", "comparison", "expert", "demonstrating", "transformation",
            "futuristic", "inspiring", "visual", "showing", "concept", "depicting",
            "atmosphere", "introduction", "establishing", "diagram", "the", "and",
            "of", "in", "with", "a", "an", "is", "for", "to", "before", "after",
            "eye", "catching", "hook", "grand", "finale", "optimal", "effective"
        }
        words = re.findall(r'[a-zA-Z\u0980-\u09FF]+', prompt)
        clean_words = [w for w in words if w.lower() not in stopwords and len(w) > 2]
        if not clean_words:
            return None

        # Prefer Bengali or topic-specific nouns: if Bengali words present, use them
        bn_words = [w for w in clean_words if any('\u0980' <= c <= '\u09FF' for c in w)]
        if bn_words:
            search_query = " ".join(bn_words[:3])
        else:
            search_query = " ".join(clean_words[:3])

        url = (
            f"https://commons.wikimedia.org/w/api.php?action=query"
            f"&generator=search&gsrsearch={urllib.parse.quote(search_query)}"
            f"&gsrnamespace=6&gsrlimit=3&prop=imageinfo&iiprop=url|mime&format=json"
        )
        headers = {"User-Agent": "NovaVideoStudio/2.0 (multimedia@novavideo.ai)"}

        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=8) as resp:
                data = json.loads(resp.read().decode())
                pages = data.get("query", {}).get("pages", {})
                for _, page in pages.items():
                    info = page.get("imageinfo", [{}])[0]
                    img_url = info.get("url")
                    mime = info.get("mime", "")
                    if img_url and any(ext in mime for ext in ["jpeg", "jpg", "png", "webp"]):
                        # Download and fit image
                        temp_dl = output_path.with_suffix(".tmp.jpg")
                        dl_req = urllib.request.Request(img_url, headers=headers)
                        with urllib.request.urlopen(dl_req, timeout=12) as dl_resp:
                            temp_dl.write_bytes(dl_resp.read())

                        if temp_dl.exists() and temp_dl.stat().st_size > 5000:
                            cls._fit_and_save_image(temp_dl, width, height, output_path)
                            temp_dl.unlink(missing_ok=True)
                            print(f"[VisualEngine] Sourced real web photograph for '{search_query}'.")
                            return output_path
        except Exception as exc:
            print(f"[VisualEngine] Web stock search notice: {exc}")

        return None

    # ─────────────────────────────────────────────────────────────────────────
    # Fit & Center Crop Image to Target Aspect Ratio
    # ─────────────────────────────────────────────────────────────────────────
    @staticmethod
    def _fit_and_save_image(src_path: Path, target_w: int, target_h: int, dest_path: Path) -> None:
        """Loads, center-crops, and resizes image to exact target resolution."""
        with Image.open(src_path) as img:
            img = img.convert("RGB")
            src_w, src_h = img.size

            target_ratio = target_w / target_h
            src_ratio = src_w / src_h

            if src_ratio > target_ratio:
                # Crop sides
                new_w = int(src_h * target_ratio)
                left = (src_w - new_w) // 2
                img = img.crop((left, 0, left + new_w, src_h))
            else:
                # Crop top/bottom
                new_h = int(src_w / target_ratio)
                top = (src_h - new_h) // 2
                img = img.crop((0, top, src_w, top + new_h))

            img = img.resize((target_w, target_h), Image.LANCZOS)
            img.save(dest_path, "JPEG", quality=95)

    # ─────────────────────────────────────────────────────────────────────────
    # Style-Matched Procedural HD Canvas Engine (10 Artistic Directions)
    # ─────────────────────────────────────────────────────────────────────────
    @classmethod
    def _generate_procedural_hd(
        cls,
        prompt: str,
        width: int,
        height: int,
        output_path: Path,
        visual_style: str = "cinematic"
    ) -> None:
        """
        Creates a high-definition styled procedural canvas when offline.
        Tailored to match the selected visual style.
        """
        # Style color mappings: (c_top, c_mid, c_accent)
        style_colors = {
            "cinematic":           ((12, 16, 28), (28, 38, 58), (240, 180, 80)),
            "anime":               ((20, 25, 60), (90, 40, 110), (255, 120, 180)),
            "cyberpunk":           ((5, 10, 25), (40, 10, 60), (0, 240, 255)),
            "3d_render":           ((25, 20, 45), (60, 40, 100), (255, 190, 60)),
            "vintage_retro":       ((35, 25, 20), (80, 50, 30), (230, 160, 70)),
            "documentary":         ((20, 25, 22), (45, 55, 40), (210, 180, 120)),
            "comic_popart":        ((15, 10, 25), (180, 20, 40), (255, 230, 0)),
            "watercolor_art":      ((25, 30, 50), (60, 80, 110), (240, 140, 100)),
            "dark_fantasy_horror": ((10, 8, 12), (35, 15, 20), (160, 30, 40)),
            "minimalist_vector":   ((18, 22, 32), (32, 42, 60), (100, 210, 255))
        }

        c1, c2, c3 = style_colors.get(visual_style, style_colors["cinematic"])

        # 1. Base vertical gradient using NumPy
        ratios = np.linspace(0.0, 1.0, height).reshape(height, 1)
        r_ch = (c1[0] * (1 - ratios) + c2[0] * ratios).astype(np.uint8)
        g_ch = (c1[1] * (1 - ratios) + c2[1] * ratios).astype(np.uint8)
        b_ch = (c1[2] * (1 - ratios) + c2[2] * ratios).astype(np.uint8)

        rgb = np.concatenate(
            [np.repeat(ch, width, axis=1)[:, :, np.newaxis] for ch in (r_ch, g_ch, b_ch)],
            axis=2
        )
        base = Image.fromarray(rgb, "RGB")

        # 2. Add style-specific overlays
        overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)

        center_x = width // 2 + random.randint(-40, 40)
        center_y = int(height * 0.45)
        max_rad = int(min(width, height) * 0.35)

        if visual_style == "cyberpunk":
            # Perspective grid lines in bottom half
            for y in range(int(height * 0.6), height, 24):
                draw.line([(0, y), (width, y)], fill=(0, 240, 255, 60), width=1)
            for x in range(0, width, 50):
                draw.line([(width // 2, int(height * 0.55)), (x, height)], fill=(0, 240, 255, 45), width=1)
            # Neon core orb
            for r in range(max_rad, 0, -12):
                alpha = int(120 * (1 - r / max_rad))
                draw.ellipse((center_x - r, center_y - r, center_x + r, center_y + r), fill=(c3[0], c3[1], c3[2], alpha))

        elif visual_style == "anime":
            # Soft fluffy cloud puffs & sun flare
            for _ in range(6):
                cx = random.randint(int(width * 0.1), int(width * 0.9))
                cy = random.randint(int(height * 0.3), int(height * 0.7))
                rad = random.randint(60, 160)
                draw.ellipse((cx - rad, cy - int(rad * 0.6), cx + rad, cy + int(rad * 0.6)), fill=(255, 255, 255, 40))
            # Sun orb
            for r in range(max_rad, 0, -10):
                alpha = int(100 * (1 - r / max_rad))
                draw.ellipse((center_x - r, center_y - r, center_x + r, center_y + r), fill=(255, 230, 150, alpha))

        elif visual_style == "vintage_retro":
            # Radial warm glow with heavy circular vignette
            for r in range(max_rad, 0, -12):
                alpha = int(90 * (1 - r / max_rad))
                draw.ellipse((center_x - r, center_y - r, center_x + r, center_y + r), fill=(c3[0], c3[1], c3[2], alpha))

        elif visual_style == "comic_popart":
            # Bold pop art halftone dots
            for x in range(20, width, 30):
                for y in range(20, height, 30):
                    draw.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(c3[0], c3[1], c3[2], 50))
            # Bold comic burst ring
            draw.ellipse((center_x - max_rad, center_y - max_rad, center_x + max_rad, center_y + max_rad), outline=(c3[0], c3[1], c3[2], 140), width=6)

        else:
            # Default cinematic glowing celestial orb + particle field
            for r in range(max_rad, 0, -10):
                alpha = int(90 * (1 - r / max_rad))
                draw.ellipse((center_x - r, center_y - r, center_x + r, center_y + r), fill=(c3[0], c3[1], c3[2], alpha))

        # Floating ambient particle stars
        for _ in range(120):
            sx = random.randint(0, width)
            sy = random.randint(0, height)
            sr = random.choice([1, 2])
            sa = random.randint(80, 200)
            draw.ellipse((sx - sr, sy - sr, sx + sr, sy + sr), fill=(255, 255, 255, sa))

        base = Image.alpha_composite(base.convert("RGBA"), overlay).convert("RGB")
        base = base.filter(ImageFilter.SMOOTH_MORE)
        base.save(output_path, "JPEG", quality=95)

    # ─────────────────────────────────────────────────────────────────────────
    # FFmpeg Ken Burns Camera Motion
    # ─────────────────────────────────────────────────────────────────────────
    @staticmethod
    def render_scene_clip(
        image_path: Path,
        duration: float,
        width: int,
        height: int,
        output_video_path: Path,
        motion: str = "zoom_in",
        fps: int = 30,
    ) -> Path:
        """
        Animates a still image into a smooth HD clip with Ken-Burns motion & vignette.
        """
        output_video_path = Path(output_video_path)
        output_video_path.parent.mkdir(parents=True, exist_ok=True)

        total_frames = max(30, int(duration * fps))
        wh = f"{width}x{height}"

        if motion == "zoom_in":
            mf = f"zoompan=z='min(zoom+0.0016,1.20)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={total_frames}:s={wh}:fps={fps}"
        elif motion == "zoom_out":
            mf = f"zoompan=z='if(eq(on,1),1.20,max(1.0,zoom-0.0016))':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={total_frames}:s={wh}:fps={fps}"
        elif motion == "pan_right":
            mf = f"zoompan=z='1.12':x='min(iw-iw/zoom,on*1.0)':y='ih/2-(ih/zoom/2)':d={total_frames}:s={wh}:fps={fps}"
        elif motion == "pan_left":
            mf = f"zoompan=z='1.12':x='max(0,iw-iw/zoom-on*1.0)':y='ih/2-(ih/zoom/2)':d={total_frames}:s={wh}:fps={fps}"
        else:
            mf = f"zoompan=z='min(zoom+0.0012,1.15)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={total_frames}:s={wh}:fps={fps}"

        vf = f"scale={width}:{height},{mf},vignette=PI/5"

        cmd = [
            FFMPEG_BIN, "-y",
            "-loop", "1",
            "-i", str(image_path),
            "-vf", vf,
            "-t", str(round(duration, 3)),
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-crf", "19",
            "-pix_fmt", "yuv420p",
            str(output_video_path),
        ]

        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"FFmpeg scene render error: {res.stderr[:400]}")

        return output_video_path
