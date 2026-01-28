import logging
from pathlib import Path

from src.config import load_product_types_config
from src.gateway import Gateway
from src.utils import is_server_mode


def test_is_server_mode():
    assert is_server_mode("server")
    assert is_server_mode("Server")
    assert not is_server_mode("client")


def _load_test_config() -> str:
    return str(Path(__file__).parent / "data" / "product_types.yml")


def test_gateway_client_mode_ignores_overrides():
    cfg_path = _load_test_config()
    cfg = load_product_types_config(cfg_path)
    gw = Gateway(cfg, mode="client")
    gw.refresh_from_discovery()
    reg = gw.get_registry()
    # should match discovery (keywords unchanged) and no CUSTOM_ONLY entry
    assert "S2_MSI_L2A" in reg
    assert "CUSTOM_ONLY" not in reg
    assert reg["S2_MSI_L2A"]["keywords"] == ["sentinel", "msi", "l2a"]


def test_gateway_server_mode_applies_overrides(tmp_path: Path):
    cfg_path = _load_test_config()
    cfg = load_product_types_config(cfg_path)
    gw = Gateway(cfg, mode="server")
    gw.refresh_from_discovery()
    reg = gw.get_registry()

    # S2 should have overrides applied
    s2 = reg["S2_MSI_L2A"]
    assert s2["description"] == "Override S2 description"
    assert s2["keywords"] == ["sentinel", "msi", "l2a", "override"]
    # deep merge nested meta
    assert s2["meta"]["processingLevel"] == "L2A-OVR"
    assert s2["meta"]["extra"]["owner"] == "server"

    # L8 overrides should merge meta and replace description
    l8 = reg["L8_OLI_L1"]
    assert l8["description"] == "Override L8 description"
    assert l8["meta"]["processingLevel"] == "L1-OVR"
    assert l8["meta"]["sensor"] == "OLI"  # new field from override

    # CUSTOM_ONLY should be added even if not discovered
    custom = reg["CUSTOM_ONLY"]
    assert custom["title"] == "Custom Only Product"


def test_gateway_server_mode_missing_file_warns(caplog, tmp_path: Path):
    caplog.set_level(logging.WARNING)
    # Create a config with a missing file reference
    yml = tmp_path / "product_types.yml"
    yml.write_text(
        """
product_types:
  S2_MSI_L2A:
    external_metadata: overrides/missing.json
""",
        encoding="utf-8",
    )
    cfg = load_product_types_config(str(yml))
    gw = Gateway(cfg, mode="server")
    gw.refresh_from_discovery()
    reg = gw.get_registry()
    # registry should still have discovered values unchanged
    assert reg["S2_MSI_L2A"]["description"] == "Discovered description"
    assert any("External metadata file not found" in rec.message for rec in caplog.records)


def test_gateway_server_mode_invalid_json_warns(caplog, tmp_path: Path):
    caplog.set_level(logging.WARNING)
    yml = tmp_path / "product_types.yml"
    overrides_dir = tmp_path / "overrides"
    overrides_dir.mkdir()
    bad_json = overrides_dir / "bad.json"
    bad_json.write_text("not-json", encoding="utf-8")
    yml.write_text(
        "product_types:\n" "  S2_MSI_L2A:\n" f"    external_metadata: overrides/{bad_json.name}\n",
        encoding="utf-8",
    )
    cfg = load_product_types_config(str(yml))
    gw = Gateway(cfg, mode="server")
    gw.refresh_from_discovery()
    reg = gw.get_registry()
    assert reg["S2_MSI_L2A"]["description"] == "Discovered description"
    assert any(
        "Failed to load external metadata" in rec.message or "root is not a JSON object" in rec.message
        for rec in caplog.records
    )
