import json
import logging
import os
from typing import Any, Dict, Optional

import requests

logger = logging.getLogger(__name__)

def is_server_mode(mode: str) -> bool:
    """
    mode is either 'client' or 'server'
    """
    return mode.strip().lower() == "server"

def deep_merge(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
    """
    Recursively merge two dictionaries.

    - `override` wins for conflicts.
    - Nested dicts are merged recursively.
    - Non-dict values (lists/scalars/None) replace the base value.
    - Inputs are not mutated; a new dict is returned.
    """
    if not isinstance(base, dict):
        # If base isn't a dict, override replaces it entirely
        return override
    if not isinstance(override, dict):
        return override

    merged: Dict[str, Any] = dict(base)
    for key, override_val in override.items():
        if key in merged and isinstance(merged[key], dict) and isinstance(override_val, dict):
            merged[key] = deep_merge(merged[key], override_val)
        else:
            merged[key] = override_val
    return merged


def _is_http_url(ref: str) -> bool:
    return ref.lower().startswith("http://") or ref.lower().startswith("https://")


def load_json_from_ref(ref: str, base_dir: Optional[str] = None, *, logger_override=None) -> Dict[str, Any]:
    """
    Load JSON content from a path or HTTP(S) URL.

    - Relative file paths are resolved against `base_dir` when provided.
    - Returns an empty dict on any error (missing file, HTTP errors, parse errors, root not dict).
    - Logs warnings instead of raising to keep caller behavior resilient.
    """
    log = logger_override or logger

    if not ref or not isinstance(ref, str):
        log.warning("External metadata reference is empty or not a string; skipping")
        return {}

    ref = ref.strip()
    try:
        if _is_http_url(ref):
            try:
                resp = requests.get(ref, timeout=5)
                resp.raise_for_status()
                data = resp.json()
            except (requests.RequestException, json.JSONDecodeError) as e:
                log.warning("Failed to load external metadata from URL %s: %s", ref, e)
                return {}
        else:
            # Treat as filesystem path
            path = ref
            if base_dir and not os.path.isabs(path):
                path = os.path.join(base_dir, path)
            if not os.path.exists(path):
                log.warning("External metadata file not found: %s", path)
                return {}
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
            except (OSError, json.JSONDecodeError) as e:
                log.warning("Failed to load external metadata from file %s: %s", path, e)
                return {}

        if not isinstance(data, dict):
            log.warning("External metadata root must be an object/dict, got %s; ignoring", type(data).__name__)
            return {}

        return data
    except Exception as e:  # Guardrail: ensure no unexpected exception escapes
        log.warning("Unexpected error while loading external metadata from %s: %s", ref, e)
        return {}
