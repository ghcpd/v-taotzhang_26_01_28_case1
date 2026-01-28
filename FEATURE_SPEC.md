# Feature Specification: External JSON Overrides for Product Type Metadata

## Feature ID
`EXT-JSON-OVERRIDE-v1`

## Summary
Enable product type metadata extension and override using external JSON files (local or remote) in server mode, while preserving client mode's discovery-only behavior.

---

## Configuration Schema

### Product Types YAML Structure

```yaml
# product_types.yml

<product_type_id>:
  external_metadata: <path-or-url>  # OPTIONAL
  # ... other fields ...
```

#### Field Specifications

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `external_metadata` | string | No | Path or URL to external JSON file containing override metadata |

#### `external_metadata` Value Types

1. **Relative file path**: Resolved relative to `product_types.yml` directory
   - Example: `"overrides/sentinel2.json"`
   
2. **Absolute file path**: Used as-is
   - Example: `"/etc/app/overrides/landsat.json"`
   
3. **HTTP/HTTPS URL**: Fetched via HTTP GET
   - Example: `"https://metadata.example.com/viirs.json"`

### External JSON Structure

The external JSON file must:
- Have a **dict/object as root** (validation enforced)
- Contain key-value pairs representing metadata fields

**Example:**
```json
{
  "title": "Custom Product Title",
  "description": "Enhanced description with additional info",
  "meta": {
    "customField": "value",
    "processingLevel": "override"
  },
  "keywords": ["new", "tags"]
}
```

**Invalid Examples:**
```json
["array", "root"]  // Invalid - array root
"string root"      // Invalid - string root
```

---

## Precedence Rules

### Client Mode
```
Final Registry = Discovery Output
```
- External JSON is **ignored** (never loaded)
- Registry = pure discovery results

### Server Mode
```
Final Registry = deep_merge(Discovery Output, External JSON Override)
```
- Start with discovery as base
- Apply external JSON as override per product type
- Final registry = merged result

### Field-Level Precedence

Given a product type with external JSON:

| Field Type | Discovery Value | Override Value | Result |
|------------|----------------|----------------|--------|
| Scalar | `"Original"` | `"New"` | `"New"` (replaced) |
| List | `[1, 2, 3]` | `[4, 5]` | `[4, 5]` (replaced) |
| Dict | `{"a": 1, "b": 2}` | `{"b": 3, "c": 4}` | `{"a": 1, "b": 3, "c": 4}` (merged) |
| Not in base | - | `"value"` | `"value"` (added) |
| Not in override | `"value"` | - | `"value"` (preserved) |

---

## Deep Merge Semantics

### Algorithm

```python
def deep_merge(base: dict, override: dict) -> dict:
    """
    Recursively merge override into base.
    
    Rules:
    1. If both values are dicts: recursively merge
    2. Otherwise: override wins (replacement)
    3. New keys from override are added
    4. Keys only in base are preserved
    """
```

### Examples

#### Example 1: Nested Dict Merge
```python
base = {
    "meta": {
        "platform": "Sentinel-2",
        "level": "L2A"
    }
}

override = {
    "meta": {
        "level": "L2A-Enhanced",
        "custom": "field"
    }
}

# Result:
{
    "meta": {
        "platform": "Sentinel-2",  # preserved
        "level": "L2A-Enhanced",   # overridden
        "custom": "field"          # added
    }
}
```

#### Example 2: List Replacement
```python
base = {"keywords": ["a", "b"]}
override = {"keywords": ["x", "y", "z"]}

# Result: {"keywords": ["x", "y", "z"]}
# Lists are NOT merged - complete replacement
```

#### Example 3: Type Change
```python
base = {"field": "scalar"}
override = {"field": {"nested": "dict"}}

# Result: {"field": {"nested": "dict"}}
# Type changes allowed - override wins
```

---

## Failure Handling

### Philosophy
**Fail gracefully. Preserve discovered data. Never crash.**

### Failure Scenarios

| Failure Type | Action | Example |
|--------------|--------|---------|
| File not found | Warn + Skip | `external_metadata: "missing.json"` |
| Network error | Warn + Skip | URL unreachable |
| Invalid JSON syntax | Warn + Skip | Malformed JSON |
| Non-dict root | Warn + Skip | `["array"]` |
| Permission denied | Warn + Skip | File not readable |

### Logging

All failures logged at **WARNING** level with format:
```
WARNING: <failure-description>: <source-path>
```

Examples:
```
WARNING: External JSON file not found: overrides/missing.json
WARNING: Invalid JSON in https://example.com/data.json: Expecting value...
WARNING: External JSON from local.json is not a dict (got list), treating as empty
```

### Behavior on Failure

When external JSON fails to load for a product type:
1. Log warning (as above)
2. **Keep discovery metadata unchanged** for that product type
3. Continue processing other product types normally
4. Return success (no exceptions raised)

**Rationale**: External overrides are enhancements. Discovery data is the source of truth. System should remain operational even if overrides are unavailable.

---

## API Reference

### Configuration API

#### `ProductTypesConfig.get_external_metadata_path(product_type_id: str) -> Optional[str]`
Returns the `external_metadata` path/URL for a product type, or `None` if not specified.

