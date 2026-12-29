#!/usr/bin/env bash
cd "$(dirname "$0")"
export PYTHONPATH=.
.venv/bin/python -m novavideo.cli "$@"
