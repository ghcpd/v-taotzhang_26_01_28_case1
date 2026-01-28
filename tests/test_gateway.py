import copy
import os

from src.config import load_product_types_config
from src.discovery import ProviderDiscovery
from src.gateway import Gateway
from src.utils import deep_merge


def get_fixture_config():
    cfg_path = os.path.join(os.path.dirname(__file__), "fixtures", "product_types.yml")
    return load_product_types_config(cfg_path)


def test_client_mode_does_not_apply_overrides():
    cfg = get_fixture_config()
    gw = Gateway(product_types_config=cfg, mode="client")
    gw.refresh_from_discovery()

    discovered = ProviderDiscovery().discover_product_types()
    assert gw.get_registry() == discovered


def test_server_mode_applies_overrides():
    cfg = get_fixture_config()
    gw = Gateway(product_types_config=cfg, mode="server")
    gw.refresh_from_discovery()

    registry = gw.get_registry()

    # S2 overrides: keywords replaced, meta merged, extra added
    s2 = registry["S2_MSI_L2A"]
    assert s2["description"].startswith("Overridden")
    assert s2["keywords"] == ["sentinel", "msi", "override"]
    assert s2["meta"]["processingLevel"].endswith("OVERRIDDEN")
    assert s2["meta"]["platform"] == "Sentinel-2"  # preserved from discovery
    assert s2["meta"]["sensor"] == "MSI"
    assert s2["extra"]["newField"] == "newValue"

    # L8 overrides: title replaced, meta merged
    l8 = registry["L8_OLI_L1"]
    assert l8["title"].endswith("(Override Title)")
    assert l8["meta"]["collection"] == "C2"

    # Extra type gets added from external override even if not discovered
    extra = registry["EXTRA_TYPE"]
    assert extra["title"] == "Extra Product Type"
    assert extra["meta"]["platform"] == "Custom"
