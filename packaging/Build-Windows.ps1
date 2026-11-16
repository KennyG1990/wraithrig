[CmdletBinding()]
param([string]$MakeNsis, [switch]$ReusePayload)

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$assets = Join-Path $root '.tmp\camera-fps'
$work = Join-Path $root '.tmp\packaging'
$release = Join-Path $root 'dist'
$python = (Resolve-Path -LiteralPath (Join-Path $work 'build-venv\Scripts\python.exe')).Path
$ffmpeg = (Get-Command ffmpeg.exe -ErrorAction Stop).Source
$ffmpegRoot = Split-Path -Parent (Split-Path -Parent $ffmpeg)
if (-not $MakeNsis) {
    $env:NSISDIR = Join-Path $work 'nsis\nsis-3.11'
    $MakeNsis = Join-Path $env:NSISDIR 'Bin\makensis.exe'
}
$MakeNsis = (Resolve-Path -LiteralPath $MakeNsis).Path
$model = Join-Path $assets 'face_landmarker.task'
$portrait = Join-Path $assets 'portrait.jpg'
if ((Get-FileHash -Algorithm SHA256 -LiteralPath $model).Hash -ne '64184E229B263107BC2B804C6625DB1341FF2BB731874B0BCC2FE6544E0BC9FF') {
    throw 'Unexpected Face Landmarker model hash.'
}
New-Item -ItemType Directory -Path $work,$release -Force | Out-Null
$env:PYTHONPATH = (Resolve-Path -LiteralPath (Join-Path $assets 'site')).Path
$env:PYINSTALLER_CONFIG_DIR = Join-Path $work 'cache'
$env:MPLCONFIGDIR = Join-Path $work 'matplotlib'
$distPath = Join-Path $work 'payload'
$installer = Join-Path $release 'WraithRig-Setup-0.1.0-preview.exe'

$pyArgs = @(
    '--noconfirm', '--windowed', '--noupx', '--name', 'WraithRig',
    '--distpath', $distPath, '--workpath', (Join-Path $work 'build'), '--specpath', $work,
    '--collect-data', 'mediapipe', '--collect-binaries', 'mediapipe',
    '--recursive-copy-metadata', 'mediapipe', '--recursive-copy-metadata', 'PySide6-Essentials',
    '--exclude-module', 'PyQt5', '--exclude-module', 'PyQt6', '--exclude-module', 'PySide2',
    '--add-data', ('{0}:assets' -f $model),
    '--add-data', ('{0}:assets' -f $portrait),
    '--add-data', ('{0}:tools' -f $ffmpeg),
    '--add-data', ('{0}:tools' -f (Join-Path $ffmpegRoot 'LICENSE')),
    '--add-data', ('{0}:tools' -f (Join-Path $ffmpegRoot 'README.txt')),
    '--add-data', ('{0}:.' -f (Join-Path $PSScriptRoot 'THIRD-PARTY.md')),
    (Join-Path $root 'wraithrig_entry.py')
)

Push-Location -LiteralPath $root
try {
    if (-not $ReusePayload) {
        $originalPath = $env:PATH
        try {
            # Qt uses Windows' ICU API. Do not resolve a different icuuc.dll from another app on PATH.
            $env:PATH = Join-Path $env:SystemRoot 'System32'
            & $python -m PyInstaller @pyArgs
            if ($LASTEXITCODE -ne 0) { throw "PyInstaller exited with $LASTEXITCODE." }
        } finally {
            $env:PATH = $originalPath
        }
    }

    $payload = (Resolve-Path -LiteralPath (Join-Path $distPath 'WraithRig')).Path
    if (-not (Test-Path -LiteralPath (Join-Path $payload 'WraithRig.exe') -PathType Leaf)) {
        throw 'The frozen application is missing.'
    }
    foreach ($icu in 'icuuc.dll','icudt78.dll') {
        $wrongRuntime = Join-Path $payload ('_internal\' + $icu)
        if (Test-Path -LiteralPath $wrongRuntime -PathType Leaf) {
            Move-Item -LiteralPath $wrongRuntime -Destination (Join-Path $work ('excluded-' + $icu)) -Force
        }
    }
    $manifest = Join-Path $work 'uninstall-manifest.nsh'
    $paths = @(
        Get-ChildItem -LiteralPath $payload -File -Recurse -Force | ForEach-Object {
            $relative = $_.FullName.Substring($payload.Length).Replace('$', '$$')
            'Delete "$INSTDIR{0}"' -f $relative
        }
        Get-ChildItem -LiteralPath $payload -Directory -Recurse -Force | Sort-Object { $_.FullName.Length } -Descending | ForEach-Object {
            $relative = $_.FullName.Substring($payload.Length).Replace('$', '$$')
            'RMDir "$INSTDIR{0}"' -f $relative
        }
    )
    $paths | Set-Content -LiteralPath $manifest -Encoding utf8
    & $MakeNsis '/V2' '/INPUTCHARSET' 'UTF8' "/DOUTPUT=$installer" "/DPAYLOAD=$payload" "/DUNINSTALL_MANIFEST=$manifest" (Join-Path $PSScriptRoot 'wraithrig.nsi')
    if ($LASTEXITCODE -ne 0) { throw "NSIS exited with $LASTEXITCODE." }

    $hash = Get-FileHash -Algorithm SHA256 -LiteralPath $installer
    ('{0}  {1}' -f $hash.Hash.ToLowerInvariant(), (Split-Path -Leaf $installer)) |
        Set-Content -LiteralPath "$installer.sha256" -Encoding ascii
    Get-Item -LiteralPath $installer | Select-Object Name,Length,FullName
    $hash
} finally {
    Pop-Location
}
