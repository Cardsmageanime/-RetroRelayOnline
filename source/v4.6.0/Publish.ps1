# Publish only the public source package, never installed state or user data.
$ErrorActionPreference = 'Stop'
$Repo = 'C:\RetroRelayOnline-GitHub'
$Names = @('Install.ps1','Start.ps1','Build-Executable.ps1','Publish.ps1','README.md','VERSION','core.py','diagnostics.py','foundation.py','integration.py','mail_policy.py','main.py','fusion.py','fusion_ui.py','vanguard.py','vanguard_ui.py','test_vanguard.py','phoenix.py','phoenix_ui.py','test_phoenix.py','evolution.py','evolution_ui.py','test_evolution.py','horizon.py','horizon_ui.py','test_horizon.py','nexus.py','nexus_ui.py','test_nexus.py','ascension.py','ascension_ui.py','test_ascension.py','test_fusion.py','requirements.txt','test_core.py','test_foundation.py','test_integration.py','test_mail_policy.py','themes.py','privacy.py','performance.py','test_cycle.py')
foreach ($Name in $Names) { if (!(Test-Path -LiteralPath (Join-Path $PSScriptRoot $Name) -PathType Leaf)) { throw "Missing $Name" } }
Push-Location $Repo
try {
    $Remote = git remote get-url origin
    if ($LASTEXITCODE -ne 0 -or $Remote -ne 'https://github.com/Cardsmageanime/-RetroRelayOnline.git') { throw 'Unexpected Git remote' }
    $Dirty = git status --porcelain
    if ($LASTEXITCODE -ne 0 -or $Dirty) { throw 'Repository must be clean before publication' }
    $Branch = git branch --show-current
    if ($LASTEXITCODE -ne 0 -or $Branch -ne 'main') { throw 'Expected main branch' }
    git pull --ff-only origin main
    if ($LASTEXITCODE -ne 0) { throw 'Pull failed' }
    $Target = Join-Path $Repo 'source\v4.6.0'
    if (Test-Path -LiteralPath $Target) { throw 'Version directory already exists; inspect it before updating.' }
    New-Item -ItemType Directory -Path $Target | Out-Null
    foreach ($Name in $Names) { Copy-Item -LiteralPath (Join-Path $PSScriptRoot $Name) -Destination $Target }
    git add -- source/v4.6.0
    if ($LASTEXITCODE -ne 0) { throw 'Git add failed' }
    git diff --cached --stat
    git commit -m 'v4.6.0 - Vanguard Edition five milestone preview'
    if ($LASTEXITCODE -ne 0) { throw 'Commit failed' }
    git push -u origin main
    if ($LASTEXITCODE -ne 0) { throw 'Push failed; local commit preserved' }
} finally { Pop-Location }
