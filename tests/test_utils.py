import json
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path

import pytest

from src.utils import deep_merge, load_json_from_source


def test_deep_merge_nested_and_override():
    base = {"a": 1, "b": {"c": 2, "d": {"e": 3}}, "list": [1, 2]}
    override = {"a": 10, "b": {"d": {"f": 4}}, "list": [9]}
    merged = deep_merge(base, override)
    assert merged == {
        "a": 10,
        "b": {"c": 2, "d": {"e": 3, "f": 4}},
        "list": [9],
    }
    # ensure base not mutated
    assert base["a"] == 1
    assert base["b"]["d"] == {"e": 3}


def test_deep_merge_non_dict_override_replaces():
    base = {"a": {"nested": 1}}
    override = {"a": 5}
    merged = deep_merge(base, override)
    assert merged == {"a": 5}


def test_load_json_from_source_with_file(tmp_path: Path):
    data = {"foo": "bar"}
    file_path = tmp_path / "data.json"
    file_path.write_text(json.dumps(data), encoding="utf-8")
    loaded = load_json_from_source(str(file_path))
    assert loaded == data


def test_load_json_from_source_invalid_json_warns(caplog, tmp_path: Path):
    caplog.set_level("WARNING")
    file_path = tmp_path / "bad.json"
    file_path.write_text("not-json", encoding="utf-8")
    loaded = load_json_from_source(str(file_path))
    assert loaded == {}
    assert any("Failed to load external metadata" in rec.message for rec in caplog.records)


def test_load_json_from_source_non_dict_root(caplog, tmp_path: Path):
    caplog.set_level("WARNING")
    file_path = tmp_path / "list.json"
    file_path.write_text(json.dumps([1, 2, 3]), encoding="utf-8")
    loaded = load_json_from_source(str(file_path))
    assert loaded == {}
    assert any("root is not a JSON object" in rec.message for rec in caplog.records)


def _start_http_server(content: str, port: int = 0):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(content.encode("utf-8"))

        def log_message(self, format, *args):  # noqa: A003
            return  # silence server logs

    httpd = HTTPServer(("localhost", port), Handler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd


def test_load_json_from_source_http(tmp_path: Path):
    payload = {"hello": "world"}
    httpd = _start_http_server(json.dumps(payload), port=0)
    port = httpd.server_address[1]
    try:
        loaded = load_json_from_source(f"http://localhost:{port}/data.json")
        assert loaded == payload
    finally:
        httpd.shutdown()
