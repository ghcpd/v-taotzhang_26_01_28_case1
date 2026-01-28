# Proposal: External JSON Overrides (Client vs Server Mode)

## Precedence
1. **Discovery (client-mode)** provides base metadata (`ProviderDiscovery.discover_product_types`).
2. **External JSON override** (server mode only) is loaded per product type via `external_metadata` in `product_types.yml` and **deep-merged** into the base. Override wins for conflicts.

## Mode Determination
- Gateway is instantiated with `mode` (`"client"` default). `is_server_mode(mode)` returns `True` when `mode.lower() == "server"`.
- Client mode: discovery only; ignore external JSON.
- Server mode: discovery first, then per-product-type JSON overrides.

## Deep Merge Semantics
- Dict vs dict  recurse; override wins on conflicts
- Lists/scalars/None/mismatched types  override replaces base
- Non-mutating by default (`deep_merge(..., inplace=False)`)

## Error Handling Strategy
- JSON loader supports:
  - Local files (relative paths resolved against YAML directory)
  - HTTP/HTTPS URLs (via `requests`, 10s timeout)
- Validate JSON root is an object; otherwise warn and skip
- On any failure (missing file, network error, JSON decode error): **log a warning**, skip override, keep discovered metadata unchanged

## Rationale
- Keeps client-mode behavior untouched; server mode composes on top of discovery to ensure consistency with client representations.
- Deep merge allows additive nested overrides without replacing entire objects; list replacement keeps semantics unambiguous.
- Non-crashing, warning-only failures align with resiliency requirements.
