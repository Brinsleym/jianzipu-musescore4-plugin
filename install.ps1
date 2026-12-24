# SPDX-License-Identifier: GPL-3.0-only

<#
.SYNOPSIS
    Installs (or removes) Jianzipu Notation for MuseScore Studio 4 on Windows.
.DESCRIPTION
    Copies the plugin and its auto-start extension, enables both, and installs the
    guqin fonts for the current user. Needs no administrator rights.
.PARAMETER Uninstall
    Removes the plugin and the extension. The fonts stay, because scores need them.
.PARAMETER PluginsPath
    MuseScore's plugins folder. Found automatically, also when it was changed in MuseScore.
.PARAMETER DataPath
    MuseScore's data folder, which holds "extensions".
.PARAMETER SkipFonts
    Leaves the fonts alone.
#>
[CmdletBinding()]
param(
    [switch]$Uninstall,
    [string]$PluginsPath,
    [string]$DataPath = (Join-Path $env:LOCALAPPDATA 'MuseScore\MuseScore4'),
    [switch]$SkipFonts
)

$ErrorActionPreference = 'Stop'

$PluginFiles = 'Jianzipu-Notation.qml', 'JianzipuPopup.qml', 'jianzipu.js', 'ink.js', 'Jianzipu notation.mpal'
$ExtensionName = 'jianzipu-autostart'
$Fonts = [ordered]@{
    'Jianzipu Kai'      = 'JianzipuKai.ttf'
    # Scores made with version 1.1 or older
    'ShanZiJianZiPu'    = 'ShanZiJianZiPu.otf'
    'Noto Qin Jianzipu' = 'qinfont.otf'
}

# What MuseScore keeps in extensions\config.json: when each plugin runs
$ExecPoints = [ordered]@{
    'musescore://extensions/v1/guqin/jianzipu-notation.qml' = 'manually'
    'action://extensions/jianzipu-autostart'                = 'onpost_project_opened'
}

