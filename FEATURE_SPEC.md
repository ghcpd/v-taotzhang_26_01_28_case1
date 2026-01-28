# FEATURE_SPEC: External JSON Overrides for Product Type Metadata

## Scope
Allow per-product-type metadata overrides via external JSON (file path or URL) specified in `product_types.yml`. Apply only in **server mode**; **client mode** remains discovery-only.

## Config Schema
```yaml
product_types:
  <product_type_id>:
    external_metadata: <path-or-url>  # optional string; relative paths resolve from YAML directory
    # ... future per-product-type config fields ...
```
- Top-level may optionally omit `product_types` and directly map ids  config objects.
- `external_metadata` must be a string when present.

## Mode Determination
- `is_server_mode(mode: str)` returns `True` when `mode.lower() == "server"`.
- `Gateway(mode="client"|"server")` controls behavior; default is `client`.

## Precedence & Merge Semantics
1. **Discovery (client-mode source of truth)**  `ProviderDiscovery().discover_product_types()` produces base metadata.
2. **External JSON override (server mode only)**  applied per product type when `external_metadata` is provided.

`deep_merge(base, override)` rules:
- If both values for a key are dicts  recurse and merge (**override wins** for conflicts)
- Otherwise (lists, scalars, None, or mismatched types)  **override replaces base**
- Returns merged dict; default behavior avoids mutating inputs

## Failure Handling
- Missing file / unreachable URL / invalid JSON / non-dict JSON root:
  - Log **warning** with context
  - Skip override; keep discovered metadata unchanged
  - No exceptions propagate to callers

## External JSON Loader
- `load_json_from_source(source, base_dir=None)`:
  - HTTP/HTTPS via `requests.get(..., timeout=10)`
  - Local files; relative paths resolved from `base_dir` (usually YAML directory)
  - Must return a dict; otherwise return `{}` and log warning

## Gateway Behavior
- `refresh_from_discovery()`:
  - Always populate registry from discovery output
  - If **server mode**: for each product type in config with `external_metadata`, load JSON and `deep_merge` into registry entry (create entry if missing)
- Registry remains unchanged in client mode aside from discovery refresh

## Logging
- Use logger `gateway` for override application warnings
- `utils` logger for generic loader/deep-merge warnings

## Validation & Tests
- Unit tests
  - `deep_merge` recursion and replacement semantics
  - JSON loader (file + URL, invalid JSON, non-dict root, missing file)
  - Gateway client vs server mode behavior; overrides applied; non-discovered type added; failure handling
- Smoke tests via `run_tests.sh` / `run_tests.ps1`
- `perf_test.py` for basic timing across many product types

## Performance Considerations
- JSON loads are per product type with `external_metadata`; ensure timeouts on HTTP
- `deep_merge` avoids excessive object creation by optional `inplace` parameter; default non-destructive for safety
- Perf test scales to thousands of product types to observe average merge time
