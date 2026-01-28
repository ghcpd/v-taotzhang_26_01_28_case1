from __future__ import annotations

import json
import logging
import os
from typing import Any, Dict
from urllib.error import URLError
from urllib.parse import urlparse
from urllib.request import urlopen

logger = logging.getLogger("utils")


def is_server_mode(mode: str) -> bool:
    """
    mode is either 'client' or 'server'
    """
    return mode.strip().lower() == "server"


def deep_merge(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
    """
    Recursively merges dictionaries; override wins.
    Lists/scalars replace base value.
    """
    merged: Dict[str, Any] = dict(base)
    for key, override_value in override.items():
        base_value = merged.get(key)
        if isinstance(base_value, dict) and isinstance(override_value, dict):
            merged[key] = deep_merge(base_value, override_value)
        else:
            merged[key] = override_value
    return merged


def load_json_from_reference(reference: str, config_path: str) -> Dict[str, Any]:
    """Load JSON from local path or HTTP/HTTPS URL; returns dict or empty dict on error."""
    parsed = urlparse(reference)
    try:
        if parsed.scheme in {"http", "https"}:
            with urlopen(reference, timeout=10) as response:  # noqa: S310 - controlled URLs
                payload = response.read().decode("utf-8")
        else:
            base_dir = os.path.dirname(os.path.abspath(config_path))
            resolved = reference
            if not os.path.isabs(reference):
                resolved = os.path.join(base_dir, reference)
            with open(resolved, "r", encoding="utf-8") as handle:
                payload = handle.read()
    except (OSError, URLError, TimeoutError, ValueError) as exc:
        logger.warning("Failed to load external metadata from %s: %s", reference, exc)
        return {}

    try:
        data = json.loads(payload)
    except json.JSONDecodeError as exc:
        logger.warning("Invalid JSON in external metadata %s: %s", reference, exc)
        return {}

    if not isinstance(data, dict):
        logger.warning("External metadata %s root is not an object", reference)
        return {}

    return data
