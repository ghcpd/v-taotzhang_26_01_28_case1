import argparse
import logging
import os
import random
import string
import time
from typing import Dict, Any

from src.utils import deep_merge


def random_dict(depth: int, breadth: int) -> Dict[str, Any]:
    if depth <= 0:
        return {"v": "".join(random.choices(string.ascii_letters, k=8))}
    out: Dict[str, Any] = {}
    for i in range(breadth):
        key = f"k{i}"
        if i % 3 == 0:
            out[key] = random_dict(depth - 1, breadth)
        elif i % 3 == 1:
            out[key] = [random.randint(0, 100) for _ in range(5)]
        else:
            out[key] = random.random()
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Perf test: deep-merge override across many product types")
    parser.add_argument("--n", type=int, default=2000, help="Number of product types")
    parser.add_argument("--depth", type=int, default=3, help="Nested dict depth")
    parser.add_argument("--breadth", type=int, default=6, help="Keys per level")
    args = parser.parse_args()

    logging.basicConfig(level=logging.WARNING)

    base = random_dict(args.depth, args.breadth)
    override = random_dict(args.depth, args.breadth)

    t0 = time.perf_counter()
    for _ in range(args.n):
        _ = deep_merge(base, override)
    dt = time.perf_counter() - t0

    per = dt / max(args.n, 1)
    print(f"Merged {args.n} product types in {dt:.4f}s")
    print(f"Avg per product type: {per * 1000:.4f} ms")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
