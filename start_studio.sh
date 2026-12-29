#!/usr/bin/env bash
# NovaVideo Studio HD Launcher
cd "$(dirname "$0")"

# Ensure venv exists
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment and installing packages..."
    uv venv
    uv pip install fastapi uvicorn edge-tts pillow numpy aiohttp requests mutagen pydantic python-multipart
fi

# Run the web studio
export PYTHONPATH=.
.venv/bin/python -m novavideo.cli --serve --port 7860
