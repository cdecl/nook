#!/usr/bin/env bash
# 프론트엔드를 빌드하고 FastAPI가 API와 dist를 함께 서빙하는 로컬 실행 스크립트
set -euo pipefail

cd "$(dirname "$0")/.."

npm run build
exec uv run uvicorn app.main:app --host "${HOST:-0.0.0.0}" --port "${PORT:-8000}"
