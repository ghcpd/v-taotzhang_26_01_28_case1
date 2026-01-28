param(
    [switch]$SkipPerf
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$venvPath = Join-Path $root ".venv"

Write-Host "[run_tests] Using root: $root"

if (-not (Test-Path $venvPath)) {
    Write-Host "[run_tests] Creating virtual environment at $venvPath"
    python -m venv $venvPath
}

$activate = Join-Path $venvPath "Scripts/Activate.ps1"
. $activate

Write-Host "[run_tests] Upgrading pip and installing dependencies"
pip install --upgrade pip | Out-Null
pip install -r (Join-Path $root "requirements-dev.txt") | Out-Null

$sw = [System.Diagnostics.Stopwatch]::StartNew()

Write-Host "[run_tests] Running pytest"
pytest --maxfail=1 -q

$pytestTime = $sw.Elapsed

Write-Host "[run_tests] Running smoke check (client vs server)"
python (Join-Path $root "smoke_check.py")

$smokeTime = $sw.Elapsed - $pytestTime

if (-not $SkipPerf) {
    Write-Host "[run_tests] Running perf test (small sample)"
    python (Join-Path $root "perf_test.py") --num 500
}

$sw.Stop()

$msg = "[run_tests] Done. Timings:`n" +
    "  pytest: $($pytestTime.TotalSeconds.ToString('F3')) s`n" +
    "  smoke : $($smokeTime.TotalSeconds.ToString('F3')) s`n" +
    "  total : $($sw.Elapsed.TotalSeconds.ToString('F3')) s"
Write-Host $msg
