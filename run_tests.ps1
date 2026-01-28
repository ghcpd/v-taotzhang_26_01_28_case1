param([switch]$Recreate)

$ErrorActionPreference = "Stop"
$venv = ".venv"

if ($Recreate -and (Test-Path $venv)) {
  Remove-Item -Recurse -Force $venv
}

if (-not (Test-Path $venv)) {
  py -3 -m venv $venv
}

& "$venv/Scripts/pip.exe" install --upgrade pip
& "$venv/Scripts/pip.exe" install -r requirements-dev.txt

$env:PYTHONPATH = "$PWD;${env:PYTHONPATH}"

Write-Host "== Pytest =="
& "$venv/Scripts/pytest.exe" -q

Write-Host "== perf_test =="
& "$venv/Scripts/python.exe" perf_test.py
