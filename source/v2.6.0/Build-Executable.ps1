# Run from the installed preview after tests pass. Produces an onedir GUI executable.
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$Python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (!(Test-Path -LiteralPath $Python -PathType Leaf)) { throw 'Run Install.ps1 first.' }
& $Python -m unittest -v
if ($LASTEXITCODE -ne 0) { throw 'Tests failed' }
& $Python -m pip install 'pyinstaller>=6,<7'
if ($LASTEXITCODE -ne 0) { throw 'PyInstaller installation failed' }
& $Python -m PyInstaller --noconfirm --clean --onedir --windowed --name RetroRelayOnline main.py
if ($LASTEXITCODE -ne 0) { throw 'Executable build failed' }
$Output = Join-Path $PSScriptRoot 'dist\RetroRelayOnline'
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'sources.json') -Destination $Output -Force
Write-Host "Executable: $Output\RetroRelayOnline.exe" -ForegroundColor Green
Write-Host 'Keep the installed preview and original components; their absolute paths are required.'
