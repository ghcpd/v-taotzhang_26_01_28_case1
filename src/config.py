import os
from dataclasses import dataclass
from typing import Any, Dict

import yaml


@dataclass
class ProductTypesConfig:
    """Holds the loaded product types config (usually from product_types.yml).

    `source` maps product_type_id -> config dict (may include `external_metadata`).
    """

    source: Dict[str, Dict[str, Any]]
    config_path: str

    @property
    def base_dir(self) -> str:
        return os.path.dirname(os.path.abspath(self.config_path))

    def get(self, product_type_id: str) -> Dict[str, Any]:
        return self.source.get(product_type_id, {})


def load_product_types_config(config_path: str) -> ProductTypesConfig:
    """Load product types YAML config.

    Supported shapes:
    1) Mapping form:
       S2_MSI_L2A:
         external_metadata: overrides/s2.json

    2) List form:
       product_types:
         - id: S2_MSI_L2A
           external_metadata: overrides/s2.json

    Any unrecognized/missing content results in an empty config.
    """
    with open(config_path, "r", encoding="utf-8") as f:
        doc = yaml.safe_load(f) or {}

    source: Dict[str, Dict[str, Any]] = {}

    if isinstance(doc, dict) and "product_types" in doc and isinstance(doc["product_types"], list):
        for entry in doc["product_types"]:
            if not isinstance(entry, dict):
                continue
            pid = entry.get("id") or entry.get("product_type_id")
            if isinstance(pid, str) and pid.strip():
                source[pid.strip()] = dict(entry)
        return ProductTypesConfig(source=source, config_path=config_path)

    if isinstance(doc, dict):
        # mapping form (keys are product type ids)
        for pid, entry in doc.items():
            if not isinstance(pid, str):
                continue
            if isinstance(entry, dict):
                source[pid] = dict(entry)
            else:
                source[pid] = {}

    return ProductTypesConfig(source=source, config_path=config_path)
