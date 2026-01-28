import logging
from typing import Any, Dict

from .config import ProductTypesConfig
from .discovery import ProviderDiscovery
from .utils import deep_merge, is_server_mode, load_external_json

logger = logging.getLogger("gateway")


class Gateway:
    """Maintains a registry of product types.

    - Client mode: registry is built from discovery only.
    - Server mode: start from discovery output, then apply per-product-type external JSON
      overrides (deep-merged; override wins).
    """

    def __init__(self, product_types_config: ProductTypesConfig, mode: str = "client"):
        self.product_types_config = product_types_config
        self.mode = mode
        self._registry: Dict[str, Dict[str, Any]] = {}

    def refresh_from_discovery(self) -> None:
        """Refresh internal registry.

        Discovery output is always the base.
        External JSON overrides are applied only in server mode.
        """
        discovered = ProviderDiscovery().discover_product_types()
        registry: Dict[str, Dict[str, Any]] = {k: dict(v) for k, v in discovered.items()}

        if is_server_mode(self.mode):
            for pid, meta in list(registry.items()):
                cfg = self.product_types_config.get(pid)
                ref = cfg.get("external_metadata") if isinstance(cfg, dict) else None
                if not ref:
                    continue

                override = load_external_json(ref, base_dir=self.product_types_config.base_dir, logger=logger)
                if override:
                    registry[pid] = deep_merge(meta, override)

        self._registry = registry

    def get_registry(self) -> Dict[str, Dict[str, Any]]:
        return self._registry
