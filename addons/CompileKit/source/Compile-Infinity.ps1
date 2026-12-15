param(
    [string]$InstallPath = 'C:\RetroRelayOnline\Preview_2000_20261214_180207_633',
    [string]$OutputRoot = 'C:\RetroRelayOnline\Compiled',
    [switch]$Onedir
)
$ErrorActionPreference = 'Stop'
$Root = (Resolve-Path -LiteralPath $InstallPath).Path
$Python = Join-Path $Root '.venv\Scripts\python.exe'
if (!(Test-Path -LiteralPath $Python -PathType Leaf)) { throw 'Existing Infinity Python environment not found. Supply -InstallPath.' }
if ((Get-Content -LiteralPath (Join-Path $Root 'VERSION') -Raw).Trim() -ne '200.0.0') { throw 'Infinity 200.0.0 is required.' }
$Config = Join-Path $Root 'sources.json'
$Sources = Get-Content -LiteralPath $Config -Raw | ConvertFrom-Json
foreach ($Name in @('gaming','anime','mail')) {
    $Spec = $Sources.$Name
    if (!$Spec -or !$Spec.command -or !(Test-Path -LiteralPath $Spec.folder -PathType Container) -or !(Test-Path -LiteralPath $Spec.command[0] -PathType Leaf)) { throw "Missing original $Name component. Keep the existing installation intact." }
}
if (!(Test-Path -LiteralPath (Join-Path $Sources.mail.folder 'server.py') -PathType Leaf)) { throw 'Missing local mail server.' }
$Build = Join-Path $OutputRoot ('Infinity_' + (Get-Date -Format 'yyyyMMdd_HHmmss_fff'))
$Dist = Join-Path $Build 'dist'
$Work = Join-Path $Build 'work'
New-Item -ItemType Directory -Path $Dist,$Work -Force | Out-Null
Push-Location $PSScriptRoot
try {
    & $Python .\infinity.py
    if ($LASTEXITCODE -ne 0) { throw 'Original Infinity source verification failed.' }
    & $Python -m unittest discover -v
    if ($LASTEXITCODE -ne 0) { throw 'Regression tests failed; compilation stopped.' }
    & $Python -m pip install 'pyinstaller>=6,<7'
    if ($LASTEXITCODE -ne 0) { throw 'PyInstaller installation failed.' }
    $Mode = '--onefile'
    if ($Onedir) { $Mode = '--onedir' }
    & $Python -m PyInstaller --noconfirm --clean $Mode --windowed --name RetroRelayOnline --icon (Join-Path $PSScriptRoot 'Infinity.ico') --distpath $Dist --workpath $Work --specpath $Work --paths $PSScriptRoot (Join-Path $PSScriptRoot 'compiled_entry.py')
    if ($LASTEXITCODE -ne 0) { throw 'Executable compilation failed.' }
    $AppDir = $Dist
    if ($Onedir) { $AppDir = Join-Path $Dist 'RetroRelayOnline' }
    $Exe = Join-Path $AppDir 'RetroRelayOnline.exe'
    if (!(Test-Path -LiteralPath $Exe -PathType Leaf)) { throw 'Expected executable not found.' }
    Copy-Item -LiteralPath $Config -Destination (Join-Path $AppDir 'sources.json')
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'VERSION') -Destination $AppDir
    Get-FileHash -LiteralPath $Exe -Algorithm SHA256 | Format-List
    Write-Host "Compiled executable: $Exe" -ForegroundColor Green
    Write-Host 'Keep VERSION and sources.json next to the EXE. Original gaming, anime and local mail installation paths are still required.'
    Write-Host 'Close existing Infinity windows before opening this build. Do not publish sources.json or the runtime data folder.'
    Write-Host 'Windows GUI and component smoke tests remain required.'
} finally { Pop-Location }
