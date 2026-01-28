#!/usr/bin/env pwsh
# PowerShell test script for Windows
# One-click verification of external JSON override functionality

Write-Host "=" -NoNewline -ForegroundColor Cyan
Write-Host ("=" * 58) -ForegroundColor Cyan
Write-Host "Product Type Metadata - Test Suite" -ForegroundColor Cyan
Write-Host ("=" * 60) -ForegroundColor Cyan
Write-Host ""

$ErrorActionPreference = "Stop"

# Check Python installation
Write-Host "Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "  Found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "  ERROR: Python not found. Please install Python 3.7+." -ForegroundColor Red
    exit 1
}

# Create virtual environment if it doesn't exist
if (-not (Test-Path "venv")) {
    Write-Host "`nCreating virtual environment..." -ForegroundColor Yellow
    python -m venv venv
    Write-Host "  Virtual environment created" -ForegroundColor Green
} else {
    Write-Host "`nVirtual environment already exists" -ForegroundColor Green
}

# Activate virtual environment
Write-Host "`nActivating virtual environment..." -ForegroundColor Yellow
& ".\venv\Scripts\Activate.ps1"
Write-Host "  Activated" -ForegroundColor Green

# Install dependencies
Write-Host "`nInstalling dependencies..." -ForegroundColor Yellow
python -m pip install --upgrade pip -q
pip install -r requirements.txt -q
pip install -r requirements-dev.txt -q
Write-Host "  Dependencies installed" -ForegroundColor Green

# Create test data directory
Write-Host "`nSetting up test data..." -ForegroundColor Yellow
if (-not (Test-Path "overrides")) {
    New-Item -ItemType Directory -Path "overrides" | Out-Null
}

# Create test override files
$sentinel2Override = @{
    title = "Sentinel-2 MSI Level-2A (Enhanced)"
    description = "External override applied in server mode"
    meta = @{
        processingLevel = "L2A-Custom"
        customField = "server-mode-value"
    }
    keywords = @("sentinel", "enhanced", "custom")
} | ConvertTo-Json

$landsatOverride = @{
    title = "Landsat 8 OLI Level-1 (Enhanced)"
    description = "External override for Landsat"
    meta = @{
        processingLevel = "L1-Custom"
        customField = "enhanced"
    }
} | ConvertTo-Json

Set-Content -Path "overrides\sentinel2.json" -Value $sentinel2Override
Set-Content -Path "overrides\landsat8.json" -Value $landsatOverride

# Create test config
$configYaml = @"
S2_MSI_L2A:
  external_metadata: "overrides/sentinel2.json"

L8_OLI_L1:
  external_metadata: "overrides/landsat8.json"
"@

Set-Content -Path "product_types.yml" -Value $configYaml
Write-Host "  Test data created" -ForegroundColor Green

# Run smoke tests
Write-Host "`n" -NoNewline
Write-Host ("=" * 60) -ForegroundColor Cyan
Write-Host "Running Smoke Tests" -ForegroundColor Cyan
Write-Host ("=" * 60) -ForegroundColor Cyan

# Create test script
@'
# -*- coding: utf-8 -*-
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
        print(f'  [PASS] Title overridden: "{server_meta["title"]}"')
        success_count += 1
    else:
        print(f'  [FAIL] Title NOT overridden')
    
    # Check if description was overridden
    if client_meta['description'] != server_meta['description']:
        print(f'  [PASS] Description overridden')
        success_count += 1
    else:
        print(f'  [FAIL] Description NOT overridden')
    
    # Check if meta fields were merged
    if 'customField' in server_meta.get('meta', {}):
        print(f'  [PASS] Custom field added: "{server_meta["meta"]["customField"]}"')
        success_count += 1
    else:
        print(f'  [FAIL] Custom field NOT added')

print('\n' + '='*60)
print('SUMMARY')
print('='*60)
print(f'Tests passed: {success_count}/6')
print(f'Client mode time: {client_time:.2f} ms')
print(f'Server mode time: {server_time:.2f} ms')
print(f'Override overhead: {server_time - client_time:.2f} ms')

if success_count == 6:
    print('\n[SUCCESS] All tests PASSED')
    sys.exit(0)
else:
    print(f'\n[FAILURE] Some tests FAILED ({6-success_count} failures)')
    sys.exit(1)
'@ | Set-Content -Path "smoke_test.py" -Encoding UTF8

# Run the test
python smoke_test.py

$testResult = $LASTEXITCODE

# Run performance tests
Write-Host "`n" -NoNewline
Write-Host ("=" * 60) -ForegroundColor Cyan
Write-Host "Running Performance Tests" -ForegroundColor Cyan
Write-Host ("=" * 60) -ForegroundColor Cyan
Write-Host ""

python perf_test.py

# Cleanup
Write-Host "`nCleaning up test files..." -ForegroundColor Yellow
Remove-Item "smoke_test.py" -ErrorAction SilentlyContinue

Write-Host "`n" -NoNewline
Write-Host ("=" * 60) -ForegroundColor Cyan
if ($testResult -eq 0) {
    Write-Host "ALL TESTS COMPLETED SUCCESSFULLY" -ForegroundColor Green
} else {
    Write-Host "SOME TESTS FAILED" -ForegroundColor Red
}
Write-Host ("=" * 60) -ForegroundColor Cyan
Write-Host ""

exit $testResult
