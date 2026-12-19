#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV_DIR="${ROOT_DIR}/.venv"
BACKEND_DIR="${ROOT_DIR}/backend"
FRONTEND_DIR="${ROOT_DIR}/frontend"
PID_DIR="${ROOT_DIR}/.pids"

mkdir -p "${PID_DIR}"

if [[ ! -d "${VENV_DIR}" ]]; then
  python3 -m venv "${VENV_DIR}"
fi

# shellcheck disable=SC1091
source "${VENV_DIR}/bin/activate"
python -m pip install --upgrade pip >/dev/null
pip install -r "${BACKEND_DIR}/requirements.txt"

if [[ ! -d "${FRONTEND_DIR}/node_modules" ]]; then
  (cd "${FRONTEND_DIR}" && npm install)
fi

cleanup() {
  if [[ -f "${PID_DIR}/backend.pid" ]]; then
    kill "$(cat "${PID_DIR}/backend.pid")" >/dev/null 2>&1 || true
  fi
  if [[ -f "${PID_DIR}/frontend.pid" ]]; then
    kill "$(cat "${PID_DIR}/frontend.pid")" >/dev/null 2>&1 || true
  fi
}
trap cleanup EXIT INT TERM

(
  cd "${BACKEND_DIR}"
  uvicorn app.main:app --host 0.0.0.0 --port 8000
) &
echo $! > "${PID_DIR}/backend.pid"

(
  cd "${FRONTEND_DIR}"
  NEXT_PUBLIC_API_URL="${NEXT_PUBLIC_API_URL:-http://localhost:8000}" npm run dev -- --hostname 0.0.0.0 --port 3000
) &
echo $! > "${PID_DIR}/frontend.pid"

echo "StructLab backend:  http://localhost:8000"
echo "StructLab frontend: http://localhost:3000"
wait
