param([string]$InstallPath = 'C:\RetroRelayOnline\Preview_2000_20261214_180207_633')
$ErrorActionPreference = 'Stop'
$Root = (Resolve-Path -LiteralPath $InstallPath).Path
$Python = Join-Path $Root '.venv\Scripts\python.exe'
if (!(Test-Path -LiteralPath $Python -PathType Leaf)) { throw 'Infinity Python environment was not found.' }
if ((Get-Content -LiteralPath (Join-Path $Root 'VERSION') -Raw).Trim() -ne '200.0.0') { throw 'Infinity version 200.0.0 is required.' }
Push-Location $PSScriptRoot
try {
    & $Python -m unittest -v test_visual_design test_icon_pack
    if ($LASTEXITCODE -ne 0) { throw 'Visual add-on tests failed.' }
    & $Python (Join-Path $PSScriptRoot 'visual_launcher.py') $Root
    if ($LASTEXITCODE -ne 0) { throw 'Visual launcher exited with an error.' }
} finally { Pop-Location }
