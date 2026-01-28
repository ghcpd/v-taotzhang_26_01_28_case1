from typing import Dict, Any

class ProviderDiscovery:
    """
    Simulates client-mode discovery of product types from a provider response.

    In the real system, this is derived from:
    search.discover_product_types.generic_product_type_parsable_metadata
    (mapping of response fields -> product type properties)
    """

    def discover_product_types(self) -> Dict[str, Dict[str, Any]]:
        # Example discovered output. Treat as authoritative "client mode" properties.
        return {
            "S2_MSI_L2A": {
                "title": "Sentinel-2 MSI Level-2A",
                "description": "Discovered description",
                "keywords": ["sentinel", "msi", "l2a"],
                "meta": {"platform": "Sentinel-2", "processingLevel": "L2A"},
            },
            "L8_OLI_L1": {
                "title": "Landsat 8 OLI Level-1",
                "description": "Discovered description",
                "keywords": ["landsat", "oli", "l1"],
                "meta": {"platform": "Landsat-8", "processingLevel": "L1"},
            },
        }
