import json
import os
import tempfile
import time
from contextlib import contextmanager
from typing import Dict, Any

from src.config import ProductTypesConfig
from src.gateway import Gateway
from src.discovery import ProviderDiscovery


@contextmanager
def patched_discovery(discovered: Dict[str, Dict[str, Any]]):
    """Temporarily patch ProviderDiscovery.discover_product_types to return `discovered`."""
    original = ProviderDiscovery.discover_product_types
    ProviderDiscovery.discover_product_types = lambda self: discovered  # type: ignore
    try:
        yield
    finally:
        ProviderDiscovery.discover_product_types = original  # type: ignore


def make_config_with_override(tmpdir: str, num: int) -> ProductTypesConfig:
    # Create a single override file reused by all product types
    override_path = os.path.join(tmpdir, "override.json")
    with open(override_path, "w", encoding="utf-8") as f:
        json.dump({"meta": {"override": True}, "keywords": ["override"]}, f)

    cfg_map: Dict[str, Dict[str, Any]] = {
        f"PT_{i}": {"external_metadata": override_path} for i in range(num)
    }
    cfg_path = os.path.join(tmpdir, "product_types.yml")
    with open(cfg_path, "w", encoding="utf-8") as f:
        # Write minimal YAML by hand to avoid extra dependency usage here
        for k, v in cfg_map.items():
            f.write(f"{k}:\n  external_metadata: {override_path}\n")

    return ProductTypesConfig(source=cfg_map, config_path=cfg_path)


def generate_discovered(num: int) -> Dict[str, Dict[str, Any]]:
    return {
        f"PT_{i}": {
            "title": f"Product {i}",
            "keywords": ["k", str(i)],
            "meta": {"index": i, "nested": {"a": 1}},
        }
        for i in range(num)
    }


def run_perf(num: int = 2000):
    discovered = generate_discovered(num)

    with tempfile.TemporaryDirectory() as tmpdir:
        cfg = make_config_with_override(tmpdir, num)
        gw_client = Gateway(product_types_config=cfg, mode="client")
        gw_server = Gateway(product_types_config=cfg, mode="server")

        with patched_discovery(discovered):
            t0 = time.perf_counter()
            gw_client.refresh_from_discovery()
            t1 = time.perf_counter()

            gw_server.refresh_from_discovery()
            t2 = time.perf_counter()

    client_time = t1 - t0
    server_time = t2 - t1
    total_time = t2 - t0
    per_pt_server = server_time / num if num else 0

    print("Perf results")
    print(f"  Product types: {num}")
    print(f"  Client refresh time: {client_time:.4f}s")
    print(f"  Server refresh time (with overrides): {server_time:.4f}s")
    print(f"  Total time: {total_time:.4f}s")
    print(f"  Server per-product-type avg: {per_pt_server*1000:.4f} ms")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Perf test for applying external overrides")
    parser.add_argument("--num", type=int, default=2000, help="Number of product types")
    args = parser.parse_args()
    run_perf(num=args.num)
