from pathlib import Path
from typing import List, Dict, Any

class SubtitleEngine:
    """High-Definition Animated Subtitle Generator (Alex Hormozi / TikTok / Anime Styles)."""

    STYLE_PRESETS = {
        "hormozi_yellow": {
            "name": "Viral Gold / Yellow",
            "primary_color": "&H0000F5FF&",    # Bright Vibrant Yellow (AABBGGRR)
            "outline_color": "&H00000000&",    # Solid Black
            "back_color": "&H80000000&",       # Semi-transparent Shadow
            "outline": 6,
            "shadow": 3,
            "border_style": 1
        },
        "cyberpunk_cyan": {
            "name": "Cyberpunk Neon Cyan",
            "primary_color": "&H00FFFF00&",    # Neon Cyan
            "outline_color": "&H00000000&",
            "back_color": "&H80000000&",
            "outline": 6,
            "shadow": 3,
            "border_style": 1
        },
        "clean_white": {
            "name": "Cinematic Clean White",
            "primary_color": "&H00FFFFFF&",    # Crisp White
            "outline_color": "&H00111111&",
            "back_color": "&H80000000&",
            "outline": 5,
            "shadow": 2,
            "border_style": 1
        },
        "fire_coral": {
            "name": "Fire Coral Red",
            "primary_color": "&H002E4BFF&",    # Energetic Red/Coral
            "outline_color": "&H00000000&",
            "back_color": "&H80000000&",
            "outline": 6,
            "shadow": 3,
            "border_style": 1
        },
        "neon_green": {
            "name": "Matrix & Anime Green",
            "primary_color": "&H0033FF33&",    # Neon Matrix Green
            "outline_color": "&H00000000&",
            "back_color": "&H80000000&",
            "outline": 6,
            "shadow": 3,
            "border_style": 1
        },
        "sunset_lavender": {
            "name": "Sunset Violet / Lavender",
            "primary_color": "&H00FFAAFF&",    # Pastel Pink / Lavender
            "outline_color": "&H00200030&",
            "back_color": "&H80000000&",
            "outline": 5,
            "shadow": 3,
            "border_style": 1
        },
        "boxed_contrast": {
            "name": "High Contrast Boxed",
            "primary_color": "&H0000FFFF&",    # Bold Yellow on Black Box
            "outline_color": "&H00000000&",
            "back_color": "&H00000000&",       # Solid Opaque Black Box
            "outline": 8,
            "shadow": 0,
            "border_style": 3                  # Opaque background box
        }
    }

    @staticmethod
    def format_timestamp(seconds: float) -> str:
        """Converts seconds into ASS timestamp format: H:MM:SS.cs"""
        hrs = int(seconds // 3600)
        mins = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        centisecs = int(round((seconds - int(seconds)) * 100))
        if centisecs >= 100:
            centisecs = 99
        return f"{hrs}:{mins:02d}:{secs:02d}.{centisecs:02d}"

    @classmethod
    def generate_ass(
        cls,
        cues: List[Dict[str, Any]],
        output_path: Path,
        width: int = 1080,
        height: int = 1920,
        language: str = "bn",
        style_key: str = "hormozi_yellow"
    ) -> Path:
        """
        Generates an ASS subtitle file formatted with ultra-clean modern typography.
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        style_cfg = cls.STYLE_PRESETS.get(style_key, cls.STYLE_PRESETS["hormozi_yellow"])
        font_name = "Noto Sans Bengali" if language == "bn" else "Liberation Sans"
        border_style = style_cfg.get("border_style", 1)
        
        # Determine font size and vertical margin based on aspect ratio
        if height > width:
            # 9:16 Vertical Shorts
            font_size = 62
            margin_v = int(height * 0.22)   # 22% from bottom
        else:
            # 16:9 Landscape
            font_size = 52
            margin_v = int(height * 0.14)   # 14% from bottom

        header = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {width}
PlayResY: {height}
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: ViralStyle,{font_name},{font_size},{style_cfg['primary_color']},{style_cfg['primary_color']},{style_cfg['outline_color']},{style_cfg['back_color']},1,0,0,0,100,100,1,0,{border_style},{style_cfg['outline']},{style_cfg['shadow']},2,40,40,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
        events = []
        for cue in cues:
            start_str = cls.format_timestamp(cue["start"])
            end_str = cls.format_timestamp(cue["end"])
            text = cue["text"].strip().replace("\n", " ")
            if not text:
                continue

            # Add subtle uppercase & bold emphasis
            if language != "bn":
                text = text.upper()

            events.append(
                f"Dialogue: 0,{start_str},{end_str},ViralStyle,,0,0,0,,{{\\b1}}{text}{{\\b0}}"
            )

        full_content = header + "\n".join(events) + "\n"

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(full_content)

        return output_path
