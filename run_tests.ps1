$ErrorActionPreference = "Stop"

python -m venv .venv
. .venv\Scripts\Activate.ps1

pip install -r requirements.txt -r requirements-dev.txt

python scripts\smoke_test.py
python perf_test.py
