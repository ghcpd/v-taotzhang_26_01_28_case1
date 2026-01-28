import logging
from typing import Dict, Any

from .config import ProductTypesConfig
from .discovery import ProviderDiscovery
from .utils import is_server_mode

logger = logging.getLogger("gateway")

class Gateway:
    """
    Maintains a registry of product types.

    - In client mode: registry is built from discovery only.
    - In server mode: should start from client-mode discovery output,
      then override with external JSON specified per product type in product_types.yml.
    """

    def __init__(self, product_types_config: ProductTypesConfig, mode: str = "client"):
        self.product_types_config = product_types_config
        self.mode = mode
        self._registry: Dict[str, Dict[str, Any]] = {}

    def refresh_from_discovery(self) -> None:
        """Refresh internal registry from provider discovery (client-mode source of truth)."""
        discovered = ProviderDiscovery().discover_product_types()
        # Existing behavior: just copy discovered values
        self._registry = {k: dict(v) for k, v in discovered.items()}

    def get_registry(self) -> Dict[str, Dict[str, Any]]:
        return self._registry
