# FEATURE_SPEC: External JSON Overrides for Product Type Metadata

## ✅ Overview
This feature adds **optional external JSON overrides** to per-product-type metadata.

- **Client mode**: discovery output only
- **Server mode**: discovery output **+** deep-merged overrides from `external_metadata`

---

## 📄 Config Schema (`product_types.yml`)
Each product type may specify:

- `external_metadata`: string (optional)
  - local file path (relative or absolute)
  - `http://` or `https://` URL

Supported YAML shapes:

### 1) Mapping form (recommended)
```yml
S2_MSI_L2A:
  external_metadata: overrides/s2_msi_l2a.json
L8_OLI_L1:
  external_metadata: overrides/l8_oli_l1.json
```

### 2) List form
```yml
product_types:
  - id: S2_MSI_L2A
    external_metadata: overrides/s2_msi_l2a.json
```

Notes:
- Unknown fields are allowed and ignored by this feature.

---

## 🧠 Precedence Rules
Per product type:

1. `discovered_metadata` (authoritative base)
2. `override_metadata` from `external_metadata` (server mode only)

Result:
```text
effective_metadata = deep_merge(discovered_metadata, override_metadata)
```

---

## 🧩 Deep-Merge Semantics
`deep_merge(base, override)`:

- dict + dict ⇒ recursively merge keys
- otherwise ⇒ override replaces base

Examples:

- scalar replace:
  - base: `{ "title": "A" }`
  - override: `{ "title": "B" }`
  - result: `{ "title": "B" }`

- list replace:
  - base: `{ "keywords": ["a","b"] }`
  - override: `{ "keywords": ["x"] }`
  - result: `{ "keywords": ["x"] }`

---

## ⚠️ Failure Handling
If override loading fails (missing/unreachable/invalid):

- continue without crashing
- log a warning
- keep discovered metadata unchanged

If the JSON root is not an object/dict:

- treat override as empty
- log a warning

---

## 🔧 Implementation Hooks
- YAML parsing: `src/config.py::load_product_types_config`
- Server-mode override application: `src/gateway.py::Gateway.refresh_from_discovery`
- Override loading: `src/utils.py::load_external_json`
- Deep merge: `src/utils.py::deep_merge`
