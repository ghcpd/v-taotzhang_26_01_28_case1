import logging
from typing import Dict, Any

from .config import ProductTypesConfig
from .discovery import ProviderDiscovery
from .utils import is_server_mode, deep_merge, load_json_from_source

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
        """Refresh internal registry from provider discovery (client-mode source of truth).

        In server mode, apply external JSON overrides per product type after discovery.
        """
        discovered = ProviderDiscovery().discover_product_types()
        # Start from discovered values
        self._registry = {k: dict(v) for k, v in discovered.items()}

        if not is_server_mode(self.mode):
            return

        # Apply external overrides where configured
        for product_type_id, cfg in self.product_types_config.source.items():
            ext_ref = self.product_types_config.get_external_metadata_ref(product_type_id)
            if not ext_ref:
                continue

            override_data = load_json_from_source(ext_ref, base_dir=self.product_types_config.config_dir, logger=logger)
            if not override_data:
                # load_json_from_source already logged warnings
                continue

            base_data = self._registry.get(product_type_id, {})
            merged = deep_merge(base_data, override_data, inplace=False)
            self._registry[product_type_id] = merged

    def get_registry(self) -> Dict[str, Dict[str, Any]]:
        return self._registry
