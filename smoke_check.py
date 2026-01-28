import argparse
import json
import logging
import os
import time

from src.config import load_product_types_config
from src.gateway import Gateway


def main() -> int:
    parser = argparse.ArgumentParser(description="Smoke check: client vs server mode registry")
    parser.add_argument(
        "--config",
        default=os.path.join("examples", "product_types.yml"),
        help="Path to product_types.yml",
    )
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")

    cfg = load_product_types_config(args.config)

    t0 = time.perf_counter()

    gw_client = Gateway(cfg, mode="client")
    gw_client.refresh_from_discovery()

    gw_server = Gateway(cfg, mode="server")
    gw_server.refresh_from_discovery()

    dt = time.perf_counter() - t0

    client = gw_client.get_registry()
    server = gw_server.get_registry()

    print("=== Client mode (discovery only) ===")
    print(json.dumps(client, indent=2, sort_keys=True))
    print("\n=== Server mode (discovery + override) ===")
    print(json.dumps(server, indent=2, sort_keys=True))

    # basic assertions
    assert client["S2_MSI_L2A"]["description"] == "Discovered description"
    assert server["S2_MSI_L2A"]["description"] == "Overridden description (server mode)"
    assert server["S2_MSI_L2A"]["meta"]["platform"] == "Sentinel-2"  # preserved
    assert server["S2_MSI_L2A"]["meta"]["processingLevel"] == "L2A-OVERRIDE"  # overridden

    print(f"\nOK: smoke check passed in {dt:.4f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
