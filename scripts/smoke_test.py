from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT))

from src.config import load_product_types_config  # noqa: E402
from src.gateway import Gateway  # noqa: E402


def run_smoke() -> None:
    config = load_product_types_config(str(ROOT / "product_types.yml"))

    client = Gateway(config, mode="client")
    server = Gateway(config, mode="server")

    t0 = time.perf_counter()
    client.refresh_from_discovery()
    t1 = time.perf_counter()
    server.refresh_from_discovery()
    t2 = time.perf_counter()

    client_registry = client.get_registry()
    server_registry = server.get_registry()

    print("=== Client Registry ===")
    print(json.dumps(client_registry, indent=2))
    print("=== Server Registry ===")
    print(json.dumps(server_registry, indent=2))

    print("=== Metrics ===")
    print(f"client_refresh_seconds: {t1 - t0:.6f}")
    print(f"server_refresh_seconds: {t2 - t1:.6f}")
    if server_registry:
        print(f"per_product_avg_seconds: {(t2 - t1) / len(server_registry):.6f}")


if __name__ == "__main__":
    run_smoke()
