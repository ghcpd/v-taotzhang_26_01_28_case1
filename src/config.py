import logging
import os
from dataclasses import dataclass
from typing import Dict, Any

import yaml

logger = logging.getLogger("config")

@dataclass
class ProductTypesConfig:
    """Holds the loaded product types config (usually from product_types.yml)."""
    source: Dict[str, Dict[str, Any]]
    config_path: str

    def get(self, product_type_id: str) -> Dict[str, Any]:
        return self.source.get(product_type_id, {})

    def get_external_metadata_ref(self, product_type_id: str) -> str | None:
        entry = self.get(product_type_id)
        ref = entry.get("external_metadata") if isinstance(entry, dict) else None
        return ref if isinstance(ref, str) and ref.strip() else None


def load_product_types_config(path: str) -> ProductTypesConfig:
    """Load product types config from YAML; returns empty config on errors."""
    if not os.path.exists(path):
        logger.warning("product_types.yml not found: %s", path)
        return ProductTypesConfig(source={}, config_path=path)

    try:
        with open(path, "r", encoding="utf-8") as handle:
            data = yaml.safe_load(handle) or {}
    except Exception as exc:  # noqa: BLE001 - keep resilient
        logger.warning("Failed to parse product_types.yml (%s): %s", path, exc)
        return ProductTypesConfig(source={}, config_path=path)

    if not isinstance(data, dict):
        logger.warning("product_types.yml root should be a mapping, got %s", type(data).__name__)
        data = {}

    source: Dict[str, Dict[str, Any]] = {}
    for product_type_id, entry in data.items():
        if isinstance(entry, dict):
            source[str(product_type_id)] = dict(entry)
        else:
            logger.warning("product_types.yml entry for %s is not a mapping", product_type_id)
            source[str(product_type_id)] = {}

    return ProductTypesConfig(source=source, config_path=path)
