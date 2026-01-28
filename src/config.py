import os
from dataclasses import dataclass
from typing import Dict, Any, Optional

import yaml

@dataclass
class ProductTypesConfig:
    """Holds the loaded product types config (usually from product_types.yml)."""
    source: Dict[str, Dict[str, Any]]
    config_path: str

    def get(self, product_type_id: str) -> Dict[str, Any]:
        return self.source.get(product_type_id, {})

    @property
    def config_dir(self) -> str:
        return os.path.dirname(os.path.abspath(self.config_path)) if self.config_path else os.getcwd()

    def get_external_metadata_ref(self, product_type_id: str) -> Optional[str]:
        cfg = self.get(product_type_id)
        ref = cfg.get("external_metadata") if isinstance(cfg, dict) else None
        return ref


def load_product_types_config(path: str) -> ProductTypesConfig:
    """
    Load product_types.yml and return ProductTypesConfig.
    Expected structure:
    product_type_id:
      title: ...
      external_metadata: <path-or-url>
      ... other metadata ...
    """
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    if not isinstance(data, dict):
        raise ValueError(f"Invalid product_types config in {path}: expected mapping at root")
    # Ensure each entry is a dict
    normalized: Dict[str, Dict[str, Any]] = {}
    for k, v in data.items():
        if v is None:
            normalized[k] = {}
        elif isinstance(v, dict):
            normalized[k] = v
        else:
            raise ValueError(f"Invalid product type entry for {k}: expected mapping, got {type(v)}")
    return ProductTypesConfig(source=normalized, config_path=path)
