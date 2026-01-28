import logging
from typing import Dict, Any

from .config import ProductTypesConfig
from .discovery import ProviderDiscovery
from .utils import is_server_mode, deep_merge, load_json_from_path_or_url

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
        # Start with discovered values (client-mode behavior)
        self._registry = {k: dict(v) for k, v in discovered.items()}
        
        # In server mode, apply external JSON overrides per product type
        if is_server_mode(self.mode):
            self._apply_external_overrides()

    def _apply_external_overrides(self) -> None:
        """
        Apply external JSON overrides to each product type in the registry.
        Only called in server mode.
        """
        config_dir = self.product_types_config.get_config_dir()
        
        for product_type_id in list(self._registry.keys()):
            external_path = self.product_types_config.get_external_metadata_path(product_type_id)
            
            if not external_path:
                # No external metadata specified for this product type
                continue
            
            logger.info(f"Applying external override for {product_type_id} from {external_path}")
            
            # Load external JSON
            external_data = load_json_from_path_or_url(external_path, config_dir)
            
            if external_data is None:
                # Loading failed (warning already logged in utils)
                continue
            
            # Apply deep merge: discovered base + external override
            base_data = self._registry[product_type_id]
            merged_data = deep_merge(base_data, external_data)
            self._registry[product_type_id] = merged_data
            
            logger.info(f"Successfully applied external override for {product_type_id}")

    def get_registry(self) -> Dict[str, Dict[str, Any]]:
        return self._registry
