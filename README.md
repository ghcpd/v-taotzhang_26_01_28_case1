# External JSON Overrides for Product Type Metadata

## Overview
- **Client mode**: registry built from discovery only.
- **Server mode**: start from discovery, then apply per-product-type **external JSON overrides** (`external_metadata`).
- External JSON can be a **local path** (relative to `product_types.yml`) or **HTTP/HTTPS URL**.
- Overrides are **deep-merged**: dicts merge recursively (override wins), lists/scalars replace.
- Failures to load external JSON **warn** and continue without changes.

## Config Example (`product_types.yml`)
```yaml
S2_MSI_L2A:
  external_metadata: overrides/s2.json
L8_OLI_L1:
  title: Custom title # still allowed
```

## One-click Verification
### Windows PowerShell
```powershell
./run_tests.ps1
```

### Bash
```bash
./run_tests.sh
```

Scripts will:
- Create `.venv`
- Install dependencies (`requirements-dev.txt`)
- Run pytest smoke tests
- Run `perf_test.py`

## Key Files
- `src/` — implementation
- `tests/` — pytest smoke tests
- `docs/proposal.md` — design overview
- `FEATURE_SPEC.md` — schema & semantics
- `perf_test.py` — basic performance validation
