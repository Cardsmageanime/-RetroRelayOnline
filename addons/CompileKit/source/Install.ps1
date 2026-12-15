$ErrorActionPreference = 'Stop'
& py -3.12 (Join-Path $PSScriptRoot 'infinity.py')
if ($LASTEXITCODE -ne 0) { throw 'Source consistency check failed' }
$Root = 'C:\RetroRelayOnline'
$Target = Join-Path $Root ('Preview_2000_' + (Get-Date -Format 'yyyyMMdd_HHmmss_fff'))
$Gaming = 'C:\RetroRelayStandalone\RetroRelayBrowser.exe'
$Anime = 'C:\RRAnimeBrowser04'
$Mail = 'C:\RetroRelayMail-Preview'
$AnimeExe = Get-ChildItem -LiteralPath (Join-Path $Anime 'dist') -Filter 'RetroRelayAnimeBrowser.exe' -Recurse -File | Select-Object -First 1
if (!$AnimeExe) { throw 'Original anime executable not found. No original files changed.' }
foreach ($Path in @($Gaming,(Join-Path $Mail 'server.py'))) { if (!(Test-Path -LiteralPath $Path -PathType Leaf)) { throw "Missing $Path" } }
New-Item -ItemType Directory -Path $Target -Force | Out-Null
foreach ($Name in @('.gitattributes','main.py','fusion.py','fusion_ui.py','genesis.py','genesis_ui.py','test_genesis.py','infinity.py','infinity_ui.py','test_infinity.py','SOURCE_MANIFEST.json','eternity.py','eternity_ui.py','test_eternity.py','quantum.py','quantum_ui.py','test_quantum.py','sentinel.py','sentinel_ui.py','test_sentinel.py','titan.py','titan_ui.py','test_titan.py','vanguard.py','vanguard_ui.py','test_vanguard.py','phoenix.py','phoenix_ui.py','test_phoenix.py','evolution.py','evolution_ui.py','test_evolution.py','horizon.py','horizon_ui.py','test_horizon.py','nexus.py','nexus_ui.py','test_nexus.py','ascension.py','ascension_ui.py','test_ascension.py','test_fusion.py','themes.py','privacy.py','performance.py','test_cycle.py','Build-Executable.ps1','foundation.py','test_foundation.py','core.py','integration.py','test_core.py','test_integration.py','mail_policy.py','diagnostics.py','test_mail_policy.py','requirements.txt','Start.ps1','README.md','VERSION')) { Copy-Item -LiteralPath (Join-Path $PSScriptRoot $Name) -Destination $Target }
$MailCopy = Join-Path $Target 'MailPreview'
New-Item -ItemType Directory -Path $MailCopy | Out-Null
foreach ($Name in @('server.py','index.html','app.js','style.css','requirements.txt')) { Copy-Item -LiteralPath (Join-Path $Mail $Name) -Destination $MailCopy }
& py -3.12 -m venv (Join-Path $Target '.venv')
if ($LASTEXITCODE -ne 0) { throw 'Python environment failed' }
$Python = Join-Path $Target '.venv\Scripts\python.exe'
& $Python -m pip install -r (Join-Path $Target 'requirements.txt') -r (Join-Path $MailCopy 'requirements.txt')
if ($LASTEXITCODE -ne 0) { throw 'Dependency installation failed' }
$Sources = @{gaming=@{folder=(Split-Path $Gaming);command=@($Gaming)};anime=@{folder=$AnimeExe.DirectoryName;command=@($AnimeExe.FullName)};mail=@{folder=$MailCopy;command=@($Python,(Join-Path $MailCopy 'server.py'))}}
$Sources | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $Target 'sources.json') -Encoding UTF8
Push-Location $Target
try { & $Python -m unittest -v; if ($LASTEXITCODE -ne 0) { throw 'Tests failed' }; & $Python -c 'from PySide6.QtWebEngineWidgets import QWebEngineView'; if ($LASTEXITCODE -ne 0) { throw 'WebEngine import failed' } } finally { Pop-Location }
Write-Host "Installed integration preview: $Target" -ForegroundColor Green
& (Join-Path $Target 'Start.ps1')
