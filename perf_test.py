"""
perf_test.py - basic performance validation of applying overrides/deep-merge across many product types
"""
import json
import tempfile
import time
from pathlib import Path

from src.config import load_product_types_config
from src.gateway import Gateway
from src.discovery import ProviderDiscovery


def _generate_discovery(n: int):
    return {
        f"PT_{i}": {
            "title": f"Product {i}",
            "description": "Discovered description",
            "meta": {"platform": f"Platform-{i%5}", "processingLevel": f"L{i%3}"},
        }
        for i in range(n)
    }


def _generate_overrides(dir_path: Path, n: int):
    yml_lines = ["product_types:"]
    for i in range(n):
        pid = f"PT_{i}"
        override = {
            "description": f"Override description {i}",
            "meta": {"processingLevel": f"L{i%7}-OVR", "extra": {"owner": "server"}},
        }
        file_path = dir_path / f"{pid}.json"
        file_path.write_text(json.dumps(override), encoding="utf-8")
        yml_lines.append(f"  {pid}:")
        yml_lines.append(f"    external_metadata: {file_path.name}")
    yml_path = dir_path / "product_types.yml"
    yml_path.write_text("\n".join(yml_lines) + "\n", encoding="utf-8")
    return yml_path


def run(n: int = 2000):
    # Monkeypatch discovery
    ProviderDiscovery.discover_product_types = lambda self: _generate_discovery(n)

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        yml_path = _generate_overrides(tmp_path, n)
        cfg = load_product_types_config(str(yml_path))
        gateway = Gateway(cfg, mode="server")

        t0 = time.perf_counter()
        gateway.refresh_from_discovery()
        t1 = time.perf_counter()
        reg = gateway.get_registry()

        assert len(reg) == n
        # Spot-check a few entries
        for i in (0, n // 2, n - 1):
            pid = f"PT_{i}"
            meta = reg[pid]["meta"]
            assert meta["processingLevel"].endswith("-OVR")
            assert meta["extra"]["owner"] == "server"

        total = t1 - t0
        print(f" Perf test completed for {n} product types")
        print(f" Total time: {total:.4f}s; per product: {total/n*1000:.4f} ms")


if __name__ == "__main__":
    run()
