$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$setup = (Resolve-Path -LiteralPath (Join-Path $root 'dist\WraithRig-Setup-0.1.0-preview.exe')).Path
$temp = Join-Path $root ('.tmp\packaging\smoke-' + [guid]::NewGuid().ToString('N'))
$target = Join-Path $temp 'Install'
New-Item -ItemType Directory -Path $temp -Force | Out-Null
$report = Join-Path $temp 'installed-smoke.json'

$install = Start-Process -FilePath $setup -ArgumentList @('/S','/LAYOUT',"/D=$target") -WindowStyle Hidden -Wait -PassThru
if ($install.ExitCode -or -not (Test-Path -LiteralPath (Join-Path $target '.layout-test'))) {
    throw "Isolated layout failed with exit code $($install.ExitCode)."
}

$environment = @{
    Path = $env:Path; PYTHONPATH = $env:PYTHONPATH; PYTHONHOME = $env:PYTHONHOME
    LOCALAPPDATA = $env:LOCALAPPDATA; MPLCONFIGDIR = $env:MPLCONFIGDIR
}
try {
    $env:PATH = Join-Path $env:SystemRoot 'System32'
    $env:PYTHONPATH = $null
    $env:PYTHONHOME = $null
    $env:MPLCONFIGDIR = $null
    $env:LOCALAPPDATA = Join-Path $temp 'LocalAppData'
    $options = @('--package-smoke', ('"{0}"' -f $report))
    $exe = Join-Path $target 'WraithRig.exe'
    $smoke = Start-Process -FilePath $exe -ArgumentList $options -WorkingDirectory $temp -WindowStyle Hidden -PassThru
    try {
        Wait-Process -Id $smoke.Id -Timeout 35 -ErrorAction Stop
    } catch {
        if (-not $smoke.HasExited) { $smoke.Kill() }
        throw
    }
    if (-not (Test-Path -LiteralPath $report)) { throw "Packaged app did not produce a smoke report. Exit $($smoke.ExitCode)." }
    Get-Content -LiteralPath $report
    if ($smoke.ExitCode) { throw "Packaged app smoke check failed with exit $($smoke.ExitCode)." }
} finally {
    foreach ($name in $environment.Keys) {
        [Environment]::SetEnvironmentVariable($name, $environment[$name], 'Process')
    }
}

$keep = Join-Path $target 'Unrelated.txt'
'Preserve this file during uninstall.' | Set-Content -LiteralPath $keep
$remove = Start-Process -FilePath (Join-Path $target 'Uninstall.exe') -ArgumentList '/S' -WindowStyle Hidden -Wait -PassThru
if ($remove.ExitCode) { throw "Isolated uninstall returned $($remove.ExitCode)." }
$deadline = [DateTime]::UtcNow.AddSeconds(15)
do {
    if (-not (Test-Path -LiteralPath (Join-Path $target 'WraithRig.exe'))) { break }
    Start-Sleep -Milliseconds 250
} while ([DateTime]::UtcNow -lt $deadline)
$remaining = @(Get-ChildItem -LiteralPath $target -Force -Name)
if ($remaining.Count -ne 1 -or $remaining[0] -ne 'Unrelated.txt') {
    throw "Unexpected uninstall residue: $($remaining -join ', ')."
}
"Installer, standalone startup, and uninstall passed. Report: $report"
