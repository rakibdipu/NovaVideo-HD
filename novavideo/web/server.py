import asyncio
import os
import time
from pathlib import Path
from typing import Optional

from fastapi import BackgroundTasks, FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel

from novavideo.config import (
    OUTPUTS_DIR,
    RESOLUTIONS,
    VOICES,
    DURATION_MODES,
    VISUAL_STYLES,
    SUBTITLE_STYLES,
    BGM_STYLES
)
from novavideo.core.pipeline import VideoPipeline

app = FastAPI(title="NovaVideo Studio HD", version="2.0.0")

# ── In-memory job tracker ──────────────────────────────────────────────────
active_jobs: dict = {}
_MAX_JOB_AGE_S = 1800  # 30 min TTL


def _evict_old_jobs() -> None:
    """Remove completed/failed jobs older than _MAX_JOB_AGE_S to prevent memory leak."""
    now = time.time()
    stale = [
        jid for jid, j in active_jobs.items()
        if j.get("status") in ("completed", "failed")
        and (now - j.get("created_at", now)) > _MAX_JOB_AGE_S
    ]
    for jid in stale:
        del active_jobs[jid]


# ── Models ─────────────────────────────────────────────────────────────────
class VideoRequest(BaseModel):
    topic: str = ""
    custom_script: str = ""
    language: str = "bn"
    voice: str = "bn-BD-PradeepNeural"
    aspect_ratio: str = "9:16"
    target_duration: str = "reel"          # "reel" (30-60s), "long" (2-3min), "teaser" (15-25s)
    visual_style: str = "cinematic"        # 10 artistic visual directions
    subtitle_style: str = "hormozi_yellow" # 7 viral presets
    bgm_style: str = "ambient_cinematic"   # 6 harmonic music styles
    enable_subtitles: bool = True
    enable_bgm: bool = True
    use_ai_visuals: bool = True
    custom_images_dir: Optional[str] = None


# ── Routes ─────────────────────────────────────────────────────────────────
@app.get("/", response_class=HTMLResponse)
async def serve_dashboard():
    template_path = Path(__file__).parent / "templates" / "index.html"
    with open(template_path, "r", encoding="utf-8") as f:
        return f.read()


@app.get("/api/config")
async def get_config():
    return {
        "resolutions": RESOLUTIONS,
        "voices": VOICES,
        "durations": DURATION_MODES,
        "visual_styles": VISUAL_STYLES,
        "subtitle_styles": SUBTITLE_STYLES,
        "bgm_styles": BGM_STYLES
    }


@app.get("/api/videos")
async def list_videos():
    videos = []
    for f in OUTPUTS_DIR.glob("*.mp4"):
        videos.append(
            {
                "filename": f.name,
                "size_mb": round(f.stat().st_size / (1024 * 1024), 2),
                "created_at": f.stat().st_mtime,
                "url": f"/outputs/{f.name}",
            }
        )
    videos.sort(key=lambda x: x["created_at"], reverse=True)
    return videos


@app.get("/outputs/{filename}")
async def get_video(filename: str):
    file_path = OUTPUTS_DIR / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Video not found")
    return FileResponse(file_path, media_type="video/mp4")


@app.post("/api/generate")
async def start_generation(req: VideoRequest, background_tasks: BackgroundTasks):
    import uuid

    # Evict stale jobs before adding new ones
    _evict_old_jobs()

    job_id = f"job_{int(time.time())}_{uuid.uuid4().hex[:4]}"
    active_jobs[job_id] = {
        "status": "processing",
        "progress": 5,
        "message": f"Initializing {req.target_duration.upper()} Video Pipeline ({req.visual_style} style)...",
        "result": None,
        "error": None,
        "created_at": time.time(),
    }

    async def run_job(j_id: str, request_data: VideoRequest) -> None:
        def on_progress(percent: int, msg: str) -> None:
            if j_id in active_jobs:
                active_jobs[j_id]["progress"] = percent
                active_jobs[j_id]["message"] = msg

        try:
            result = await VideoPipeline.generate_video(
                topic=request_data.topic,
                custom_script=request_data.custom_script,
                language=request_data.language,
                voice=request_data.voice,
                aspect_ratio=request_data.aspect_ratio,
                target_duration=request_data.target_duration,
                visual_style=request_data.visual_style,
                subtitle_style=request_data.subtitle_style,
                bgm_style=request_data.bgm_style,
                enable_subtitles=request_data.enable_subtitles,
                enable_bgm=request_data.enable_bgm,
                use_ai_visuals=request_data.use_ai_visuals,
                custom_images_dir=request_data.custom_images_dir,
                progress_callback=on_progress,
            )
            active_jobs[j_id]["status"] = "completed"
            active_jobs[j_id]["progress"] = 100
            active_jobs[j_id]["message"] = f"HD {request_data.target_duration.upper()} Video successfully rendered!"
            active_jobs[j_id]["result"] = result
        except Exception as exc:
            import traceback
            traceback.print_exc()
            active_jobs[j_id]["status"] = "failed"
            active_jobs[j_id]["error"] = str(exc)
            active_jobs[j_id]["message"] = f"Render failed: {exc}"

    background_tasks.add_task(run_job, job_id, req)
    return {"job_id": job_id, "status": "queued"}


@app.get("/api/status/{job_id}")
async def check_status(job_id: str):
    if job_id not in active_jobs:
        raise HTTPException(status_code=404, detail="Job ID not found")
    return active_jobs[job_id]
