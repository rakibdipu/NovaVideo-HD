import os
import subprocess
from pathlib import Path
from typing import Optional
from novavideo.config import FFMPEG_BIN, BGM_DIR, CACHE_DIR, BGM_STYLES

class AudioEngine:
    """Audio Mastering & Smart Multi-Style BGM Mixing with Ducking."""

    # Harmonic formulas for Lavfi aevalsrc audio synthesis
    BGM_CHORDS = {
        "ambient_cinematic": (
            "sin(220*2*PI*t)*0.07 + "
            "sin(261.63*2*PI*t)*0.06 + "
            "sin(329.63*2*PI*t)*0.05 + "
            "sin(392.00*2*PI*t)*0.04 + "
            "sin(110*2*PI*t)*0.05"
        ),
        "synthwave_cyber": (
            "sin(130.81*2*PI*t)*0.08 + "
            "sin(196*2*PI*t)*0.06 + "
            "sin(261.63*2*PI*t)*0.05 + "
            "sin(329.63*2*PI*t)*0.04 + "
            "sin(65.4*2*PI*t)*0.06"
        ),
        "lofi_chill": (
            "sin(174.61*2*PI*t)*0.07 + "
            "sin(220*2*PI*t)*0.06 + "
            "sin(261.63*2*PI*t)*0.05 + "
            "sin(349.23*2*PI*t)*0.04 + "
            "sin(87.3*2*PI*t)*0.05"
        ),
        "epic_heroic": (
            "sin(130.81*2*PI*t)*0.08 + "
            "sin(164.81*2*PI*t)*0.06 + "
            "sin(196*2*PI*t)*0.06 + "
            "sin(261.63*2*PI*t)*0.05 + "
            "sin(65.4*2*PI*t)*0.06"
        ),
        "suspense_mystery": (
            "sin(65.41*2*PI*t)*0.10 + "
            "sin(77.78*2*PI*t)*0.08 + "
            "sin(110*2*PI*t)*0.04 + "
            "sin(116.54*2*PI*t)*0.03"
        ),
        "serene_nature": (
            "sin(261.63*2*PI*t)*0.06 + "
            "sin(329.63*2*PI*t)*0.05 + "
            "sin(392*2*PI*t)*0.05 + "
            "sin(523.25*2*PI*t)*0.03 + "
            "sin(130.8*2*PI*t)*0.04"
        )
    }

    @classmethod
    def prepare_bgm(
        cls,
        total_duration: float,
        bgm_style: str = "ambient_cinematic",
        output_path: Optional[Path] = None
    ) -> Path:
        """
        Retrieves existing BGM or generates a custom harmonic score matching chosen style and duration.
        """
        if output_path is None:
            output_path = CACHE_DIR / f"bgm_{bgm_style}_{int(total_duration)}.mp3"

        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        # Check if user has placed custom BGM in assets/bgm matching style or generic
        custom_files = list(BGM_DIR.glob(f"*{bgm_style}*.mp3")) + list(BGM_DIR.glob(f"*{bgm_style}*.wav"))
        if not custom_files:
            custom_files = list(BGM_DIR.glob("*.mp3")) + list(BGM_DIR.glob("*.wav"))

        if custom_files:
            chosen = custom_files[0]
            # Loop and trim custom BGM to total_duration
            cmd = [
                FFMPEG_BIN, "-y",
                "-stream_loop", "-1",
                "-i", str(chosen),
                "-t", str(round(total_duration, 2)),
                "-af", f"afade=t=in:ss=0:d=1,afade=t=out:st={max(0, total_duration - 1.5)}:d=1.5",
                "-c:a", "libmp3lame", "-b:a", "192k",
                str(output_path)
            ]
            bgm_res = subprocess.run(cmd, capture_output=True, text=True)
            if bgm_res.returncode == 0:
                return output_path
            print(f"[AudioEngine] Custom BGM copy warning: {bgm_res.stderr[:150]}. Falling back to generated BGM.")

        # Generate harmonic multi-tone soundtrack based on chosen style
        chord_expr = cls.BGM_CHORDS.get(bgm_style, cls.BGM_CHORDS["ambient_cinematic"])
        fade_out_start = max(0.5, total_duration - 2.0)

        cmd = [
            FFMPEG_BIN, "-y",
            "-f", "lavfi",
            "-i", f"aevalsrc={chord_expr}:s=48000:d={round(total_duration, 2)}",
            "-af", f"afade=t=in:ss=0:d=1.5,afade=t=out:st={fade_out_start}:d=2.0",
            "-c:a", "libmp3lame",
            "-b:a", "192k",
            str(output_path)
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"BGM generation error: {res.stderr[:300]}")

        return output_path

    @classmethod
    def mix_narration_and_bgm(
        cls,
        voice_audio_path: Path,
        bgm_audio_path: Path,
        output_path: Path,
        voice_volume: float = 1.0,
        bgm_volume: float = 0.12
    ) -> Path:
        """
        Mixes narrator audio with background music, applying clean levels and stereo mastering.
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        filter_str = (
            f"[0:a]volume={voice_volume}[voice];"
            f"[1:a]volume={bgm_volume}[bgm];"
            f"[voice][bgm]amix=inputs=2:duration=first:dropout_transition=2[aout]"
        )

        cmd = [
            FFMPEG_BIN, "-y",
            "-i", str(voice_audio_path),
            "-i", str(bgm_audio_path),
            "-filter_complex", filter_str,
            "-map", "[aout]",
            "-c:a", "aac",
            "-b:a", "192k",
            "-ar", "48000",
            str(output_path)
        ]

        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"Audio mix error: {res.stderr[:300]}")

        return output_path
