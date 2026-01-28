import os
from dataclasses import dataclass
from typing import Dict, Any, Optional

import yaml

@dataclass
class ProductTypesConfig:
    """Holds the loaded product types config (usually from product_types.yml)."""
    source: Dict[str, Dict[str, Any]]
    config_path: str

    @property
    def base_dir(self) -> str:
        """Directory containing the YAML config file; used for resolving relative paths."""
        return os.path.dirname(os.path.abspath(self.config_path))

    def get(self, product_type_id: str) -> Dict[str, Any]:
        return self.source.get(product_type_id, {})

    def get_external_metadata_ref(self, product_type_id: str) -> Optional[str]:
        """
        Returns the external_metadata reference (path or URL) for the given product type, if any.

        The value is stored as-is from the YAML file; relative paths should be resolved by
        callers using `base_dir` when loading the JSON content.
        """
        cfg = self.get(product_type_id)
        ref = cfg.get("external_metadata") if isinstance(cfg, dict) else None
        return ref if isinstance(ref, str) and ref.strip() else None


def load_product_types_config(path: str) -> ProductTypesConfig:
    """
    Load product types YAML config from `path`.

    Expected YAML structure (simplified):

    ```yaml
    S2_MSI_L2A:
      external_metadata: overrides/s2.json  # optional
      # other optional inline properties can be included
    L8_OLI_L1:
      external_metadata: https://example.com/l8.json
    ```
    """

    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}

    if not isinstance(data, dict):
        raise ValueError(f"product_types.yml root must be a mapping, got {type(data)}")

    # Normalize to dict-of-dicts; allow simple scalar shortcuts in case future configs use them
    normalized: Dict[str, Dict[str, Any]] = {}
    for k, v in data.items():
        if isinstance(v, dict):
            normalized[k] = v
        else:
            # Store scalar under a 'value' key to avoid data loss; this path is unlikely used
            normalized[k] = {"value": v}

    return ProductTypesConfig(source=normalized, config_path=path)
