# Installation

[中文](installation.zh-CN.md)

- [Windows](#windows)
- [Load the palette](#load-the-palette)
- [Update](#update)
- [Remove](#remove)
- [Troubleshooting](#troubleshooting)
- [macOS and Linux](#macos-and-linux)

## Windows

You need [MuseScore Studio](https://musescore.org) 4.7. Open it at least once before you install.

1. Download `jianzipu-notation-….zip` from the [latest release](https://github.com/Brinsleym/jianzipu-musescore4-plugin/releases/latest).
2. Right-click the zip, choose **Extract All…**, and open the extracted folder.
3. Save your scores and close every MuseScore window.
4. Double-click **`Install.cmd`**. Windows may ask whether you want to run a file from the internet. It only starts [`install.ps1`](../install.ps1), which you can read first.
5. [Load the palette](#load-the-palette).

### What the installer does

| Step | Where |
|---|---|
| Copies the plugin and the palette file | `Documents\MuseScore4\Plugins\Guqin` |
| Copies the auto-start extension | `%LOCALAPPDATA%\MuseScore\MuseScore4\extensions\jianzipu-autostart` |
| Turns both on. The old settings are kept as `config.json.bak` | `%LOCALAPPDATA%\MuseScore\MuseScore4\extensions\config.json` |
| Installs the guqin fonts for your user account, unless you already have them | `%LOCALAPPDATA%\Microsoft\Windows\Fonts` |

It needs no administrator rights and changes nothing else. If you chose another plugins folder in MuseScore, it uses that one.

You can also run it from PowerShell, in the extracted folder:

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

`Get-Help .\install.ps1 -Detailed` lists the options.

## Load the palette

MuseScore keeps palettes in your workspace, so you add this one from inside MuseScore. You only do this once.

1. Open or create a score.
2. In the **Palettes** panel, right-click the name of the top palette and choose **Load palette…**
3. Open `Jianzipu notation.mpal` in `Documents\MuseScore4\Plugins\Guqin`.

<img src="images/load-palette.png" width="440" alt="The menu of a palette with Load palette highlighted">

The new palette appears above the one you clicked. Click its name to unfold it.

## Update

Close MuseScore, then run `Install.cmd` from the new version.

If the [changelog](../CHANGELOG.md) says that the palette changed, right-click **Jianzipu notation**, choose **Hide/Delete palette**, and [load it](#load-the-palette) again.

## Remove

1. In MuseScore, right-click **Jianzipu notation** and choose **Hide/Delete palette**. Then close MuseScore.
2. In the extracted folder, run:

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1 -Uninstall
```

The fonts stay, because scores with jianzipu need them. To remove them too, open **Settings > Personalization > Fonts** and uninstall *Jianzipu Kai*, *ShanZiJianZiPu* and *Noto Qin Jianzipu*.

## Troubleshooting

### The popup does not open

- Select one jianzipu character, not the note and not several things at once.
- Choose **Plugins > Composing/arranging tools > Jianzipu Notation**. This starts the popup until you close the window.
- The popup normally starts with every score. If you turned **Jianzipu Notation (automatic start)** off and on again under **Home > Plugins**, MuseScore no longer starts it by itself. Close MuseScore and run `Install.cmd` again.

### I see letters such as `\3g` instead of a character

MuseScore cannot find the font. Close MuseScore, run `Install.cmd` again, and reopen the score.

Anyone who opens your score needs the font too. A PDF or image exported from MuseScore looks right everywhere.

### The palette is missing

Palettes belong to a workspace. Check the workspace name at the bottom of the window, or [load the palette](#load-the-palette) again.

### The installer says MuseScore is open

Close every MuseScore window. If the message stays, end `MuseScore4.exe` in Task Manager after saving your work.

## macOS and Linux

These steps follow MuseScore's folder layout on each system, but nobody has tested them yet. Please [report](https://github.com/Brinsleym/jianzipu-musescore4-plugin/issues/new/choose) how it goes.

1. Close MuseScore.
2. Install `JianzipuKai.ttf` from `plugin/Guqin/fonts`. If you have scores made with version 1.1 or older, install the other two fonts as well.
3. Copy the folder `plugin/Guqin` into MuseScore's plugins folder, `~/Documents/MuseScore4/Plugins`.
4. Copy the folder `extension/jianzipu-autostart` into MuseScore's extensions folder:

   | System | Extensions folder |
   |---|---|
   | macOS | `~/Library/Application Support/MuseScore/MuseScore4/extensions` |
   | Linux | `~/.local/share/MuseScore/MuseScore4/extensions` |

5. Open `config.json` in the extensions folder and add these two entries to the list. If there is no such file, create it with exactly this content:

   ```json
   [
       {
           "uri": "musescore://extensions/v1/guqin/jianzipu-notation.qml",
           "actions": [{ "code": "main", "exec_point": "manually" }]
       },
       {
           "uri": "action://extensions/jianzipu-autostart",
           "actions": [{ "code": "main", "exec_point": "onpost_project_opened" }]
       }
   ]
   ```

6. Start MuseScore and [load the palette](#load-the-palette).

You can skip steps 4 and 5. Then turn on **Jianzipu Notation** under **Home > Plugins**, and start it from the **Plugins** menu in every window.
