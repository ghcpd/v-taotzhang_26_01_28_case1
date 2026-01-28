import os
import sys

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from src.config import load_product_types_config  # noqa: E402
from src.gateway import Gateway  # noqa: E402
from src.discovery import ProviderDiscovery  # noqa: E402

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
CONFIG_PATH = os.path.join(DATA_DIR, "product_types.yml")


def test_client_mode_no_overrides():
    cfg = load_product_types_config(CONFIG_PATH)
    gw = Gateway(cfg, mode="client")
    gw.refresh_from_discovery()
    reg = gw.get_registry()
    disc = ProviderDiscovery().discover_product_types()
    assert reg == disc


def test_server_mode_applies_overrides():
    cfg = load_product_types_config(CONFIG_PATH)
    gw = Gateway(cfg, mode="server")
    gw.refresh_from_discovery()
    reg = gw.get_registry()

    s2 = reg["S2_MSI_L2A"]
    assert s2["description"] == "Override description"
    assert s2["meta"]["processingLevel"] == "OVERRIDE"
    assert s2["meta"]["platform"] == "Sentinel-2"  # preserved from discovery
    assert s2["meta"]["extra"]["foo"] == "bar"
    assert s2["keywords"] == ["override"]

    l8 = reg["L8_OLI_L1"]
    assert l8 == ProviderDiscovery().discover_product_types()["L8_OLI_L1"]
