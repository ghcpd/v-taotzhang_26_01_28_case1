# Product Type Metadata Configuration System

A flexible configuration subsystem for managing product type metadata with support for external JSON overrides in client/server mode.

## Features

- **Dual Mode Operation**: Client mode (discovery only) or Server mode (discovery + external overrides)
- **External JSON Overrides**: Extend product type metadata using local files or remote URLs
- **Deep Merge Strategy**: Intelligently merges nested metadata dictionaries
- **Graceful Failure Handling**: Continues operation even if external overrides fail to load
- **Flexible Sources**: Supports relative/absolute paths and HTTP(S) URLs for external metadata

## Quick Start

### Installation

```bash
# Clone repository
git clone <repository-url>
cd <repository-name>

# Windows PowerShell
.\run_tests.ps1

# Linux/macOS Bash
./run_tests.sh
```

The run_tests script will:
1. Create and activate a virtual environment
2. Install dependencies
3. Run smoke tests comparing client vs server mode
4. Display performance metrics

### Basic Usage

```python
from src.config import ProductTypesConfig
from src.gateway import Gateway
import yaml

# Load configuration
with open('product_types.yml', 'r') as f:
    yaml_data = yaml.safe_load(f)

config = ProductTypesConfig(
    source=yaml_data,
    config_path='product_types.yml'
)

# Client mode - discovery only
client_gateway = Gateway(config, mode="client")
client_gateway.refresh_from_discovery()
client_registry = client_gateway.get_registry()

# Server mode - discovery + external overrides
server_gateway = Gateway(config, mode="server")
server_gateway.refresh_from_discovery()
server_registry = server_gateway.get_registry()
```

## Configuration

### Product Types YAML

Create a `product_types.yml` file:

```yaml
S2_MSI_L2A:
  external_metadata: "overrides/sentinel2.json"  # Relative path

L8_OLI_L1:
  external_metadata: "https://example.com/landsat.json"  # Remote URL

VIIRS_DNB:
  # No external_metadata - uses discovery only
```

### External JSON Override

Create an external JSON file (e.g., `overrides/sentinel2.json`):

```json
{
  "title": "Sentinel-2 MSI Level-2A (Custom)",
  "description": "Enhanced description with custom metadata",
  "meta": {
    "processingLevel": "L2A-Custom",
    "customField": "value"
  },
  "keywords": ["sentinel", "custom", "enhanced"]
}
```

## Mode Comparison

### Client Mode
- **Source**: Discovery provider only
- **External JSON**: Ignored
- **Use Case**: Direct provider integration, baseline metadata

### Server Mode
- **Source**: Discovery provider + external JSON overrides
- **Precedence**: Discovery (base) → External JSON (override)
- **Merge Strategy**: Deep merge for dicts, replacement for lists/scalars
- **Use Case**: Enhanced metadata for catalogs, custom extensions

## Deep Merge Behavior

```python
# Discovery provides base
base = {
    "title": "Original",
    "meta": {"platform": "Sentinel-2", "level": "L2A"},
    "keywords": ["tag1", "tag2"]
}

# External JSON provides override
override = {
    "title": "Enhanced",
    "meta": {"level": "L2A-Custom", "custom": "field"},
    "keywords": ["new1", "new2"]
}

# Result after deep merge
result = {
    "title": "Enhanced",              # Scalar: replaced
    "meta": {
        "platform": "Sentinel-2",     # Preserved from base
        "level": "L2A-Custom",        # Overridden
        "custom": "field"             # Added
    },
    "keywords": ["new1", "new2"]      # List: replaced
}
```

## Error Handling

The system handles failures gracefully:

- **Missing files**: Logs warning, uses discovery metadata only
- **Network errors**: Logs warning, uses discovery metadata only
- **Invalid JSON**: Logs warning, uses discovery metadata only
- **Non-dict root**: Logs warning, uses discovery metadata only

**The system never crashes due to external override failures.**

## Testing

### Run All Tests

```bash
# Windows
.\run_tests.ps1

# Linux/macOS
./run_tests.sh
```

### Run Performance Tests

```bash
python perf_test.py
```

This measures:
- JSON loading time
- Deep merge performance
- End-to-end override application
- Scalability with multiple product types

### Manual Testing