function Find-PluginsPath {
    $ini = Join-Path $env:APPDATA 'MuseScore\MuseScore4.ini'
    if (Test-Path -LiteralPath $ini) {
        $line = Get-Content -LiteralPath $ini -Encoding UTF8 | Where-Object { $_ -like 'paths\myPlugins=*' } | Select-Object -First 1
        if ($line) {
            return $line.Substring($line.IndexOf('=') + 1).Trim('"').Replace('/', '\')
        }
    }
    Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'MuseScore4\Plugins'
}

function Update-Config([string]$Path, [bool]$Add) {
    $entries = @()
    if (Test-Path -LiteralPath $Path) {
        Copy-Item -LiteralPath $Path "$Path.bak" -Force
        $parsed = ConvertFrom-Json ([IO.File]::ReadAllText($Path))
        $entries = @($parsed | Where-Object { $_ -and -not $ExecPoints.Contains([string]$_.uri) })
    }
    if ($Add) {
        foreach ($uri in $ExecPoints.Keys) {
            $entries += [pscustomobject]@{
                actions = @([pscustomobject]@{ code = 'main'; exec_point = $ExecPoints[$uri] })
                uri     = $uri
            }
        }
    }
    $json = if ($entries.Count) { ConvertTo-Json -InputObject $entries -Depth 6 } else { '[]' }
    [IO.File]::WriteAllText($Path, $json)       # UTF-8 without a byte order mark
}

function Install-Font([string]$Name, [string]$Source, [bool]$Update) {
    # MuseScore only finds fonts under "(TrueType)", also when they are .otf files
    $value = "$Name (TrueType)"
    $key = 'Software\Microsoft\Windows NT\CurrentVersion\Fonts'
    $folder = Join-Path $env:LOCALAPPDATA 'Microsoft\Windows\Fonts'
    foreach ($root in 'HKLM:', 'HKCU:') {
        $fontKey = Get-Item -Path "$root\$key" -ErrorAction SilentlyContinue
        $file = if ($fontKey) { $fontKey.GetValue($value) }
        if (-not $file) { continue }
        if (-not (Split-Path $file)) { $file = Join-Path "$env:WINDIR\Fonts" $file }
        if (-not $Update -or ((Test-Path -LiteralPath $file) -and (Get-FileHash -LiteralPath $file).Hash -eq (Get-FileHash -LiteralPath $Source).Hash)) {
            Write-Host "  $Name is already installed"
            return
        }
        if ($root -eq 'HKLM:') {
            Write-Warning "Another version of $Name is installed for all users. Uninstall it under Settings > Personalization > Fonts, and run this again."
            return
        }
    }

    if (-not ('JianzipuSetup.Gdi' -as [type])) {
        Add-Type -Namespace JianzipuSetup -Name Gdi -MemberDefinition @'
[DllImport("gdi32.dll", CharSet = CharSet.Unicode)] public static extern int AddFontResourceW(string path);
[DllImport("gdi32.dll", CharSet = CharSet.Unicode)] public static extern bool RemoveFontResourceW(string path);
[DllImport("user32.dll")] public static extern IntPtr SendMessageTimeout(IntPtr window, uint message, IntPtr w, IntPtr l, uint flags, uint timeout, out IntPtr result);
'@
    }

    $target = Join-Path $folder (Split-Path $Source -Leaf)
    New-Item -ItemType Directory -Force $folder | Out-Null
    if (Test-Path -LiteralPath $target) {
        # Windows keeps the older version open until it is told to let go, once for each time it was added
        for ($i = 0; $i -lt 20 -and [JianzipuSetup.Gdi]::RemoveFontResourceW($target); $i++) { }
        # Its font cache may still use the file until the next sign-in: it can be renamed then, but not replaced or deleted
        Move-Item -LiteralPath $target "$target.$([guid]::NewGuid().ToString('N')).old"
        Remove-Item "$target.*.old" -Force -ErrorAction SilentlyContinue
    }
    Copy-Item -LiteralPath $Source $target -Force
    if (-not (Test-Path "HKCU:\$key")) { New-Item "HKCU:\$key" -Force | Out-Null }
    New-ItemProperty "HKCU:\$key" -Name $value -Value $target -PropertyType String -Force | Out-Null

    # Make it available now instead of after the next sign-in
    [void][JianzipuSetup.Gdi]::AddFontResourceW($target)
    $result = [IntPtr]::Zero
    [void][JianzipuSetup.Gdi]::SendMessageTimeout([IntPtr]0xffff, 0x1D, [IntPtr]::Zero, [IntPtr]::Zero, 2, 1000, [ref]$result)
    Write-Host "  $Name installed"
}

# ---- Checks --------------------------------------------------------------------

if (Get-Process -Name MuseScore4 -ErrorAction SilentlyContinue) {
    throw 'MuseScore is open. Save your scores, close every MuseScore window, and run this again.'
}

if (-not $PluginsPath) { $PluginsPath = Find-PluginsPath }
$pluginFolder = Join-Path $PluginsPath 'Guqin'
$extensionsFolder = Join-Path $DataPath 'extensions'
$extensionFolder = Join-Path $extensionsFolder $ExtensionName
$config = Join-Path $extensionsFolder 'config.json'

# ---- Uninstall -----------------------------------------------------------------

if ($Uninstall) {
    foreach ($file in $PluginFiles) {
        $path = Join-Path $pluginFolder $file
        if (Test-Path -LiteralPath $path) { Remove-Item -LiteralPath $path }
    }
    if ((Test-Path -LiteralPath $pluginFolder) -and -not (Get-ChildItem -LiteralPath $pluginFolder -Force)) {
        Remove-Item -LiteralPath $pluginFolder
    }
    foreach ($file in 'manifest.json', 'main.js') {
        $path = Join-Path $extensionFolder $file
        if (Test-Path -LiteralPath $path) { Remove-Item -LiteralPath $path }
    }
    if ((Test-Path -LiteralPath $extensionFolder) -and -not (Get-ChildItem -LiteralPath $extensionFolder -Force)) {
        Remove-Item -LiteralPath $extensionFolder
    }
    if (Test-Path -LiteralPath $config) { Update-Config $config $false }

    Write-Host 'Jianzipu Notation is removed.' -ForegroundColor Green
    Write-Host 'The fonts are still installed, so scores that use them keep their characters.'
    Write-Host 'To remove the palette, right-click "Jianzipu notation" in MuseScore and choose Hide/Delete palette.'
    return
}

# ---- Install -------------------------------------------------------------------

$oldConfig = Join-Path $DataPath 'plugins\plugins.json'
if (-not (Test-Path -LiteralPath $config) -and (Test-Path -LiteralPath $oldConfig)) {
    # MuseScore ignores this older list once config.json exists, which would switch the other plugins off
    throw 'MuseScore still uses its older plugin settings. Open MuseScore, turn any plugin on or off under Home > Plugins, close it, and run this again.'
}

Write-Host "Plugin      $pluginFolder"
New-Item -ItemType Directory -Force $pluginFolder | Out-Null
foreach ($file in $PluginFiles) {
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot "plugin\Guqin\$file") $pluginFolder -Force
}

Write-Host "Auto-start  $extensionFolder"
New-Item -ItemType Directory -Force $extensionFolder | Out-Null
foreach ($file in 'manifest.json', 'main.js') {
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot "extension\$ExtensionName\$file") $extensionFolder -Force
}
Update-Config $config $true

if (-not $SkipFonts) {
    Write-Host 'Fonts'
    foreach ($name in $Fonts.Keys) {
        Install-Font $name (Join-Path $PSScriptRoot "plugin\Guqin\fonts\$($Fonts[$name])") ($name -eq 'Jianzipu Kai')
    }
}

Write-Host ''
Write-Host 'Jianzipu Notation is installed.' -ForegroundColor Green
Write-Host 'One step is left, inside MuseScore:'
Write-Host '  1. Open or create a score.'
Write-Host '  2. In the Palettes panel, right-click the name of the top palette and choose "Load palette..."'
Write-Host "  3. Open $(Join-Path $pluginFolder 'Jianzipu notation.mpal')"
