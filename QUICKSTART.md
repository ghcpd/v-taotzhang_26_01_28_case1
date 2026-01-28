# Quick Start Guide

## Overview
This guide helps you get started with the external JSON overrides feature for product type metadata.

## Installation & Testing

### Windows (PowerShell)
```powershell
.\run_tests.ps1
```

### Linux/macOS (Bash)
```bash
chmod +x run_tests.sh
./run_tests.sh
```

The script will:
1. Create a virtual environment
2. Install dependencies
3. Run smoke tests comparing client vs server modes
4. Run performance benchmarks
5. Display results

## Basic Usage

### 1. Create Configuration File

`product_types.yml`:
```yaml
S2_MSI_L2A:
  external_metadata: "overrides/sentinel2.json"

L8_OLI_L1:
  external_metadata: "https://example.com/landsat.json"
```

### 2. Create External Override File

`overrides/sentinel2.json`:
```json
{
  "title": "Sentinel-2 MSI Level-2A (Enhanced)",
  "description": "Custom description",
  "meta": {
    "processingLevel": "L2A-Custom",
    "customField": "value"
  }
}
```

### 3. Use in Python

```python
import yaml
from src.config import ProductTypesConfig
from src.gateway import Gateway

# Load config
with open('product_types.yml', 'r') as f:
    yaml_data = yaml.safe_load(f)

config = ProductTypesConfig(
    source=yaml_data,
    config_path='product_types.yml'
)

# Client mode - discovery only
client = Gateway(config, mode="client")
client.refresh_from_discovery()
print(client.get_registry())

# Server mode - discovery + overrides
server = Gateway(config, mode="server")
server.refresh_from_discovery()
print(server.get_registry())
```

## Key Differences

### Client Mode
- Uses **discovery data only**
- External JSON files are **ignored**
- Fastest performance
- Direct provider integration

### Server Mode
- Uses **discovery + external overrides**
- External JSON applied via **deep merge**
- Slightly higher overhead (~1-5ms per product)
- Enhanced metadata capability

## Deep Merge Example

```python
# Discovery provides base
base = {
    "title": "Original",
    "meta": {"platform": "Sentinel-2", "level": "L2A"}
}

# External JSON overrides
override = {
    "title": "Enhanced",
    "meta": {"level": "L2A-Custom", "custom": "field"}
}

# Result (server mode)
{
    "title": "Enhanced",                    # Replaced
    "meta": {
        "platform": "Sentinel-2",           # Preserved
        "level": "L2A-Custom",              # Overridden
        "custom": "field"                   # Added
    }
}
```

## File Structure

```
.
├── src/                  # Source code
│   ├── config.py         # Configuration management
│   ├── discovery.py      # Discovery provider
│   ├── gateway.py        # Main gateway
│   └── utils.py          # Utilities
├── overrides/            # External JSON files
│   ├── sentinel2.json
│   └── landsat8.json
├── docs/
│   └── proposal.md       # Design proposal
├── README.md             # Full documentation
├── FEATURE_SPEC.md       # Technical specification
├── product_types.yml     # Configuration file
├── perf_test.py          # Performance tests
├── run_tests.ps1         # Windows test script
└── run_tests.sh          # Linux/macOS test script
```

## Troubleshooting

### External JSON not applied?
- Verify you're using `mode="server"` (not "client")
- Check file path is correct (relative to product_types.yml)
- Look for warnings in logs

### File not found?
- Relative paths are resolved from product_types.yml directory
- Use absolute paths if needed

### Invalid JSON?
- Validate JSON syntax
- Ensure root is an object/dict (not array)

## Performance

Typical overhead per product type:
- JSON loading: 1-10ms (local), 50-500ms (URL)
- Deep merge: 0.1-1ms
- Total: ~1-500ms depending on source

## Next Steps

1. Read [README.md](README.md) for complete documentation
2. Check [FEATURE_SPEC.md](FEATURE_SPEC.md) for API details
3. Review [docs/proposal.md](docs/proposal.md) for design rationale
4. Run performance tests: `python perf_test.py`

## Support

For issues or questions, refer to the full documentation or check logs for warning messages.
