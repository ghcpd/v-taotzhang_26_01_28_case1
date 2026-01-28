import logging
from typing import Dict, Any

from .config import ProductTypesConfig
from .discovery import ProviderDiscovery
from .utils import deep_merge, is_server_mode, load_json_from_reference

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
        self._registry = {k: dict(v) for k, v in discovered.items()}

        if not is_server_mode(self.mode):
            return

        for product_type_id, discovered_entry in list(self._registry.items()):
            external_ref = self.product_types_config.get_external_metadata_ref(product_type_id)
            if not external_ref:
                continue
            override = load_json_from_reference(external_ref, self.product_types_config.config_path)
            if not override:
                continue
            self._registry[product_type_id] = deep_merge(discovered_entry, override)

    def get_registry(self) -> Dict[str, Dict[str, Any]]:
        return self._registry
