"""
Smoke check comparing client vs server mode registry outputs.
"""
import json
import os
from pprint import pprint

from src.config import load_product_types_config
from src.discovery import ProviderDiscovery
from src.gateway import Gateway


def main():
    fixtures_dir = os.path.join(os.path.dirname(__file__), "tests", "fixtures")
    cfg_path = os.path.join(fixtures_dir, "product_types.yml")
    cfg = load_product_types_config(cfg_path)

    client = Gateway(cfg, mode="client")
    server = Gateway(cfg, mode="server")

    client.refresh_from_discovery()
    server.refresh_from_discovery()

    print("=== Client mode registry ===")
    pprint(client.get_registry())

    print("\n=== Server mode registry (with external overrides) ===")
    pprint(server.get_registry())

    # Highlight differences for discovered product types
    discovered = ProviderDiscovery().discover_product_types()
    diffs = {}
    for k in discovered.keys():
        if client.get_registry().get(k) != server.get_registry().get(k):
            diffs[k] = {
                "client": client.get_registry().get(k),
                "server": server.get_registry().get(k),
            }
    if diffs:
        print("\n=== Differences (client vs server) ===")
        print(json.dumps(diffs, indent=2))
    else:
        print("\nNo differences detected (unexpected for this fixture)")


if __name__ == "__main__":
    main()
