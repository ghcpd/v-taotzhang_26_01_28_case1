import json
import logging
import os
from pathlib import Path
from typing import Any, Dict, Optional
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
    Recursively merges override dictionary into base dictionary.
    
    Rules:
    - For dict values: recursively merge
    - For non-dict values (lists, scalars): override replaces base
    - Override always wins on key conflicts
    
    Args:
        base: Base dictionary (will not be modified)
        override: Override dictionary with precedence
        
    Returns:
        New merged dictionary
    """
    result = dict(base)
    
    for key, override_value in override.items():
        if key in result and isinstance(result[key], dict) and isinstance(override_value, dict):
            # Both are dicts - recursively merge
            result[key] = deep_merge(result[key], override_value)
        else:
            # Override wins (list, scalar, or new key)
            result[key] = override_value
    
    return result

def load_json_from_path_or_url(
    source: str,
    base_dir: Optional[str] = None
) -> Optional[Dict[str, Any]]:
    """
    Load JSON from a local file path or HTTP(S) URL.
    
    Args:
        source: Path or URL to JSON file
        base_dir: Base directory for resolving relative paths
        
    Returns:
        Parsed JSON as dict, or None if loading fails
    """
    try:
        # Check if it's a URL
        parsed = urlparse(source)
        if parsed.scheme in ('http', 'https'):
            # Load from URL
            logger.info(f"Loading external JSON from URL: {source}")
            with urlopen(source) as response:
                data = json.loads(response.read().decode('utf-8'))
        else:
            # Treat as file path
            path = Path(source)
            
            # Resolve relative paths
            if not path.is_absolute() and base_dir:
                path = Path(base_dir) / path
            
            logger.info(f"Loading external JSON from file: {path}")
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
        
        # Validate root is a dict
        if not isinstance(data, dict):
            logger.warning(f"External JSON from {source} is not a dict (got {type(data).__name__}), treating as empty")
            return None
            
        return data
        
    except FileNotFoundError:
        logger.warning(f"External JSON file not found: {source}")
        return None
    except json.JSONDecodeError as e:
        logger.warning(f"Invalid JSON in {source}: {e}")
        return None
    except Exception as e:
        logger.warning(f"Failed to load external JSON from {source}: {e}")
        return None
