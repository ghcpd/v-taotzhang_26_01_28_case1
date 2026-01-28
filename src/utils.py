import json
import logging
import os
from typing import Any, Dict, Optional
from urllib.parse import urlparse

import requests

def is_server_mode(mode: str) -> bool:
    """
    mode is either 'client' or 'server'
    """
    return mode.strip().lower() == "server"

def deep_merge(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
    """
    Recursively merge dictionaries.
    - override wins
    - lists/scalars replace base
    - returns a new dict; does not mutate inputs
    """
    def _merge(b: Any, o: Any) -> Any:
        if isinstance(b, dict) and isinstance(o, dict):
            merged = dict(b)
            for k, v in o.items():
                merged[k] = _merge(b.get(k), v)
            return merged
        # lists/scalars replace base
        return o

    return _merge(base or {}, override or {})


def is_url(ref: str) -> bool:
    try:
        parsed = urlparse(ref)
        return parsed.scheme in ("http", "https")
    except Exception:
        return False


def load_json_from_ref(ref: str, base_dir: Optional[str] = None, logger: Optional[logging.Logger] = None) -> Dict[str, Any]:
    """
    Load JSON from a local path (relative paths resolved from base_dir) or HTTP/HTTPS URL.
    - returns a dict (root must be object); otherwise returns {} and logs warning
    - never raises; logs warnings on failure
    """
    logger = logger or logging.getLogger(__name__)

    if not ref:
        logger.warning("Empty external_metadata reference provided")
        return {}

    try:
        if is_url(ref):
            resp = requests.get(ref, timeout=5)
            if resp.status_code != 200:
                logger.warning("Failed to fetch external metadata from %s (status %s)", ref, resp.status_code)
                return {}
            data = resp.json()
        else:
            path = ref
            if base_dir and not os.path.isabs(path):
                path = os.path.join(base_dir, path)
            path = os.path.expanduser(path)
            if not os.path.exists(path):
                logger.warning("External metadata file not found: %s", path)
                return {}
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)

        if not isinstance(data, dict):
            logger.warning("External metadata at %s is not a JSON object; ignoring", ref)
            return {}
        return data
    except Exception as e:
        logger.warning("Failed to load external metadata from %s: %s", ref, e)
        return {}
