#!/usr/bin/env bash
# Levanta backend (FastAPI :8000) y frontend (Vite :5173) en paralelo.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
LOG_DIR="$ROOT"
PIDS=()

cleanup() {
  echo
  echo "Deteniendo procesos…"
  for pid in "${PIDS[@]:-}"; do
    if kill -0 "$pid" 2>/dev/null; then
      kill "$pid" 2>/dev/null || true
    fi
  done
  wait 2>/dev/null || true
}
trap cleanup INT TERM EXIT

# --- Backend ---
cd "$ROOT/backend"

if [ ! -d ".venv" ]; then
  echo "Creando entorno virtual Python…"
  python3 -m venv .venv
fi
# shellcheck disable=SC1091
source .venv/bin/activate

echo "Instalando dependencias backend…"
pip install --quiet --upgrade pip
pip install --quiet -r requirements.txt

echo "Iniciando backend en http://localhost:8000"
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload &
PIDS+=($!)

# --- Frontend ---
cd "$ROOT/frontend"

if [ ! -d "node_modules" ]; then
  echo "Instalando dependencias frontend…"
  npm install
fi

echo "Iniciando frontend en http://localhost:5173"
npm run dev &
PIDS+=($!)

echo
echo "Backend  : http://localhost:8000  (docs: /docs)"
echo "Frontend : http://localhost:5173"
echo "Ctrl+C para detener."
echo

wait
