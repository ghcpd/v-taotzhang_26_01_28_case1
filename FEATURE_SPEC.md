# FEATURE SPEC: External JSON Overrides for Product Type Metadata

## Overview
Enable optional per-product-type **external JSON overrides** specified in `product_types.yml`. In **client mode**, discovery data remains unchanged. In **server mode**, discovered metadata is augmented/overridden by external JSON via a **deep merge** where override values win.

## Config Schema (`product_types.yml`)
Root: mapping of `product_type_id` → object. Each object may include:

- `external_metadata` _(string, optional)_:
  - Relative/absolute filesystem path. Relative paths resolve against the YAML file directory.
  - HTTP/HTTPS URL.
- Other inline keys are allowed and preserved in the config object (currently not merged into registry unless explicitly handled elsewhere).

Example:
```yaml
S2_MSI_L2A:
  external_metadata: overrides/s2_override.json
L8_OLI_L1:
  external_metadata: https://example.com/l8.json
```

## Precedence & Mode
- **Client mode** (`mode="client"` or anything not recognized as server):
  - Registry = discovery output only.
  - External metadata **ignored**.
- **Server mode** (`is_server_mode(mode)` → True):
  - Start with discovery output (same as client mode baseline).
  - For each product type with `external_metadata`, load JSON and apply **deep merge** onto the baseline entry. If baseline entry is missing, the override JSON becomes the entry.

## Deep Merge Semantics
- Inputs: `deep_merge(base: dict, override: dict) -> dict`.
- Rules:
  - If either input is not a dict, return `override` (override replaces non-dict base).
  - Dict keys recursively merged; on conflict, **override wins**.
  - **Lists/scalars/None** replace the base value entirely (no list concatenation).
- Non-mutating: returns a new dict.

## External JSON Loading
- Loader accepts `ref` (string) and optional `base_dir`.
- Resolution logic:
  - `http://` or `https://` → `requests.get`, `resp.json()`.
  - Otherwise → filesystem path; if relative and `base_dir` provided, join to `base_dir`.
- Validation:
  - JSON parse errors → warn + return `{}`.
  - Root not a dict → warn + return `{}`.
  - Missing/unreachable resource → warn + return `{}`.
- Timeouts: ~5s for HTTP requests (configurable in code if needed).

## Failure Handling
- **Do not crash** on any loader errors.
- Log **warnings**; leave the discovered metadata unchanged for that product type.
- Unexpected exceptions are caught and logged defensively.

## Expected Outcomes
- Client mode behavior unchanged.
- Server mode reflects overrides with proper deep merge semantics.
- Missing/invalid external metadata doesn't break registry population.

## Verification
- Pytest-based unit tests cover deep merge, loader behavior (file/HTTP, invalid JSON, non-dict root), and Gateway behavior (client vs server, extra product types).
- `run_tests` scripts provide one-click verification.
- `perf_test.py` offers basic timing for applying overrides across many product types.
