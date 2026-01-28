# External JSON Overrides for Product Type Metadata

## ✅ What this repo demonstrates
A small configuration subsystem where product type metadata is **discovered** (client-mode source of truth) and optionally **overridden** (server mode only) using an external JSON file referenced from `product_types.yml`.

---

## 🔁 Client vs Server behavior
- **Client mode**: discovery only (ignores `external_metadata`)
- **Server mode**: discovery + deep-merged external JSON overrides

Precedence:
```text
discovery → external JSON override (server mode only)
```

---

## 🧾 Config example (`examples/product_types.yml`)
```yml
S2_MSI_L2A:
  external_metadata: overrides/s2_msi_l2a.json
L8_OLI_L1:
  external_metadata: overrides/l8_oli_l1.json
```

---

## ▶️ One-click verification
### Windows (PowerShell)
```powershell
./run_tests.ps1
```

### Linux/macOS (bash)
```bash
./run_tests.sh
```

What it does:
- creates/uses a virtual environment
- installs dependencies
- runs a smoke check comparing **client** vs **server** output
- runs a small perf check

---

## 📚 Docs
- Design note: `docs/proposal.md`
- Spec: `FEATURE_SPEC.md`
