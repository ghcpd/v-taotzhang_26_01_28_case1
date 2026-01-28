# Proposal: External JSON Overrides for Product Type Metadata

## Precedence
1. **Discovery (client-mode source of truth)**
2. **External JSON override** (applied only in server mode, deep-merged)

## Mode Determination
- `Gateway(mode="client"|"server")`
- Helper `is_server_mode(mode: str) -> bool` (case-insensitive)
- **Client mode**: discovery only
- **Server mode**: discovery first, then per-product-type external override

## Deep Merge Semantics
- Recursively merge dictionaries
- Override wins
- Lists/scalars replace the base value
- Returns a new dict (inputs not mutated)

Example:
```yaml
# discovery
meta:
  platform: Sentinel-2
  processingLevel: L2A
keywords: ["sentinel", "msi"]
```
```json
// external
{
  "meta": {"processingLevel": "OVERRIDE", "extra": {"foo": "bar"}},
  "keywords": ["override"],
  "description": "Override description"
}
```
Result:
```json
{
  "meta": {"platform": "Sentinel-2", "processingLevel": "OVERRIDE", "extra": {"foo": "bar"}},
  "keywords": ["override"],
  "description": "Override description"
}
```

## External JSON Loading
- Supports **relative/absolute local paths** and **HTTP/HTTPS URLs**
- Relative paths resolved relative to `product_types.yml` directory
- Validates JSON root is an object; otherwise ignored

## Error Handling Strategy
- Never crash on missing/unreachable/invalid external JSON
- Log a **warning** and keep discovered metadata unchanged

## Notes
- `product_types.yml` entries may include `external_metadata: <path-or-url>`
- Overrides applied **per product type** when present
