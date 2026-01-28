import os
from dataclasses import dataclass
from typing import Dict, Any, Optional

@dataclass
class ProductTypesConfig:
    """Holds the loaded product types config (usually from product_types.yml)."""
    source: Dict[str, Dict[str, Any]]
    config_path: str

    def get(self, product_type_id: str) -> Dict[str, Any]:
        return self.source.get(product_type_id, {})
    
    def get_external_metadata_path(self, product_type_id: str) -> Optional[str]:
        """
        Get the external_metadata path/URL for a given product type, if specified.
        
        Args:
            product_type_id: Product type identifier
            
        Returns:
            Path or URL to external metadata JSON, or None if not specified
        """
        pt_config = self.get(product_type_id)
        return pt_config.get("external_metadata")
    
    def get_config_dir(self) -> str:
        """
        Get the directory containing the config file, for resolving relative paths.
        
        Returns:
            Directory path of the config file
        """
        return os.path.dirname(os.path.abspath(self.config_path))