#### `ProductTypesConfig.get_config_dir() -> str`
Returns the directory containing the config file (for resolving relative paths).

### Utility Functions

#### `load_json_from_path_or_url(source: str, base_dir: Optional[str] = None) -> Optional[Dict[str, Any]]`
Loads JSON from local path or HTTP(S) URL.

**Parameters:**
- `source`: Path or URL to JSON file
- `base_dir`: Base directory for relative path resolution (optional)

**Returns:**
- Parsed JSON dict, or `None` on failure

**Failure Modes:**
- File not found → `None`
- Network error → `None`
- Invalid JSON → `None`
- Non-dict root → `None`

#### `deep_merge(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]`
Recursively merges override dict into base dict.

**Parameters:**
- `base`: Base dictionary (not modified)
- `override`: Override dictionary (takes precedence)

**Returns:**
- New merged dictionary

**Behavior:**
- Dict values: recursive merge
- Non-dict values: replacement
- New keys: added to result

### Gateway API

#### `Gateway.__init__(product_types_config: ProductTypesConfig, mode: str = "client")`
Constructor.

**Parameters:**
- `product_types_config`: Configuration object
- `mode`: `"client"` or `"server"` (default: `"client"`)

#### `Gateway.refresh_from_discovery() -> None`
Refreshes registry from discovery. In server mode, also applies external overrides.

**Side Effects:**
- Updates internal `_registry`
- Logs info/warning messages

---

## Testing Requirements

### Unit Tests
- ✓ `deep_merge()` with various input combinations
- ✓ `load_json_from_path_or_url()` with local files and URLs
- ✓ Error handling for malformed/missing JSON

### Integration Tests
- ✓ Client mode: verify external JSON is ignored
- ✓ Server mode: verify overrides applied correctly
- ✓ Mixed configuration: some products with/without overrides

### Error Handling Tests
- ✓ Missing external file
- ✓ Invalid JSON syntax
- ✓ Non-dict JSON root
- ✓ Network timeout (for URLs)

### Performance Tests
- ✓ Overhead of loading/merging external JSON
- ✓ Scalability with many product types

---

## Performance Considerations

### Expected Overhead
- **JSON loading**: ~1-10ms per file (local), ~50-500ms per URL
- **Deep merge**: ~0.1-1ms per product type (typical metadata size)
- **Total per product type**: ~1-500ms depending on source

### Optimization Opportunities
1. **Caching**: Cache loaded external JSON to avoid repeated loads
2. **Parallel loading**: Load multiple URLs concurrently
3. **Lazy loading**: Defer loading until product type is accessed

### Scalability
- Designed for ~10-1000 product types
- Linear complexity with number of product types
- No in-memory explosion (merge creates new dict, bases discarded)

---

## Security Considerations

### Remote URL Loading
- Uses standard library `urllib` (no third-party dependencies)
- **Timeout**: Default system timeout (consider adding explicit timeout)
- **SSL verification**: Enabled by default

### Recommendations
1. Prefer local files for production deployments
2. If using URLs, ensure HTTPS with valid certificates
3. Consider allowlist of trusted domains
4. Monitor for slow URL responses (timeouts)

---

## Migration Guide

### Existing Deployments
No breaking changes. External metadata is **optional**.

**Steps:**
1. Update code (no config changes required)
2. Existing `product_types.yml` files work as-is
3. Optionally add `external_metadata` fields for enhanced metadata

### Adding External Overrides

1. Create external JSON file:
   ```json
   {
     "title": "Enhanced Title",
     "customField": "value"
   }
   ```

2. Update `product_types.yml`:
   ```yaml
   MY_PRODUCT:
     external_metadata: "path/to/override.json"
   ```

3. Switch to server mode:
   ```python
   gateway = Gateway(config, mode="server")
   ```

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0 | 2026-01-28 | Initial specification |

---

## Appendix: Complete Example

### Configuration File
`product_types.yml`:
```yaml
S2_MSI_L2A:
  external_metadata: "overrides/sentinel2.json"

L8_OLI_L1:
  external_metadata: "https://cdn.example.com/landsat8.json"

VIIRS_DNB:
  # No external override - uses discovery only
```

### External Override File
`overrides/sentinel2.json`:
```json
{
  "title": "Sentinel-2 MSI Level-2A (Enhanced)",
  "description": "Cloud-masked surface reflectance with custom processing",
  "meta": {
    "processingLevel": "L2A-Custom",
    "cloudCoverage": "filtered",
    "customTag": "production"
  }
}
```

### Python Usage
```python
from src.config import ProductTypesConfig
from src.gateway import Gateway

# Load config
config = ProductTypesConfig(
    source=yaml_data,
    config_path="/path/to/product_types.yml"
)

# Server mode - applies external overrides
gateway = Gateway(config, mode="server")
gateway.refresh_from_discovery()
registry = gateway.get_registry()

# Result: S2_MSI_L2A has merged discovery + override
# Result: L8_OLI_L1 has merged discovery + URL override
# Result: VIIRS_DNB has discovery only
```
