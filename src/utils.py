import copy
import json
import logging
import os
from typing import Any, Dict, Optional


def is_server_mode(mode: str) -> bool:
    """
    mode is either 'client' or 'server'
    """
    return mode.strip().lower() == "server"


def deep_merge(base: Dict[str, Any], override: Dict[str, Any], *, inplace: bool = False) -> Dict[str, Any]:
    """
    Recursively merge dictionaries.

    - Dict values merge recursively (override wins for conflicting keys)
    - Lists/scalars replace base values
    - Returns merged dict; `inplace=False` (default) avoids mutating `base`
    """
    if base is None:
        base = {}
    if override is None:
        return copy.deepcopy(base) if not inplace else base

    if not isinstance(base, dict) or not isinstance(override, dict):
        # If either is not a dict, override replaces base entirely
        return copy.deepcopy(override)

    result = base if inplace else copy.deepcopy(base)
    for key, override_val in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(override_val, dict):
            result[key] = deep_merge(result[key], override_val, inplace=True)
        else:
            result[key] = copy.deepcopy(override_val)
    return result


def load_json_from_source(source: str, base_dir: Optional[str] = None, logger: Optional[logging.Logger] = None) -> Dict[str, Any]:
    """
    Load JSON from a local path (relative to base_dir if provided) or http(s) URL.

    Returns a dict if JSON root is a mapping; otherwise returns empty dict and logs a warning.
    On any failure, returns empty dict and logs a warning.
    """
    log = logger or logging.getLogger("utils")
    if not source:
        return {}

    def _warn(msg: str, exc: Optional[Exception] = None):
        if exc:
            log.warning("%s: %s", msg, exc)
        else:
            log.warning("%s", msg)

    try:
        if source.startswith("http://") or source.startswith("https://"):
            try:
                import requests  # lazy import to keep base deps minimal
            except ImportError as exc:
                _warn(f"requests not installed; cannot fetch URL {source}", exc)
                return {}
            resp = requests.get(source, timeout=10)
            resp.raise_for_status()
            data = resp.text
        else:
            path = source
            if base_dir and not os.path.isabs(path):
                path = os.path.join(base_dir, path)
            if not os.path.exists(path):
                _warn(f"External metadata file not found: {path}")
                return {}
            with open(path, "r", encoding="utf-8-sig") as f:
                data = f.read()

        parsed = json.loads(data)
        if not isinstance(parsed, dict):
            _warn(f"External metadata root is not a JSON object for source {source}; ignoring")
            return {}
        return parsed
    except Exception as exc:  # noqa: BLE001
        _warn(f"Failed to load external metadata from {source}", exc)
        return {}

