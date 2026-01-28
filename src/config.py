import os
from dataclasses import dataclass
from typing import Dict, Any

import yaml


@dataclass
class ProductTypesConfig:
    """Holds the loaded product types config (usually from product_types.yml)."""

    source: Dict[str, Dict[str, Any]]
    config_path: str

    @property
    def config_dir(self) -> str:
        return os.path.dirname(os.path.abspath(self.config_path)) if self.config_path else os.getcwd()

    def get(self, product_type_id: str) -> Dict[str, Any]:
        return self.source.get(product_type_id, {}) or {}

    def get_external_metadata_ref(self, product_type_id: str) -> str:
        cfg = self.get(product_type_id)
        val = cfg.get("external_metadata") if isinstance(cfg, dict) else None
        return val if isinstance(val, str) else ""


def load_product_types_config(config_path: str) -> ProductTypesConfig:
    """
    Load product types YAML. Supports two shapes:
    - root mapping of product_type_id -> config dict
    - mapping with top-level key `product_types`
    """
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"product types config not found: {config_path}")

    with open(config_path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}

    if not isinstance(data, dict):
        raise ValueError(f"Invalid product types config format (expected mapping), got: {type(data)}")

    product_types = data.get("product_types") if "product_types" in data else data
    if not isinstance(product_types, dict):
        raise ValueError("product_types must be a mapping of id -> config")

    # Normalize entries to dicts
    normalized: Dict[str, Dict[str, Any]] = {}
    for pid, cfg in product_types.items():
        if cfg is None:
            cfg = {}
        if not isinstance(cfg, dict):
            raise ValueError(f"product type '{pid}' config must be a mapping, got {type(cfg)}")
        normalized[pid] = cfg

    return ProductTypesConfig(source=normalized, config_path=os.path.abspath(config_path))