```python
# Test client mode
from src.config import ProductTypesConfig
from src.gateway import Gateway

config = ProductTypesConfig(source={}, config_path="product_types.yml")
gateway = Gateway(config, mode="client")
gateway.refresh_from_discovery()
print(gateway.get_registry())

# Test server mode with overrides
server_gateway = Gateway(config, mode="server")
server_gateway.refresh_from_discovery()
print(server_gateway.get_registry())
```

## Project Structure

```
.
├── src/
│   ├── config.py         # Configuration management
│   ├── discovery.py      # Provider discovery simulation
│   ├── gateway.py        # Main registry gateway
│   └── utils.py          # Deep merge and JSON loading utilities
├── docs/
│   └── proposal.md       # Design proposal document
├── overrides/            # Example external JSON files
│   └── *.json
├── FEATURE_SPEC.md       # Detailed feature specification
├── README.md             # This file
├── product_types.yml     # Example configuration
├── perf_test.py          # Performance testing script
├── requirements.txt      # Python dependencies
├── requirements-dev.txt  # Development dependencies
├── run_tests.ps1         # Windows test script
└── run_tests.sh          # Linux/macOS test script
```

## Dependencies

### Runtime
- Python 3.7+
- PyYAML (for config parsing)

### Development
- pytest (for testing)
- pytest-benchmark (for performance tests)

See [requirements.txt](requirements.txt) and [requirements-dev.txt](requirements-dev.txt) for complete lists.

## Performance

Typical performance characteristics:

- **JSON loading**: 1-10ms (local files), 50-500ms (remote URLs)
- **Deep merge**: 0.1-1ms per product type
- **Total overhead**: ~1-500ms per product type with override

See [perf_test.py](perf_test.py) for detailed benchmarks.

## Documentation

- **[FEATURE_SPEC.md](FEATURE_SPEC.md)**: Complete feature specification with API reference
- **[docs/proposal.md](docs/proposal.md)**: Design proposal and rationale
- **Inline documentation**: Comprehensive docstrings in all modules

## Examples

### Example 1: Local File Override

`product_types.yml`:
```yaml
S2_MSI_L2A:
  external_metadata: "overrides/sentinel2.json"
```

`overrides/sentinel2.json`:
```json
{
  "title": "Sentinel-2 MSI Level-2A (Enhanced)",
  "customField": "custom value"
}
```

### Example 2: Remote URL Override

`product_types.yml`:
```yaml
L8_OLI_L1:
  external_metadata: "https://metadata.example.com/landsat8.json"
```

### Example 3: Mixed Configuration

`product_types.yml`:
```yaml
S2_MSI_L2A:
  external_metadata: "overrides/sentinel2.json"  # Has override

L8_OLI_L1:
  # No external_metadata - discovery only

VIIRS_DNB:
  external_metadata: "https://example.com/viirs.json"  # Remote override
```

## Troubleshooting

### External JSON Not Applied

**Symptom**: External metadata not visible in registry

**Possible causes**:
1. Running in client mode (external JSON ignored in client mode)
2. File path incorrect (check logs for warnings)
3. JSON syntax error (check logs for warnings)
4. Non-dict JSON root (must be object/dict, not array)

**Solution**:
- Verify `mode="server"` in Gateway constructor
- Check warning logs for specific failure messages
- Validate JSON syntax and structure

### Relative Path Not Found

**Symptom**: Warning in logs about file not found

**Possible cause**: Relative path resolved incorrectly

**Solution**:
- Relative paths are resolved from `product_types.yml` directory
- Use absolute path if needed
- Verify file exists at expected location

### URL Timeout

**Symptom**: Long delays or warnings about network errors

**Possible cause**: Remote URL slow or unreachable

**Solution**:
- Check network connectivity
- Verify URL is accessible from deployment environment
- Consider using local files for production

## Contributing

When contributing:
1. Follow existing code style
2. Add tests for new features
3. Update documentation
4. Run `run_tests.ps1` / `run_tests.sh` before submitting
5. Ensure error handling follows "fail gracefully" philosophy

## License

[Specify your license here]

## Support

For issues, questions, or contributions:
- Open an issue in the repository
- Refer to [FEATURE_SPEC.md](FEATURE_SPEC.md) for detailed specifications
- Check logs for warning messages when troubleshooting
