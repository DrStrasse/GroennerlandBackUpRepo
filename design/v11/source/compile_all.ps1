param(
    [Parameter(Mandatory=$true)][string]$StudioMdl,
    [Parameter(Mandatory=$true)][string]$GameDir
)
$ErrorActionPreference = 'Stop'
if (-not (Test-Path -LiteralPath $StudioMdl -PathType Leaf)) { throw 'studiomdl executable not found' }
if (-not (Test-Path -LiteralPath (Join-Path $GameDir 'gameinfo.txt'))) { throw 'GameDir must contain gameinfo.txt' }
$compiler = (Resolve-Path -LiteralPath $StudioMdl).Path
$game = (Resolve-Path -LiteralPath $GameDir).Path
$failed = @()
Get-ChildItem -LiteralPath $PSScriptRoot -Directory | ForEach-Object {
    $qc = Join-Path $_.FullName 'uniform_diagnostic.qc'
    if (Test-Path -LiteralPath $qc) {
        Push-Location $_.FullName
        try {
            $log = Join-Path $_.FullName 'studiomdl_compile.log'
            & $compiler '-game' $game $qc 2>&1 | Tee-Object -FilePath $log
            $exitCode = $LASTEXITCODE
            if ($exitCode -ne 0 -or (Select-String -LiteralPath $log -Pattern '(?im)^\s*(ERROR|FATAL)\b' -Quiet)) {
                $failed += $_.Name
            }
        } finally { Pop-Location }
    }
}
if ($failed.Count -gt 0) { throw ('Compilation failed: ' + ($failed -join ', ')) }
Write-Host 'Compiler commands completed. Inspect logs and generated models; this does not validate GMod runtime.'
