import os
from pathlib import Path

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUTS_DIR = BASE_DIR / "outputs"
ASSETS_DIR = BASE_DIR / "assets"
BGM_DIR = ASSETS_DIR / "bgm"
FONTS_DIR = ASSETS_DIR / "fonts"
IMAGES_DIR = ASSETS_DIR / "images"
CACHE_DIR = BASE_DIR / ".cache"

OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
BGM_DIR.mkdir(parents=True, exist_ok=True)
FONTS_DIR.mkdir(parents=True, exist_ok=True)
IMAGES_DIR.mkdir(parents=True, exist_ok=True)
CACHE_DIR.mkdir(parents=True, exist_ok=True)

# Detect System Fonts
SYSTEM_FONT_BENGALI = "/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf"
SYSTEM_FONT_ENGLISH = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"

# FFmpeg Path
FFMPEG_BIN = "/home/dipu/.local/bin/ffmpeg"
if not os.path.exists(FFMPEG_BIN):
    FFMPEG_BIN = "ffmpeg"

# Video Resolutions
RESOLUTIONS = {
    "9:16": {"width": 1080, "height": 1920, "label": "Vertical Shorts / Reels / TikTok (1080x1920)"},
    "16:9": {"width": 1920, "height": 1080, "label": "Horizontal YouTube / Cinema (1920x1080 Full HD)"},
    "1:1": {"width": 1080, "height": 1080, "label": "Square Social Post (1080x1080)"}
}

# Supported Neural Voices (Edge-TTS, 100% Free)
VOICES = {
    "bn-BD-PradeepNeural": {"name": "Pradeep (Bengali - BD Male)", "lang": "bn"},
    "bn-BD-NabanitaNeural": {"name": "Nabanita (Bengali - BD Female)", "lang": "bn"},
    "bn-IN-BashkarNeural": {"name": "Bashkar (Bengali - IN Male)", "lang": "bn"},
    "bn-IN-TanishaaNeural": {"name": "Tanishaa (Bengali - IN Female)", "lang": "bn"},
    "en-US-ChristopherNeural": {"name": "Christopher (English - US Deep Male)", "lang": "en"},
    "en-US-AvaNeural": {"name": "Ava (English - US Expressive Female)", "lang": "en"},
    "en-US-GuyNeural": {"name": "Guy (English - US Energetic Male)", "lang": "en"},
    "en-US-JennyNeural": {"name": "Jenny (English - US Clear Female)", "lang": "en"},
    "en-GB-RyanNeural": {"name": "Ryan (English - UK British Male)", "lang": "en"},
    "en-GB-SoniaNeural": {"name": "Sonia (English - UK British Female)", "lang": "en"},
}

# Duration Modes (Reels vs Long-Form)
DURATION_MODES = {
    "reel": {
        "label": "📱 Reel / Short (30-60 sec)",
        "min_scenes": 6,
        "max_scenes": 8,
        "description": "Fast-paced viral format for YouTube Shorts, Instagram Reels & TikTok."
    },
    "long": {
        "label": "🎬 Long-Form Video (2-3 min)",
        "min_scenes": 16,
        "max_scenes": 22,
        "description": "Deep-dive comprehensive story with intro, chapters, deep facts & outro for YouTube."
    },
    "teaser": {
        "label": "⚡ Quick Teaser (15-25 sec)",
        "min_scenes": 3,
        "max_scenes": 4,
        "description": "Short impactful preview or announcement."
    }
}

