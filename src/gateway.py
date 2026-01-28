import copy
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
        # Existing behavior: copy discovered values (client-mode authoritative)
        self._registry = {k: copy.deepcopy(v) for k, v in discovered.items()}

        # Server-mode enhancement: apply external JSON overrides per product type
        if is_server_mode(self.mode):
            self._apply_external_overrides()

    def get_registry(self) -> Dict[str, Dict[str, Any]]:
        return self._registry

    def _apply_external_overrides(self) -> None:
        if not self.product_types_config:
            return

        for product_type_id, cfg in self.product_types_config.source.items():
            ref = self.product_types_config.get_external_metadata_ref(product_type_id)
            if not ref:
                continue
            overrides = load_json_from_ref(ref, base_dir=self.product_types_config.base_dir, logger_override=logger)
            if not overrides:
                # Warnings are already logged by loader; keep discovered metadata unchanged
                continue

            base = self._registry.get(product_type_id, {})
            # If product type not discovered, we can still set it to overrides for completeness
            merged = deep_merge(base, overrides) if base else copy.deepcopy(overrides)
            self._registry[product_type_id] = merged
