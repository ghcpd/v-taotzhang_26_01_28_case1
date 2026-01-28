# Product Type Metadata with External JSON Overrides

This mini subsystem maintains a registry of **product type metadata** discovered from a provider (client mode). In **server mode**, it can optionally **augment/override** metadata per product type using external JSON files referenced in `product_types.yml`.

## Modes & Precedence
- **Client mode**: registry = discovery output only. External JSON **ignored**.
- **Server mode**: registry starts from discovery output, then applies per-product-type external JSON overrides via **deep merge** (override wins; nested dicts merged; lists/scalars replaced).

```
client: registry = discovery
server: registry = deep_merge(discovery, external_json per product type)
```

## Config Schema (`product_types.yml`)
Each product type can optionally declare an external metadata reference:

```yaml
S2_MSI_L2A:
  external_metadata: overrides/s2_override.json   # relative path resolved from YAML dir
L8_OLI_L1:
  external_metadata: https://example.com/l8.json  # URL also supported
```

- `external_metadata` may be a relative/absolute filesystem path or an `http(s)` URL.
- JSON root must be an object/dict; otherwise it is ignored with a warning.
- Missing/unreachable/invalid JSON → warn and keep discovery data unchanged.

## Quickstart
1. **Install deps & run tests** (one-click):
   - **Windows PowerShell**: `./run_tests.ps1`
   - **bash**: `./run_tests.sh`

   This will create `.venv`, install `requirements-dev.txt`, run `pytest`, a smoke check (client vs server diff), and a small perf sample. Set `SKIP_PERF=1` (bash) or `-SkipPerf` (PowerShell) to skip perf.

2. **Smoke check only**:
   ```powershell
   python smoke_check.py
   ```

3. **Perf sample**:
   ```powershell
   python perf_test.py --num 2000
   ```

## Implementation Highlights
- `src/config.py`: YAML loader (`load_product_types_config`) with `external_metadata` support and base-dir resolution helper.
- `src/utils.py`:
  - `deep_merge` recursive dict merge (override wins; non-dicts replace).
  - `load_json_from_ref` loads JSON from file or HTTP(S), validates root dict, warns on errors.
- `src/gateway.py`: `Gateway.refresh_from_discovery()` applies external overrides **only** in server mode.
- `tests/`: pytest coverage for deep merge, JSON loader (file/HTTP, invalid cases), and Gateway client vs server behavior.
- `perf_test.py`: basic timing for applying overrides across many product types.
- `docs/proposal.md` & `FEATURE_SPEC.md`: design/behavior details.

## Minimal Example
```python
from src.config import load_product_types_config
from src.gateway import Gateway

cfg = load_product_types_config("product_types.yml")
client = Gateway(cfg, mode="client")
server = Gateway(cfg, mode="server")
client.refresh_from_discovery()
server.refresh_from_discovery()
print("client", client.get_registry()["S2_MSI_L2A"])
print("server", server.get_registry()["S2_MSI_L2A"])
```

## Notes
- External JSON fetch uses `requests` with ~5s timeout; errors are logged as warnings.
- Deep merge is non-mutating and works for arbitrarily nested dicts.
- Inline config keys (beyond `external_metadata`) are preserved in the config object but not automatically merged into the registry (extend as needed).
