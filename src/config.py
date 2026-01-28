import os
from dataclasses import dataclass
from typing import Dict, Any

@dataclass
class ProductTypesConfig:
    """Holds the loaded product types config (usually from product_types.yml)."""
    source: Dict[str, Dict[str, Any]]
    config_path: str

    def get(self, product_type_id: str) -> Dict[str, Any]:
        return self.source.get(product_type_id, {})
