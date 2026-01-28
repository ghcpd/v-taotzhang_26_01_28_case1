# Proposal: External JSON Overrides for Product Type Metadata

## ✅ Precedence Order
1. **Discovery output (client mode)** seeds the registry.
2. **External JSON overrides** (server mode only) are applied per product type.

Overrides win over discovered values. Nested dictionaries are merged recursively; lists/scalars replace base values.

## ✅ Mode Determination
- **Client mode**: `mode == "client"`
- **Server mode**: `mode == "server"`

Mode is determined by the `Gateway` constructor argument and evaluated via `is_server_mode()`.

## ✅ Deep Merge Semantics
`deep_merge(base, override)`:
- **Dict + dict** → recurse
- **Any other type** → override replaces base

## ✅ Error Handling Strategy
If an external JSON file is missing, unreachable, or invalid:
- **Do not crash**
- **Keep discovered metadata unchanged**
- **Log a warning** to the system logger

## ✅ Example
```yaml
# product_types.yml
S2_MSI_L2A:
  external_metadata: examples/s2_override.json
```

```json
{
  "description": "Overridden description",
  "meta": {"processingLevel": "L2A-OVERRIDE"}
}
```

Result in **server mode**:
- `description` replaced
- `meta.processingLevel` replaced
- other discovered fields retained
