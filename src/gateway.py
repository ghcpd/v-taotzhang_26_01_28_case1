import logging
from typing import Dict, Any

from .config import ProductTypesConfig
from .discovery import ProviderDiscovery
from .utils import is_server_mode, deep_merge, load_json_from_ref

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

        if is_server_mode(self.mode):
            self._apply_external_overrides()

    def get_registry(self) -> Dict[str, Dict[str, Any]]:
        return self._registry

    def _apply_external_overrides(self) -> None:
        """
        Apply external JSON overrides per product type in server mode.
        - overrides not applied if external_metadata missing/invalid
        - deep merge semantics
        """
        for product_type_id, current in list(self._registry.items()):
            ref = self.product_types_config.get_external_metadata_ref(product_type_id)
            if not ref:
                continue
            external = load_json_from_ref(ref, base_dir=self.product_types_config.config_dir, logger=logger)
            if not external:
                continue
            merged = deep_merge(current, external)
            self._registry[product_type_id] = merged
