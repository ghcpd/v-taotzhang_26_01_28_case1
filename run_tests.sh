#!/bin/bash
# Bash test script for Linux/macOS
# One-click verification of external JSON override functionality

set -e

echo "============================================================"
echo "Product Type Metadata - Test Suite"
echo "============================================================"
echo ""

# Check Python installation
echo "Checking Python installation..."
if command -v python3 &> /dev/null; then
    PYTHON_CMD=python3
    echo "  Found: $(python3 --version)"
elif command -v python &> /dev/null; then
    PYTHON_CMD=python
    echo "  Found: $(python --version)"
else
    echo "  ERROR: Python not found. Please install Python 3.7+."
    exit 1
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo ""
    echo "Creating virtual environment..."
    $PYTHON_CMD -m venv venv
    echo "  Virtual environment created"
else
    echo ""
    echo "Virtual environment already exists"
fi

# Activate virtual environment
echo ""
echo "Activating virtual environment..."
source venv/bin/activate
echo "  Activated"

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install --upgrade pip -q
pip install -r requirements.txt -q
pip install -r requirements-dev.txt -q
echo "  Dependencies installed"

# Create test data directory
echo ""
echo "Setting up test data..."
mkdir -p overrides

# Create test override files
cat > overrides/sentinel2.json << 'EOF'
{
  "title": "Sentinel-2 MSI Level-2A (Enhanced)",
  "description": "External override applied in server mode",
  "meta": {
    "processingLevel": "L2A-Custom",
    "customField": "server-mode-value"
  },
  "keywords": ["sentinel", "enhanced", "custom"]
}
EOF

cat > overrides/landsat8.json << 'EOF'
{
  "title": "Landsat 8 OLI Level-1 (Enhanced)",
  "description": "External override for Landsat",
  "meta": {
    "processingLevel": "L1-Custom",
    "customField": "enhanced"
  }
}
EOF

# Create test config
cat > product_types.yml << 'EOF'
S2_MSI_L2A:
  external_metadata: "overrides/sentinel2.json"

L8_OLI_L1:
  external_metadata: "overrides/landsat8.json"
EOF

echo "  Test data created"

# Run smoke tests
echo ""
echo "============================================================"
echo "Running Smoke Tests"
echo "============================================================"

# Create test script
cat > smoke_test.py << 'EOF'
import logging
import sys
import time
import yaml
from src.config import ProductTypesConfig
from src.gateway import Gateway

logging.basicConfig(level=logging.INFO)

# Load config
with open('product_types.yml', 'r') as f:
    yaml_data = yaml.safe_load(f)

config = ProductTypesConfig(
    source=yaml_data,
    config_path='product_types.yml'
)

print('\n' + '='*60)
print('TEST 1: Client Mode (Discovery Only)')
print('='*60)

start = time.perf_counter()
client_gateway = Gateway(config, mode='client')
client_gateway.refresh_from_discovery()
client_time = (time.perf_counter() - start) * 1000

client_registry = client_gateway.get_registry()

print('\nProduct types in registry:', len(client_registry))
for pt_id, metadata in client_registry.items():
    print(f'\n  {pt_id}:')
    print(f'    Title: {metadata.get("title")}')
    print(f'    Description: {metadata.get("description")}')
    if 'meta' in metadata:
        print(f'    Meta: {metadata["meta"]}')

print(f'\nExecution time: {client_time:.2f} ms')

print('\n' + '='*60)
print('TEST 2: Server Mode (Discovery + External Overrides)')
print('='*60)

start = time.perf_counter()
server_gateway = Gateway(config, mode='server')
server_gateway.refresh_from_discovery()
server_time = (time.perf_counter() - start) * 1000

server_registry = server_gateway.get_registry()

print('\nProduct types in registry:', len(server_registry))
for pt_id, metadata in server_registry.items():
    print(f'\n  {pt_id}:')
    print(f'    Title: {metadata.get("title")}')
    print(f'    Description: {metadata.get("description")}')
    if 'meta' in metadata:
        print(f'    Meta: {metadata["meta"]}')

print(f'\nExecution time: {server_time:.2f} ms')

print('\n' + '='*60)
print('TEST 3: Compare Client vs Server Mode')
print('='*60)

success_count = 0
for pt_id in client_registry.keys():
    client_meta = client_registry[pt_id]
    server_meta = server_registry[pt_id]
    
    print(f'\n{pt_id}:')
    
    # Check if title was overridden
    if client_meta['title'] != server_meta['title']:
        print(f'  ✓ Title overridden: "{server_meta["title"]}"')
        success_count += 1
    else:
        print(f'  ✗ Title NOT overridden')
    
    # Check if description was overridden
    if client_meta['description'] != server_meta['description']:
        print(f'  ✓ Description overridden')
        success_count += 1
    else:
        print(f'  ✗ Description NOT overridden')
    
    # Check if meta fields were merged
    if 'customField' in server_meta.get('meta', {}):
        print(f'  ✓ Custom field added: "{server_meta["meta"]["customField"]}"')
        success_count += 1
    else:
        print(f'  ✗ Custom field NOT added')

print('\n' + '='*60)
print('SUMMARY')
print('='*60)
print(f'Tests passed: {success_count}/6')
print(f'Client mode time: {client_time:.2f} ms')
print(f'Server mode time: {server_time:.2f} ms')
print(f'Override overhead: {server_time - client_time:.2f} ms')

if success_count == 6:
    print('\n✓ All tests PASSED')
    sys.exit(0)
else:
    print(f'\n✗ Some tests FAILED ({6-success_count} failures)')
    sys.exit(1)
EOF

# Run the test
python smoke_test.py
TEST_RESULT=$?

# Run performance tests
echo ""
echo "============================================================"
echo "Running Performance Tests"
echo "============================================================"
echo ""

python perf_test.py

# Cleanup
echo ""
echo "Cleaning up test files..."
rm -f smoke_test.py

echo ""
echo "============================================================"
if [ $TEST_RESULT -eq 0 ]; then
    echo "ALL TESTS COMPLETED SUCCESSFULLY"
else
    echo "SOME TESTS FAILED"
fi
echo "============================================================"
echo ""

exit $TEST_RESULT
