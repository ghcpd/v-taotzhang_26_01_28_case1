# External JSON Overrides for Product Type Metadata

## Precedence & Flow
- **Discovery (client-mode)** produces the authoritative baseline (per `ProviderDiscovery`).
- **Server mode only**: apply `external_metadata` overrides **after** discovery, per product type.
- Resulting registry = `deep_merge(discovered, external_json)` per product type (override wins).

```
client mode:    registry = discovery
server mode:    registry = deep_merge(discovery, external_json per product type)
```

## Mode Detection
- Gateway receives `mode` (`"client"`/`"server"`).
- Helper `is_server_mode(mode)` normalizes; only when `True` are overrides applied.

## Deep Merge Semantics
- Recursive merge of dicts; **override wins** on conflicts.
- Nested dicts are merged recursively.
- Non-dict values (lists/scalars/None) **replace** the base value entirely (no list merging).

Example:
```python
base = {"meta": {"platform": "Sentinel-2", "processingLevel": "L2A"}, "keywords": ["a","b"]}
override = {"meta": {"processingLevel": "L2A-OVR", "sensor": "MSI"}, "keywords": ["override"]}
result = {"meta": {"platform": "Sentinel-2", "processingLevel": "L2A-OVR", "sensor": "MSI"},
          "keywords": ["override"]}
```

## External JSON Loading
- Config schema: `product_types.yml` entries may include `external_metadata: <path-or-url>`.
- Supported refs:
  - Relative/absolute filesystem paths (relative paths resolved against the YAML file directory).
  - HTTP/HTTPS URLs.
- Loader validates root is a dict; otherwise returns `{}` and warns.

## Error Handling Strategy
- **Never crash** on missing/unreachable/invalid JSON.
- Log a **warning** and keep discovered metadata unchanged for that product type.
- Unexpected exceptions are caught and logged; registry remains consistent.

## Example
`product_types.yml`:
```yaml
S2_MSI_L2A:
  external_metadata: overrides/s2_override.json
L8_OLI_L1:
  external_metadata: https://example.com/l8.json
```
`overrides/s2_override.json`:
```json
{"description": "Override", "meta": {"processingLevel": "L2A-OVR", "sensor": "MSI"}}
```
Server-mode registry for `S2_MSI_L2A` → discovery baseline merged with override; `processingLevel` updated, `sensor` added, other fields preserved.
