#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
cd "$ROOT_DIR"
VENV_DIR=.venv
if [ ! -d "$VENV_DIR" ]; then
  python -m venv "$VENV_DIR"
fi
# shellcheck source=/dev/null
source "$VENV_DIR/bin/activate"
python -m pip install -U pip
python -m pip install -r requirements-dev.txt

echo "Running pytest..."
pytest -q

echo "Running perf_test.py..."
python perf_test.py

echo "Smoke check client vs server mode..."
python - <<'PY'
from src.gateway import Gateway
from src.config import load_product_types_config

cfg = load_product_types_config('tests/data/product_types.yml')
client = Gateway(cfg, mode='client'); client.refresh_from_discovery()
server = Gateway(cfg, mode='server'); server.refresh_from_discovery()
print('CLIENT keywords S2:', client.get_registry()['S2_MSI_L2A']['keywords'])
print('SERVER keywords S2:', server.get_registry()['S2_MSI_L2A']['keywords'])
PY

echo " All checks done"
