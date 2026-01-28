#!/usr/bin/env bash
set -euo pipefail
venv=.venv
if [ ! -d "$venv" ]; then python -m venv "$venv"; fi
source "$venv/bin/activate"
pip install -U pip
pip install -r requirements-dev.txt
export PYTHONPATH="$(pwd):${PYTHONPATH:-}"
pytest -q
python perf_test.py
