# Feature Spec: External JSON Overrides for Product Type Metadata

## ✅ Config Schema
Each product type entry in `product_types.yml` **may include**:

```yaml
<product_type_id>:
  external_metadata: <path-or-url>
```

- `external_metadata` can be **relative/absolute path** or **HTTP/HTTPS URL**.

## ✅ Precedence Rules
**Discovery output → External JSON override**

- In **client mode**, external overrides are ignored.
- In **server mode**, overrides apply **after** discovery.

## ✅ Deep Merge Semantics
`deep_merge(base, override)`:
- Dict + dict → recursive merge
- Lists/scalars → override replaces base

## ✅ Failure Handling
If the external JSON is **missing/unreachable/invalid**:
- Log a **warning**
- Keep discovered metadata unchanged
- Do **not** raise or crash

## ✅ JSON Loader Rules
- Resolve relative paths from the `product_types.yml` directory
- Validate JSON root is a **dict**; otherwise treat as empty and warn
