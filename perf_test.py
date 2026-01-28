from __future__ import annotations

import time
from typing import Dict, Any

from src.utils import deep_merge


def build_payload(idx: int) -> Dict[str, Any]:
    return {
        "title": f"Product {idx}",
        "description": "Base description",
        "keywords": ["base", "test", "perf"],
        "meta": {
            "platform": "ExampleSat",
            "processingLevel": "L1",
            "nested": {"a": 1, "b": 2},
        },
    }


def build_override(idx: int) -> Dict[str, Any]:
    return {
        "description": f"Override {idx}",
        "keywords": ["override", "perf"],
        "meta": {"processingLevel": "L2", "nested": {"b": 99, "c": 3}},
    }


def run_perf(count: int = 2000) -> None:
    base = [build_payload(i) for i in range(count)]
    overrides = [build_override(i) for i in range(count)]

    t0 = time.perf_counter()
    merged = [deep_merge(b, o) for b, o in zip(base, overrides)]
    t1 = time.perf_counter()

    total = t1 - t0
    print("=== Perf Test ===")
    print(f"count: {count}")
    print(f"total_seconds: {total:.6f}")
    print(f"avg_seconds: {total / count:.8f}")
    print(f"sample: {merged[0]}")


if __name__ == "__main__":
    run_perf()
