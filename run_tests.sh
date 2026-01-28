#!/usr/bin/env bash
set -euo pipefail

python -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt -r requirements-dev.txt

python scripts/smoke_test.py
python perf_test.py
