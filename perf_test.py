import os
import tempfile
import time

from src.config import load_product_types_config, ProductTypesConfig
from src.gateway import Gateway
from src.discovery import ProviderDiscovery


def main():
    N = 500  # number of product types to simulate
    print(f"Perf test: {N} product types with overrides")
    with tempfile.TemporaryDirectory() as tmp:
        # Write a single override file reused by all product types
        override_path = os.path.join(tmp, "override.json")
        with open(override_path, "w", encoding="utf-8") as f:
            f.write('{"meta": {"processingLevel": "OVERRIDE"}, "keywords": ["override"]}')

        # Write product_types.yml
        yml_path = os.path.join(tmp, "product_types.yml")
        with open(yml_path, "w", encoding="utf-8") as f:
            for i in range(N):
                f.write(f"PT_{i}:\n  external_metadata: {override_path}\n")

        # Build config object manually (avoid YAML formatting complexity for many entries)
        source = {f"PT_{i}": {"external_metadata": override_path} for i in range(N)}
        cfg = ProductTypesConfig(source=source, config_path=yml_path)

        # Monkeypatch discovery to return N product types
        orig_discover = ProviderDiscovery.discover_product_types

        def fake_discover(self):
            return {f"PT_{i}": {"title": f"Product {i}", "meta": {"processingLevel": f"L{i}"}} for i in range(N)}

        ProviderDiscovery.discover_product_types = fake_discover
        try:
            gw = Gateway(cfg, mode="server")
            start = time.perf_counter()
            gw.refresh_from_discovery()
            duration = time.perf_counter() - start
            per_item = duration / N
            print(f"Total time: {duration:.4f}s; per product: {per_item*1000:.3f} ms")
        finally:
            ProviderDiscovery.discover_product_types = orig_discover


if __name__ == "__main__":
    main()
