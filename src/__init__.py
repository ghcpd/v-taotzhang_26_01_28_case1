"""
Product Type Metadata Configuration System

This package provides a flexible configuration subsystem for managing
product type metadata with support for external JSON overrides.
"""

__version__ = "1.0.0"

from .config import ProductTypesConfig
from .gateway import Gateway
from .discovery import ProviderDiscovery
from .utils import deep_merge, load_json_from_path_or_url, is_server_mode

__all__ = [
    "ProductTypesConfig",
    "Gateway",
    "ProviderDiscovery",
    "deep_merge",
    "load_json_from_path_or_url",
    "is_server_mode",
]
