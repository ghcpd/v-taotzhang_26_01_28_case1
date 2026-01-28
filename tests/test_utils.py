import os
from typing import Any, Dict

import pytest

from src.utils import deep_merge, load_json_from_ref


class TestDeepMerge:
    def test_deep_merge_nested_dicts(self):
        base = {
            "title": "Sentinel-2 MSI Level-2A",
            "keywords": ["sentinel", "msi", "l2a"],
            "meta": {"platform": "Sentinel-2", "processingLevel": "L2A"},
        }
        override = {
            "keywords": ["override"],  # list replaces
            "meta": {"processingLevel": "L2A-OVR", "sensor": "MSI"},
            "extra": {"foo": "bar"},
        }
        merged = deep_merge(base, override)
        assert merged is not base  # ensure non-mutating
        assert merged["keywords"] == ["override"]
        assert merged["meta"] == {"platform": "Sentinel-2", "processingLevel": "L2A-OVR", "sensor": "MSI"}
        assert merged["extra"] == {"foo": "bar"}

    def test_deep_merge_override_non_dict(self):
        base = {"a": {"b": 1}}
        override = {"a": 2}
        merged = deep_merge(base, override)
        assert merged["a"] == 2

    def test_deep_merge_non_dict_base(self):
        base = "string"
        override = {"a": 1}
        merged = deep_merge(base, override)
        assert merged == override


class TestLoadJsonFromRef:
    @pytest.fixture
    def fixtures_dir(self) -> str:
        return os.path.join(os.path.dirname(__file__), "fixtures")

    def test_load_local_json_relative_path(self, fixtures_dir):
        base_dir = fixtures_dir
        ref = "overrides/s2_override.json"
        data = load_json_from_ref(ref, base_dir=base_dir)
        assert isinstance(data, dict)
        assert data["meta"]["sensor"] == "MSI"

    def test_missing_file_returns_empty(self, fixtures_dir, caplog):
        data = load_json_from_ref("overrides/missing.json", base_dir=fixtures_dir)
        assert data == {}
        assert any("not found" in msg for msg in caplog.messages)

    def test_invalid_json_returns_empty(self, fixtures_dir, caplog):
        data = load_json_from_ref("overrides/invalid.json", base_dir=fixtures_dir)
        assert data == {}
        assert any("Failed to load" in msg for msg in caplog.messages)

    def test_non_dict_root_warns_and_returns_empty(self, fixtures_dir, caplog):
        data = load_json_from_ref("overrides/non_dict.json", base_dir=fixtures_dir)
        assert data == {}
        assert any("root must be" in msg for msg in caplog.messages)

    def test_http_url_success(self, requests_mock):
        url = "https://example.com/meta.json"
        payload = {"hello": "world"}
        requests_mock.get(url, json=payload)
        data = load_json_from_ref(url)
        assert data == payload

    def test_http_url_failure(self, requests_mock, caplog):
        url = "https://example.com/404.json"
        requests_mock.get(url, status_code=404)
        data = load_json_from_ref(url)
        assert data == {}
        assert any("Failed to load" in msg or "404" in msg for msg in caplog.messages)
