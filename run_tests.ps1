param(
    [string]$Python = "python"
)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $root
$venv = Join-Path $root '.venv'
if (-not (Test-Path $venv)) {
    & $Python -m venv $venv
}
$activate = Join-Path $venv 'Scripts\Activate.ps1'
. $activate

& python -m pip install -U pip
& python -m pip install -r requirements-dev.txt

Write-Host "Running pytest..."
& pytest -q

Write-Host "Running perf_test.py..."
& python perf_test.py

Write-Host "Smoke check client vs server mode..."
& python -c "from src.gateway import Gateway; from src.config import load_product_types_config; cfg=load_product_types_config('tests/data/product_types.yml'); client=Gateway(cfg, mode='client'); client.refresh_from_discovery(); server=Gateway(cfg, mode='server'); server.refresh_from_discovery(); print('CLIENT keywords S2:', client.get_registry()['S2_MSI_L2A']['keywords']); print('SERVER keywords S2:', server.get_registry()['S2_MSI_L2A']['keywords'])"

Write-Host " All checks done"
