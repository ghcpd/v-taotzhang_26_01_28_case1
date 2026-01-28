# External JSON Overrides for Product Type Metadata

This project demonstrates **client vs server** behavior for product type metadata:

- **Client mode**: metadata comes **only** from discovery
- **Server mode**: discovery output is **deep-merged** with an external JSON override

## ✅ Config Example
```yaml
# product_types.yml
S2_MSI_L2A:
  external_metadata: examples/s2_override.json
L8_OLI_L1:
  external_metadata: examples/l8_override.json
```

## ✅ How It Works
1. Discovery provides base metadata.
2. In **server mode**, `external_metadata` is loaded from local path or URL.
3. A deep merge is applied (override wins; lists/scalars replace).

## ✅ One-Click Verification
Run the script for both client/server smoke checks and perf metrics:

```bash
./run_tests.sh
```

```powershell
./run_tests.ps1
```

> The script creates a `.venv`, installs dependencies, then runs smoke and perf checks.
