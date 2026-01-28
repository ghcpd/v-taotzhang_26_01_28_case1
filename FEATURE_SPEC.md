# Feature Spec: External JSON Overrides

## Config Schema (`product_types.yml`)
```yaml
<product_type_id>:
  external_metadata: <path-or-url>  # optional
  # ... other metadata fields ...
```
- `external_metadata` supports **relative/absolute** local paths and **HTTP/HTTPS URLs**.
- Relative paths resolved relative to the YAML file directory.

## Precedence
1. **Discovery** (client-mode source of truth)
2. **External JSON override** (server mode only)

## Deep Merge Semantics
- Dicts merge recursively; override wins
- Lists/scalars replace base
- Inputs are not mutated

## Failure Handling
- Missing/unreachable/invalid external JSON:
  - Log a **warning**
  - Keep discovered metadata unchanged

## Modes
- **Client mode**: discovery only
- **Server mode**: discovery → external override

## Validation
- `run_tests.ps1` / `run_tests.sh` run pytest smoke tests
- `perf_test.py` exercises deep merge across many product types
