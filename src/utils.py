import json
import os
import urllib.request
from typing import Any, Dict, Optional


def is_server_mode(mode: str) -> bool:
    """Return True when running in server mode."""
    return mode.strip().lower() == "server"


def deep_merge(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
    """Deep-merge two dictionaries.

    Rules:
    - Dict values merge recursively
    - Override wins on conflicts
    - Lists/scalars replace the base value

    Note: does not mutate the input dictionaries.
    """

    def _merge(a: Any, b: Any) -> Any:
        if isinstance(a, dict) and isinstance(b, dict):
            out: Dict[str, Any] = {k: _merge(a[k], b[k]) if k in a else b[k] for k in b}
            # bring over keys only in a
            for k, v in a.items():
                if k not in out:
                    out[k] = v
            return out
        # for non-dicts (including lists/scalars), override replaces
        return b

    return _merge(base, override)


def load_external_json(
    ref: str,
    *,
    base_dir: str,
    logger,
    timeout_seconds: float = 5.0,
) -> Dict[str, Any]:
    """Load override JSON from a local path or HTTP(S) URL.

    - Relative local paths are resolved against base_dir (directory of product_types.yml)
    - Any failure returns {} and logs a warning
    - If JSON root is not a dict, returns {} and logs a warning
    """
    if not ref or not str(ref).strip():
        return {}

    ref = str(ref).strip()
    try:
        if ref.lower().startswith("http://") or ref.lower().startswith("https://"):
            req = urllib.request.Request(ref, headers={"User-Agent": "product-types-config/1.0"})
            with urllib.request.urlopen(req, timeout=timeout_seconds) as resp:
                raw = resp.read().decode("utf-8")
        else:
            path = ref
            if not os.path.isabs(path):
                path = os.path.normpath(os.path.join(base_dir, path))
            with open(path, "r", encoding="utf-8") as f:
                raw = f.read()

        data = json.loads(raw)
        if not isinstance(data, dict):
            logger.warning(
                "External metadata JSON root must be an object/dict; got %s from %s. Ignoring.",
                type(data).__name__,
                ref,
            )
            return {}
        return data
    except Exception as e:
        logger.warning("Failed to load external metadata from %s: %s. Ignoring.", ref, e)
        return {}
