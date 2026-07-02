#!/usr/bin/env bash
set -Eeuo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON_BIN="${PYTHON_BIN:-python}"
VENV_DIR="${VENV_DIR:-${ROOT_DIR}/.venv}"
BACKEND_HOST="${BACKEND_HOST:-127.0.0.1}"
BACKEND_PORT="${BACKEND_PORT:-8000}"
FRONTEND_HOST="${FRONTEND_HOST:-127.0.0.1}"
FRONTEND_PORT="${FRONTEND_PORT:-5173}"

BACKEND_PID=""
FRONTEND_PID=""

cleanup() {
  local code=$?

  if [[ -n "${FRONTEND_PID}" ]] && kill -0 "${FRONTEND_PID}" 2>/dev/null; then
    kill "${FRONTEND_PID}" 2>/dev/null || true
  fi

  if [[ -n "${BACKEND_PID}" ]] && kill -0 "${BACKEND_PID}" 2>/dev/null; then
    kill "${BACKEND_PID}" 2>/dev/null || true
  fi

  wait 2>/dev/null || true
  exit "${code}"
}

trap cleanup EXIT INT TERM

cd "${ROOT_DIR}"

if [[ ! -d "${VENV_DIR}" ]]; then
  echo "Creating virtual environment: ${VENV_DIR}"
  "${PYTHON_BIN}" -m venv "${VENV_DIR}"
fi

if [[ -x "${VENV_DIR}/Scripts/python.exe" ]]; then
  VENV_PYTHON="${VENV_DIR}/Scripts/python.exe"
elif [[ -x "${VENV_DIR}/bin/python" ]]; then
  VENV_PYTHON="${VENV_DIR}/bin/python"
else
  echo "Could not find Python inside virtual environment: ${VENV_DIR}"
  exit 1
fi

echo "Installing Python dependencies into ${VENV_DIR}"
if ! "${VENV_PYTHON}" -m pip install --disable-pip-version-check -r requirements.txt
then
  echo "Dependency installation failed."
  exit 1
fi

"${VENV_PYTHON}" -m uvicorn backend.app.main:app --host "${BACKEND_HOST}" --port "${BACKEND_PORT}" &
BACKEND_PID=$!

(
  cd "${ROOT_DIR}/frontend"
  "${VENV_PYTHON}" -m http.server "${FRONTEND_PORT}" --bind "${FRONTEND_HOST}"
) &
FRONTEND_PID=$!

cat <<EOF

Shopping Mall Agent dev servers

Backend API:       http://${BACKEND_HOST}:${BACKEND_PORT}/api/products
Frontend static:   http://${FRONTEND_HOST}:${FRONTEND_PORT}
Combined app:      http://${BACKEND_HOST}:${BACKEND_PORT}

Press Ctrl+C to stop both servers.
EOF

while true; do
  if ! kill -0 "${BACKEND_PID}" 2>/dev/null; then
    echo "Backend server stopped."
    exit 1
  fi

  if ! kill -0 "${FRONTEND_PID}" 2>/dev/null; then
    echo "Frontend server stopped."
    exit 1
  fi

  sleep 1
done
