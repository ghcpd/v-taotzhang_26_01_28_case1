#!/usr/bin/env bash
set -euo pipefail

PYTHON=${PYTHON:-python3}

echo "== Creating/using venv =="
if [[ ! -d .venv ]]; then
  "$PYTHON" -m venv .venv
fi

VENV_PY=".venv/bin/python"

echo "== Installing dependencies =="
"$VENV_PY" -m pip install --upgrade pip
"$VENV_PY" -m pip install -r requirements.txt

echo "== Smoke check (client vs server) =="
START=$(python - <<'PY'
import time
print(time.time())
PY
)
"$VENV_PY" ./smoke_check.py --config ./examples/product_types.yml
END=$(python - <<'PY'
import time
print(time.time())
PY
)
echo "Smoke total time: $(python - <<PY
s=float('$START'); e=float('$END');
print(int((e-s)*1000))
PY
) ms"

echo "== Perf test =="
"$VENV_PY" ./perf_test.py --n 5000

echo "OK"
