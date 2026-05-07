#!/bin/bash
cd "$(dirname "$0")/.."
source .venv/bin/activate
uvicorn src.main:app --host ${API_HOST:-0.0.0.0} --port ${API_PORT:-8000} --reload