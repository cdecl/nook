#!/usr/bin/env bash
# 프론트엔드(Vite)와 백엔드(FastAPI)를 동시에 실행하는 로컬 개발 스크립트
set -euo pipefail

cd "$(dirname "$0")/.."

cleanup() {
  if [[ -n "${API_PID:-}" ]] && kill -0 "$API_PID" 2>/dev/null; then
    kill "$API_PID" 2>/dev/null || true
    wait "$API_PID" 2>/dev/null || true
  fi
}
trap cleanup EXIT INT TERM

uv run uvicorn app.main:app --reload --port 8000 &
API_PID=$!

npm run dev
