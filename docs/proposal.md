# External JSON Override Proposal

## Overview
This document describes the design for supporting external JSON metadata overrides for product types in our configuration subsystem.

## Motivation
Currently, product type metadata is solely derived from provider discovery responses. To support richer, customizable metadata without modifying discovery logic, we need a mechanism to extend and override these properties using external JSON files.

## Design

### Mode-Based Behavior

#### Client Mode
- **Source**: Discovery provider only
- **Behavior**: Product type registry is populated directly from `ProviderDiscovery.discover_product_types()`
- **External JSON**: Ignored (not loaded or applied)
- **Use Case**: Direct integration with provider, maintaining fidelity to discovered metadata

#### Server Mode
- **Source**: Discovery provider + external JSON overrides
- **Behavior**: 
  1. Start with client-mode discovered properties
  2. Apply external JSON as overrides per product type
- **External JSON**: Loaded and merged using deep-merge strategy
- **Use Case**: Enhanced metadata for server-side catalog, custom extensions

### Mode Determination
Mode is passed as a parameter to the `Gateway` constructor:
- `Gateway(config, mode="client")` - Client mode (default)
- `Gateway(config, mode="server")` - Server mode

### Precedence Order
```
Discovery (base) → External JSON (override) → Final Registry
```

In server mode:
1. Discovery provides baseline properties
2. External JSON overrides specific fields
3. Final merged result stored in registry

### Configuration Schema
Product types YAML (`product_types.yml`) supports optional `external_metadata` field:

```yaml
S2_MSI_L2A:
  external_metadata: "overrides/sentinel2.json"  # Relative path
  
L8_OLI_L1:
  external_metadata: "https://example.com/landsat.json"  # Remote URL
  
VIIRS_DNB:
  # No external_metadata - uses discovery only
```

### Deep Merge Semantics

The `deep_merge(base, override)` function implements recursive merging:

**Rules:**
- **Dictionary values**: Recursively merge
- **Non-dictionary values** (lists, scalars): Override completely replaces base
- **Override always wins** on key conflicts
- **New keys**: Added to result

**Example:**
```python
base = {
    "title": "Original Title",
    "meta": {"platform": "Sentinel-2", "level": "L2A"},
    "keywords": ["tag1", "tag2"]
}

override = {
    "title": "New Title",
    "meta": {"level": "L2A-CUSTOM", "custom_field": "value"},
    "keywords": ["new1", "new2"]
}

# Result:
{
    "title": "New Title",  # scalar replaced
    "meta": {
        "platform": "Sentinel-2",  # preserved from base
        "level": "L2A-CUSTOM",     # overridden
        "custom_field": "value"    # added
    },
    "keywords": ["new1", "new2"]  # list replaced
}
```

### JSON Loading

External metadata can be loaded from:
- **Local file paths**: Absolute or relative to `product_types.yml` directory
- **Remote URLs**: HTTP/HTTPS endpoints

Implementation: `load_json_from_path_or_url(source, base_dir)`

### Error Handling Strategy

**Principle**: Fail gracefully, preserve discovered data

When external JSON loading/parsing fails:
1. **Log a warning** (informative message with source path)
2. **Continue processing** other product types
3. **Keep discovered metadata unchanged** for affected product type
4. **Do NOT crash** or raise exceptions

Common failure scenarios:
- File not found
- Network unreachable (for URLs)
- Invalid JSON syntax
- Non-dict JSON root

All handled uniformly: warn and skip override.

## Implementation Summary

### Modified Components

1. **`src/utils.py`**:
   - Enhanced `deep_merge()` with recursive dict merging
   - Added `load_json_from_path_or_url()` for flexible loading

2. **`src/config.py`**:
   - Added `get_external_metadata_path()` method
   - Added `get_config_dir()` for relative path resolution

3. **`src/gateway.py`**:
   - Modified `refresh_from_discovery()` to conditionally apply overrides
   - Added `_apply_external_overrides()` for server-mode processing

### Testing Strategy

- **Smoke tests**: Verify client vs server mode differences
- **Override validation**: Confirm deep merge behavior
- **Error handling**: Test missing files, invalid JSON
- **Performance**: Measure overhead of JSON loading/merging

## Future Enhancements

- Caching external JSON to avoid repeated network requests
- Schema validation for external JSON structure
- Support for YAML external files in addition to JSON
- Metrics/logging for override application statistics
