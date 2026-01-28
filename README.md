# External JSON Overrides for Product Type Metadata

## Overview
- **Client mode**: registry built from provider discovery only.
- **Server mode**: start with discovery, then **apply external JSON overrides** per product type as defined in `product_types.yml` (`external_metadata` key).
- **Override precedence**: `discovery  external JSON` (external wins). Deep merge for dicts; lists/scalars replace.
- **Failure handling**: missing/unreachable/invalid JSON  log warning, keep discovered metadata unchanged.

## Config example (`product_types.yml`)
```yaml
product_types:
  S2_MSI_L2A:
    external_metadata: overrides/s2_msi_l2a.json   # relative to this YAML file
  L8_OLI_L1:
    external_metadata: https://example.com/overrides/l8.json
```

### Example override JSON (`overrides/s2_msi_l2a.json`)
```json
{
  "description": "Server override description",
  "keywords": ["sentinel", "msi", "l2a", "server"],
  "meta": {
    "processingLevel": "L2A-OVERRIDE",
    "extra": {"owner": "copilot"}
  }
}
```

## One-click verification
Run the provided script appropriate for your OS:

- **Windows PowerShell**: `./run_tests.ps1`
- **Linux/macOS**: `./run_tests.sh`

What it does:
1. Creates/activates a virtualenv
2. Installs `requirements-dev.txt`
3. Runs `pytest` smoke tests (client vs server mode)
4. Runs `perf_test.py` for basic performance metrics

## Key files
- `src/config.py`  YAML loader (`load_product_types_config`), `ProductTypesConfig`
- `src/utils.py`  `is_server_mode`, `deep_merge`, `load_json_from_source`
- `src/gateway.py`  applies overrides in server mode only
- `docs/proposal.md`  design note (precedence, mode detection, merge semantics, error handling)
- `FEATURE_SPEC.md`  schema + behavior spec
- `perf_test.py`  performance validation
- `run_tests.sh` / `run_tests.ps1`  one-click verification

## Notes
- Relative `external_metadata` paths resolve from the directory containing `product_types.yml`.
- JSON root **must** be an object; otherwise it is ignored with a warning.
- `requests` is used for HTTP(S) fetches; ensure it is installed via requirements.
