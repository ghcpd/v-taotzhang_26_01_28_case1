#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
VENV_DIR="$ROOT_DIR/.venv"

echo "[run_tests] root: $ROOT_DIR"
if [[ ! -d "$VENV_DIR" ]]; then
  echo "[run_tests] Creating virtualenv at $VENV_DIR"
  python -m venv "$VENV_DIR"
fi
# shellcheck source=/dev/null
source "$VENV_DIR/bin/activate"

echo "[run_tests] Installing dependencies"
pip install --upgrade pip >/dev/null
pip install -r "$ROOT_DIR/requirements-dev.txt" >/dev/null

echo "[run_tests] Running pytest"
time pytest --maxfail=1 -q

echo "[run_tests] Running smoke check"
time python "$ROOT_DIR/smoke_check.py"

if [[ "${SKIP_PERF:-0}" == "0" ]]; then
  echo "[run_tests] Running perf test (sample)"
  time python "$ROOT_DIR/perf_test.py" --num 500
else
  echo "[run_tests] Skipping perf test (SKIP_PERF=$SKIP_PERF)"
fi

echo "[run_tests] Done"
