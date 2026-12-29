import asyncio
import multiprocessing
import os
import shutil
import subprocess
import time
import uuid
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from novavideo.config import (
    CACHE_DIR,
    FFMPEG_BIN,
    OUTPUTS_DIR,
    RESOLUTIONS,
    VOICES,
    VISUAL_STYLES,
    SUBTITLE_STYLES,
    BGM_STYLES,
    DURATION_MODES
)
from novavideo.core.audio_engine import AudioEngine
from novavideo.core.script_gen import ScriptGenerator
from novavideo.core.subtitle_engine import SubtitleEngine
from novavideo.core.visual_engine import VisualEngine
from novavideo.core.voice_engine import VoiceEngine

# Compute optimal thread count once at import time (AMD Ryzen 5 7530U = 12 threads)
_CPU_CORES = multiprocessing.cpu_count()
FFMPEG_THREADS = max(1, min(_CPU_CORES - 2, 10))


class VideoPipeline:
    """Master High-Definition Automated Video Generation Pipeline."""

    @classmethod
    async def generate_video(
        cls,
        topic: str = "",
        custom_script: str = "",
        language: str = "bn",
        voice: str = "bn-BD-PradeepNeural",
        aspect_ratio: str = "9:16",
        target_duration: str = "reel",
        visual_style: str = "cinematic",
        subtitle_style: str = "hormozi_yellow",
        bgm_style: str = "ambient_cinematic",
        enable_subtitles: bool = True,
        enable_bgm: bool = True,
        use_ai_visuals: bool = True,
        num_scenes: Optional[int] = None,
        custom_images_dir: Optional[str] = None,
        progress_callback: Optional[Callable[[int, str], None]] = None,
    ) -> Dict[str, Any]:
        """
        Executes end-to-end HD video generation with multi-style & multi-duration support.
        """
        def update_progress(percent: int, message: str) -> None:
            if progress_callback:
                progress_callback(percent, message)
            print(f"[{percent}%] {message}")

        job_id = f"vid_{int(time.time())}_{uuid.uuid4().hex[:6]}"
        job_dir = CACHE_DIR / job_id
        job_dir.mkdir(parents=True, exist_ok=True)

        res_info = RESOLUTIONS.get(aspect_ratio, RESOLUTIONS["9:16"])
        width = res_info["width"]
        height = res_info["height"]

        # Collect user custom images if provided
        custom_images: List[Path] = []
        if custom_images_dir and os.path.exists(custom_images_dir):
            c_dir = Path(custom_images_dir)
            if c_dir.is_dir():
                for ext in ["*.jpg", "*.jpeg", "*.png", "*.webp"]:
                    custom_images.extend(c_dir.glob(ext))
                custom_images.sort()

        try:
            # ── Step 1: Script & Scene Generation ─────────────────────────────
            update_progress(5, f"Writing {target_duration.upper()} script ({visual_style.replace('_', ' ').title()} style)...")
            if custom_script.strip():
                script_data = ScriptGenerator.parse_custom_script(
                    custom_script,
                    language=language,
                    visual_style=visual_style
                )
            else:
                script_data = ScriptGenerator.generate_from_topic(
                    topic=topic,
                    language=language,
                    target_duration=target_duration,
                    num_scenes=num_scenes,
                    visual_style=visual_style
                )

            scenes = script_data.get("scenes", [])
            if not scenes:
                raise ValueError("No scenes could be generated for this request.")

            total_scenes = len(scenes)

            # ── Step 2: Neural Voiceover Synthesis ────────────────────────────
            update_progress(12, f"Synthesizing neural voiceover ({voice}) for {total_scenes} scenes...")
            scene_audio_files: List[Path] = []
            all_cues: List[dict] = []
            current_time_offset = 0.0

            for idx, sc in enumerate(scenes):
                audio_out = job_dir / f"scene_{idx}_voice.mp3"
                voice_res = await VoiceEngine.synthesize(
                    text=sc["narration"],
                    voice=voice,
                    output_path=audio_out,
                )
                sc["audio_path"] = voice_res["audio_path"]
                # Pacing: minimum 2.8s per scene so visuals and text are well appreciated
                sc["duration"] = max(2.8, voice_res["duration"])

                for cue in voice_res["cues"]:
                    all_cues.append(
                        {
                            "start": round(cue["start"] + current_time_offset, 2),
                            "end": round(cue["end"] + current_time_offset, 2),
                            "text": cue["text"],
                        }
                    )

                current_time_offset += sc["duration"]
                scene_audio_files.append(audio_out)

            total_video_duration = current_time_offset
            update_progress(28, f"Narration mastered ({total_scenes} scenes, total: {round(total_video_duration, 1)}s)")

            # ── Step 3: Multi-Source Visuals & Cinematic Animation ────────────
            scene_video_files: List[Path] = []
            scene_p_start, scene_p_end = 28, 72
            progress_step = (scene_p_end - scene_p_start) / total_scenes

            for idx, sc in enumerate(scenes):
                curr_p = int(scene_p_start + idx * progress_step)
                update_progress(
                    curr_p,
                    f"Animating scene {idx + 1}/{total_scenes} ({visual_style} style)..."
                )

                # Check if custom image is available for this scene index
                c_img_path = str(custom_images[idx % len(custom_images)]) if custom_images else None

                img_path = job_dir / f"scene_{idx}_img.jpg"
                VisualEngine.get_or_generate_image(
                    prompt=sc.get("visual_prompt", f"Scene {idx + 1}"),
                    width=width,
                    height=height,
                    output_path=img_path,
                    use_ai=use_ai_visuals,
                    visual_style=visual_style,
                    custom_image_path=c_img_path
                )

                clip_path = job_dir / f"scene_{idx}_clip.mp4"
                VisualEngine.render_scene_clip(
                    image_path=img_path,
                    duration=sc["duration"],
                    width=width,
                    height=height,
                    output_video_path=clip_path,
                    motion=sc.get("camera_motion", "zoom_in"),
                    fps=30,
                )
                scene_video_files.append(clip_path)

            # ── Step 4: Visual Timeline Concat ────────────────────────────────
            update_progress(74, "Stitching high-definition visual timeline...")
            concat_txt = job_dir / "video_concat.txt"
            with open(concat_txt, "w") as fh:
                for v in scene_video_files:
                    fh.write(f"file '{v.resolve()}'\n")

            stitched_video = job_dir / "stitched_raw.mp4"
            _run(
                [
                    FFMPEG_BIN, "-y",
                    "-f", "concat",
                    "-safe", "0",
                    "-i", str(concat_txt),
                    "-c", "copy",
                    str(stitched_video)
                ],
                error_prefix="Video concat error",
            )

            # ── Step 5: Audio Master & Multi-Style Score Mixing ───────────────
            update_progress(80, f"Mastering audio & mixing '{bgm_style.replace('_', ' ').title()}' soundtrack...")
            audio_concat_txt = job_dir / "audio_concat.txt"
            with open(audio_concat_txt, "w") as fh:
                for a in scene_audio_files:
                    fh.write(f"file '{a.resolve()}'\n")

            full_voice = job_dir / "full_voice.mp3"
            _run(
                [
                    FFMPEG_BIN, "-y",
                    "-f", "concat",
                    "-safe", "0",
                    "-i", str(audio_concat_txt),
                    "-c:a", "libmp3lame",
                    "-b:a", "192k",
                    str(full_voice)
                ],
                error_prefix="Audio concat failed",
            )

            if enable_bgm:
                bgm_file = job_dir / "bgm.mp3"
                AudioEngine.prepare_bgm(
                    total_duration=total_video_duration,
                    bgm_style=bgm_style,
                    output_path=bgm_file
                )
                final_audio = job_dir / "mastered_audio.aac"
                AudioEngine.mix_narration_and_bgm(
                    voice_audio_path=full_voice,
                    bgm_audio_path=bgm_file,
                    output_path=final_audio,
                    voice_volume=1.0,
                    bgm_volume=0.12,
                )
            else:
                final_audio = full_voice

            # ── Step 6: Subtitle Styler ───────────────────────────────────────
            subtitle_file: Optional[Path] = None
            if enable_subtitles and all_cues:
                update_progress(88, f"Styling animated subtitles ({subtitle_style})...")
                subtitle_file = job_dir / "subtitles.ass"
                SubtitleEngine.generate_ass(
                    cues=all_cues,
                    output_path=subtitle_file,
                    width=width,
                    height=height,
                    language=language,
                    style_key=subtitle_style,
                )

            # ── Step 7: Final Mux & CPU-Optimized Master Render ───────────────
            update_progress(92, f"Rendering final HD 1080p master ({FFMPEG_THREADS} CPU threads)...")
            final_video_name = (
                f"NovaVideo_{language}_{aspect_ratio.replace(':', 'x')}_{target_duration}_{job_id}.mp4"
            )
            final_video_path = OUTPUTS_DIR / final_video_name

            mux_cmd = [
                FFMPEG_BIN, "-y",
                "-i", str(stitched_video),
                "-i", str(final_audio)
            ]

            if subtitle_file and subtitle_file.exists():
                mux_cmd += [
                    "-vf", f"ass={subtitle_file.resolve()}",
                    "-c:v", "libx264",
                    "-preset", "veryfast",
                    "-crf", "22",
                    "-threads", str(FFMPEG_THREADS),
                    "-c:a", "aac", "-b:a", "192k",
                    "-pix_fmt", "yuv420p",
                    "-shortest", str(final_video_path),
                ]
            else:
                mux_cmd += [
                    "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k",
                    "-threads", str(FFMPEG_THREADS),
                    "-shortest", str(final_video_path),
                ]

            _run(mux_cmd, error_prefix="Final render error")

            update_progress(100, f"HD Video successfully created: {final_video_name}")

            result: Dict[str, Any] = {
                "status": "success",
                "video_path": str(final_video_path),
                "video_name": final_video_name,
                "duration": round(total_video_duration, 2),
                "resolution": f"{width}x{height}",
                "aspect_ratio": aspect_ratio,
                "target_duration": target_duration,
                "visual_style": visual_style,
                "bgm_style": bgm_style,
                "subtitle_style": subtitle_style,
                "num_scenes": len(scenes),
                "script_title": script_data.get("title", topic),
                "scenes": scenes,
            }

        finally:
            # Clean up temp cache directory
            shutil.rmtree(job_dir, ignore_errors=True)

        return result


def _run(cmd: list, error_prefix: str = "Command failed") -> None:
    """Helper: runs a subprocess and raises a clear RuntimeError on failure."""
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"{error_prefix}: {res.stderr[:400]}")
