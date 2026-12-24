# SPDX-License-Identifier: GPL-3.0-only
# Runs install.ps1 against a throwaway folder. Add -Fonts to install the real fonts too.
param([switch]$Fonts)

$ErrorActionPreference = 'Stop'
$installer = Join-Path $PSScriptRoot '..\install.ps1'
$root = Join-Path ([IO.Path]::GetTempPath()) "jianzipu-test-$([guid]::NewGuid())"
$realAppData = $env:APPDATA

function Assert([bool]$Condition, [string]$Message) { if (-not $Condition) { throw "FAILED: $Message" } }
function Read-Config {
    $points = @{}
    foreach ($entry in (ConvertFrom-Json ([IO.File]::ReadAllText("$root\data\extensions\config.json")))) {
        $points[$entry.uri] = "$($entry.actions | ForEach-Object { $_.exec_point })"
    }
    $points
}

try {
    # MuseScore with a changed plugins folder, one plugin on and one that was never touched
    New-Item -ItemType Directory "$root\appdata\MuseScore", "$root\data\extensions" | Out-Null
    $plugins = "$root\my plugins"
    "[application]`r`npaths\myPlugins=$($plugins.Replace('\', '/'))`r`n" | Set-Content "$root\appdata\MuseScore\MuseScore4.ini" -Encoding ASCII
    [IO.File]::WriteAllText("$root\data\extensions\config.json",
        '[{"actions":[{"code":"main","exec_point":"manually"}],"uri":"musescore://extensions/a"},{"actions":[],"uri":"musescore://extensions/b"}]')
    $env:APPDATA = "$root\appdata"

    foreach ($run in 'first', 'second') {       # the second run is an update
        & $installer -DataPath "$root\data" -SkipFonts:(-not $Fonts) *> $null
        foreach ($file in 'Jianzipu-Notation.qml', 'JianzipuPopup.qml', 'jianzipu.js', 'ink.js', 'Jianzipu notation.mpal') {
            Assert (Test-Path "$plugins\Guqin\$file") "$run install copies $file"
        }
        foreach ($file in 'manifest.json', 'main.js') {
            Assert (Test-Path "$root\data\extensions\jianzipu-autostart\$file") "$run install copies $file"
        }
        $config = Read-Config
        Assert ($config.Count -eq 4) "$run install keeps one entry per plugin"
        Assert ($config['musescore://extensions/a'] -eq 'manually') "$run install keeps other plugins on"
        Assert ($config['musescore://extensions/v1/guqin/jianzipu-notation.qml'] -eq 'manually') "$run install enables the plugin"
        Assert ($config['action://extensions/jianzipu-autostart'] -eq 'onpost_project_opened') "$run install enables auto-start"
        $first = [IO.File]::ReadAllBytes("$root\data\extensions\config.json")[0]
        Assert ($first -eq [byte][char]'[') "$run install writes config.json without a byte order mark"
        Assert ([IO.File]::ReadAllText("$root\data\extensions\config.json") -match '"actions":\s*\[\s*\]') "$run install keeps empty lists"
    }

    if ($Fonts) {
        $key = 'HKCU:\Software\Microsoft\Windows NT\CurrentVersion\Fonts'
        foreach ($name in 'Jianzipu Kai', 'ShanZiJianZiPu', 'Noto Qin Jianzipu') {
            $installed = 'HKCU:', 'HKLM:' | ForEach-Object { (Get-ItemProperty $key.Replace('HKCU:', $_))."$name (TrueType)" } | Where-Object { $_ }
            Assert ([bool]$installed) "font $name is installed"
        }

        # Another version of the font takes the place of the installed one, and back
        $repo = Split-Path $PSScriptRoot
        New-Item -ItemType Directory "$root\other" | Out-Null
        Copy-Item "$repo\install.ps1", "$repo\plugin", "$repo\extension" "$root\other" -Recurse
        $font = 'plugin\Guqin\fonts\JianzipuKai.ttf'
        [IO.File]::WriteAllBytes("$root\other\$font", [IO.File]::ReadAllBytes("$repo\$font") + [byte[]](0, 0, 0, 0))
        foreach ($folder in "$root\other", $repo) {
            & "$folder\install.ps1" -DataPath "$root\data" *> $null
            Assert ((Get-FileHash (Get-ItemProperty $key).'Jianzipu Kai (TrueType)').Hash -eq (Get-FileHash "$folder\$font").Hash) "the font is replaced by the one from $folder"
        }
    }

    'mine' | Set-Content "$plugins\Guqin\other.txt"
    & $installer -DataPath "$root\data" -Uninstall *> $null
    Assert ((Get-ChildItem "$plugins\Guqin").Name -eq 'other.txt') 'uninstall removes its own files only'
    Assert (-not (Test-Path "$root\data\extensions\jianzipu-autostart")) 'uninstall removes the extension'
    Assert ((Read-Config).Count -eq 2) 'uninstall leaves the other plugins'

    # A fresh MuseScore without any plugin settings
    New-Item -ItemType Directory "$root\fresh" | Out-Null
    & $installer -DataPath "$root\fresh" -PluginsPath "$root\fresh plugins" -SkipFonts *> $null
    Assert (Test-Path "$root\fresh\extensions\config.json") 'install works without an earlier config.json'

    # MuseScore 4.3 settings that were never converted must not be hidden
    New-Item -ItemType Directory "$root\old\plugins" | Out-Null
    '[]' | Set-Content "$root\old\plugins\plugins.json"
    $refused = $false
    try { & $installer -DataPath "$root\old" -PluginsPath "$root\old plugins" -SkipFonts *> $null } catch { $refused = $true }
    Assert ($refused -and -not (Test-Path "$root\old plugins")) 'install stops before changing anything when old settings exist'

    Write-Host "ok: installer (PowerShell $($PSVersionTable.PSVersion))"
} finally {
    $env:APPDATA = $realAppData
    if (Test-Path $root) { Remove-Item $root -Recurse -Force }
}
