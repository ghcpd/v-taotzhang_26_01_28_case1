Param(
  [string]$Python = "python"
)

$ErrorActionPreference = "Stop"

Write-Host "== Creating/using venv ==" -ForegroundColor Cyan
if (-not (Test-Path ".venv")) {
  & $Python -m venv .venv
}

$venvPy = Join-Path ".venv" "Scripts\python.exe"

Write-Host "== Installing dependencies ==" -ForegroundColor Cyan
& $venvPy -m pip install --upgrade pip
& $venvPy -m pip install -r requirements.txt

Write-Host "== Smoke check (client vs server) ==" -ForegroundColor Cyan
$sw = [System.Diagnostics.Stopwatch]::StartNew()
& $venvPy .\smoke_check.py --config .\examples\product_types.yml
$sw.Stop()
Write-Host ("Smoke total time: {0} ms" -f $sw.ElapsedMilliseconds)

Write-Host "== Perf test ==" -ForegroundColor Cyan
& $venvPy .\perf_test.py --n 5000

Write-Host "OK" -ForegroundColor Green
