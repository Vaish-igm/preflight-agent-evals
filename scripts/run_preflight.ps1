# Windows PowerShell version of run_preflight.sh
# Usage: powershell -ExecutionPolicy Bypass -File scripts\run_preflight.ps1
$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")
$env:PYTHONPATH = "src"
function Step($name, [scriptblock]$cmd) {
    Write-Host "== $name"
    & $cmd
    if ($LASTEXITCODE -ne 0) { Write-Host "FAILED: $name"; exit 1 }
}
Step "1/4 tests"      { python -m pytest -q }
Step "2/4 self-check" { python -m preflight check --config configs/default.json }
Step "3/4 audit"      { python -m preflight audit --config configs/default.json --out runs/latest }
Step "4/4 profile"    { python benchmarks/profile_preflight.py --config configs/default.json --repeat 3 }
Write-Host "PREFLIGHT OK"