# Visual Styles (10 artistic directions)
VISUAL_STYLES = {
    "cinematic": {
        "name": "🎬 Cinematic 8K Realism",
        "description": "Photorealistic 35mm film, anamorphic lens flare, volumetric lighting",
        "prompt_booster": "ultra realistic 8k cinematic movie still, 35mm photograph, anamorphic lens flare, dramatic volumetric lighting, depth of field, masterpiece, sharp focus"
    },
    "anime": {
        "name": "🌸 Anime & Aesthetic (Shinkai / Ghibli)",
        "description": "Makoto Shinkai style, vibrant painted skies, hand-drawn anime aesthetic",
        "prompt_booster": "Makoto Shinkai and Studio Ghibli anime aesthetic, vibrant beautiful sky with fluffy clouds, hand-drawn anime scenery, glowing sun flare, breathtaking, masterpiece"
    },
    "cyberpunk": {
        "name": "⚡ Cyberpunk & Sci-Fi Neon",
        "description": "Futuristic neon lights, electric cyan & magenta, high-tech dystopian city",
        "prompt_booster": "cyberpunk 2077 aesthetic, futuristic neon glow, electric cyan and magenta lighting, dark wet asphalt reflections, holographic displays, high tech sci-fi city, 8k"
    },
    "3d_render": {
        "name": "🧸 3D Animation (Pixar / Unreal Engine 5)",
        "description": "Soft studio lighting, cute stylized 3D character, Octane render",
        "prompt_booster": "cute high end 3D Pixar animation style, Unreal Engine 5 Octane render, ray-tracing, soft studio volumetric lighting, smooth textures, vibrant 3D world, 8k"
    },
    "documentary": {
        "name": "📜 National Geographic Documentary",
        "description": "Raw authentic realism, natural daylight, hyper-detailed photography",
        "prompt_booster": "National Geographic authentic documentary photograph, raw realism, natural daylight, hyper-detailed textures, genuine real life photography, Hasselblad medium format"
    },
    "vintage_retro": {
        "name": "📻 Vintage & Retro 70s/80s",
        "description": "1970s Kodachrome film, warm nostalgic color tones, subtle film grain",
        "prompt_booster": "1970s vintage 35mm Kodachrome film photograph, warm nostalgic color grading, authentic analog film grain, retro aesthetic, subtle light leak, 8k"
    },
    "comic_popart": {
        "name": "💥 Comic Book & Graphic Novel",
        "description": "Marvel style ink outlines, comic halftone dots, dynamic pop art",
        "prompt_booster": "Marvel graphic novel comic book illustration, dynamic action angle, bold black ink outlines, comic book halftone dot pattern, vibrant pop art colors, dynamic comic art"
    },
    "watercolor_art": {
        "name": "🎨 Watercolor & Impressionist Painting",
        "description": "Fluid watercolor pigment, artistic textured canvas, fine art masterpiece",
        "prompt_booster": "expressive watercolor and oil painting on textured canvas, dripping vibrant pigments, artistic visible brush strokes, fine art museum masterpiece, exquisite lighting"
    },
    "dark_fantasy_horror": {
        "name": "🌑 Dark Fantasy & Gothic Mystery",
        "description": "Eerie chiaroscuro shadows, gothic mist, moody moonlight, Lovecraftian",
        "prompt_booster": "dark fantasy gothic chiaroscuro, eerie fog and shadows, dramatic moody moonlight, ominous cinematic lighting, mysterious atmospheric composition, photorealistic 8k"
    },
    "minimalist_vector": {
        "name": "📐 Clean Modern Minimalist",
        "description": "Geometric vector shapes, pastel palette, flat 2D graphic design",
        "prompt_booster": "modern clean minimalist vector graphic illustration, elegant geometric shapes, smooth pastel colors, Apple keynote aesthetic, flat design 2D art, crisp vector"
    }
}

# Subtitle Styles (7 viral presets)
SUBTITLE_STYLES = {
    "hormozi_yellow": {"name": "✨ Alex Hormozi Viral Gold", "color": "#00F5FF"},
    "cyberpunk_cyan": {"name": "⚡ Cyberpunk Neon Cyan", "color": "#FFFF00"},
    "clean_white": {"name": "⚪ Cinematic Clean White", "color": "#FFFFFF"},
    "fire_coral": {"name": "🔥 Fire Coral Red", "color": "#2E4BFF"},
    "neon_green": {"name": "🍏 Matrix & Anime Neon Green", "color": "#33FF33"},
    "sunset_lavender": {"name": "🔮 Sunset Violet / Lavender", "color": "#FFAAFF"},
    "boxed_contrast": {"name": "⬛ High Contrast Boxed", "color": "#00FFFF"}
}

# Background Music Styles (6 harmonic audio synthesis profiles)
BGM_STYLES = {
    "ambient_cinematic": {
        "name": "🌌 Ambient Cinematic Pad",
        "description": "A-minor meditative orchestral drone, perfect for deep space, thought & tech"
    },
    "synthwave_cyber": {
        "name": "⚡ Cyber Synthwave",
        "description": "Retro electro synth bass & arpeggio, ideal for AI, coding & future"
    },
    "lofi_chill": {
        "name": "☕ Lofi Chill Beat",
        "description": "Warm relaxing chords, perfect for lifestyle, food, travel & study"
    },
    "epic_heroic": {
        "name": "🏆 Epic & Heroic Inspiration",
        "description": "Uplifting major chords, ideal for motivation, sports & triumphs"
    },
    "suspense_mystery": {
        "name": "🕵️ Suspense & Mystery Drone",
        "description": "Low pulsating tense chords, perfect for secrets, crime & mysteries"
    },
    "serene_nature": {
        "name": "🌿 Serene Acoustic Nature",
        "description": "Harmonic acoustic peaceful tones, perfect for relaxation & nature"
    }
}
