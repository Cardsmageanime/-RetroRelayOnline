param([string]$BuildDir = 'C:\RetroRelayOnline\Compiled\Infinity_20261215_025359_332\dist', [string]$Compiler)
$ErrorActionPreference = 'Stop'
$BuildDir = (Resolve-Path -LiteralPath $BuildDir).Path
foreach ($name in @('RetroRelayOnline.exe','VERSION','sources.json')) {
    if (-not (Test-Path -LiteralPath (Join-Path $BuildDir $name) -PathType Leaf)) { throw "Missing build file: $name" }
}
if ((Get-Content -LiteralPath (Join-Path $BuildDir 'VERSION') -Raw).Trim() -notin @('200.0','200.0.0')) { throw 'Expected Infinity 200.0' }
$hash = (Get-FileHash -LiteralPath (Join-Path $BuildDir 'RetroRelayOnline.exe') -Algorithm SHA256).Hash
if ($hash -ne 'BA7164655D2005488724D989AFC0617183BDB023558407363DCE3FD9FC12044C') { throw 'EXE does not match the verified compilation. Review the build before packaging.' }
if (-not $Compiler) {
    $cmd = Get-Command ISCC.exe -ErrorAction SilentlyContinue
    if ($cmd) { $Compiler = $cmd.Source }
    else {
        foreach ($root in @(${env:ProgramFiles(x86)}, $env:ProgramFiles, (Join-Path $env:LOCALAPPDATA 'Programs'))) {
            if (-not $root) { continue }
            foreach ($version in @('Inno Setup 7','Inno Setup 6')) {
                $candidate = Join-Path (Join-Path $root $version) 'ISCC.exe'
                if (Test-Path -LiteralPath $candidate -PathType Leaf) { $Compiler = $candidate; break }
            }
            if ($Compiler) { break }
        }
    }
}
if (-not $Compiler -or -not (Test-Path -LiteralPath $Compiler -PathType Leaf)) { throw 'Locate ISCC.exe and rerun with -Compiler "full path".' }
Write-Warning 'Personal installer only: sources.json is embedded. Do not publish the resulting EXE.'
& $Compiler "/DBuildDir=$BuildDir" (Join-Path $PSScriptRoot 'Infinity.iss')
if ($LASTEXITCODE -ne 0) { throw "Inno Setup failed: $LASTEXITCODE" }
$out = Join-Path $PSScriptRoot 'setup_output\RetroRelayOnline-Infinity-Setup.exe'
if (-not (Test-Path -LiteralPath $out -PathType Leaf)) { throw 'Installer output missing' }
Get-FileHash -LiteralPath $out -Algorithm SHA256
