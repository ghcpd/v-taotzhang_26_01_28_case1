from typing import Any, Dict

def is_server_mode(mode: str) -> bool:
    """
    mode is either 'client' or 'server'
    """
    return mode.strip().lower() == "server"

def deep_merge(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
    """
    Placeholder. Enhance as needed:
    - dict values should merge recursively
    - override wins
    - lists/scalars replace base
    """
    base.update(override)
    return base
