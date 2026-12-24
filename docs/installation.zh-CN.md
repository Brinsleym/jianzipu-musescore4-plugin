# 安装说明

[English](installation.md)

- [Windows](#windows)
- [加载面板](#加载面板)
- [更新](#更新)
- [卸载](#卸载)
- [常见问题](#常见问题)
- [macOS 和 Linux](#macos-和-linux)

MuseScore 的菜单先写英文，括号里是中文，可能和你界面上的译名稍有出入。

## Windows

需要 [MuseScore Studio](https://musescore.org) 4.7，安装插件之前至少打开过一次。

1. 从[最新版本](https://github.com/Brinsleym/jianzipu-musescore4-plugin/releases/latest)下载 `jianzipu-notation-….zip`。
2. 右键点这个 zip，选**全部解压缩…**，然后打开解压出来的文件夹。
3. 保存乐谱，关掉所有 MuseScore 窗口。
4. 双击 **`Install.cmd`**。Windows 可能会问要不要运行从网上下载的文件。它只是启动 [`install.ps1`](../install.ps1)，不放心可以先打开看看。
5. [加载面板](#加载面板)。

### 安装程序做了什么

| 步骤 | 位置 |
|---|---|
| 复制插件和面板文件 | `Documents\MuseScore4\Plugins\Guqin` |
| 复制自动启动扩展 | `%LOCALAPPDATA%\MuseScore\MuseScore4\extensions\jianzipu-autostart` |
| 启用这两样，原来的设置另存为 `config.json.bak` | `%LOCALAPPDATA%\MuseScore\MuseScore4\extensions\config.json` |
| 给当前用户安装古琴字体，已经装过的跳过 | `%LOCALAPPDATA%\Microsoft\Windows\Fonts` |

安装不需要管理员权限，也不会改动别的东西。如果你在 MuseScore 里换过插件文件夹，它会装到你选的那个文件夹。

也可以在解压出来的文件夹里用 PowerShell 运行：

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1
```

`Get-Help .\install.ps1 -Detailed` 会列出所有选项。

## 加载面板

MuseScore 把面板存在工作区里，所以要在 MuseScore 里面加，加一次就够了。

1. 打开或新建一份乐谱。
2. 在 **Palettes**（符号面板）里右键点最上面那个面板的名字，选 **Load palette…**（加载面板…）。
3. 打开 `Documents\MuseScore4\Plugins\Guqin` 里的 `Jianzipu notation.mpal`。

<img src="images/load-palette.png" width="440" alt="面板的右键菜单，选中了 Load palette">

新面板会出现在你点的那个面板上面，点它的名字就能展开。

## 更新

关掉 MuseScore，运行新版本里的 `Install.cmd`。

如果[更新日志](../CHANGELOG.zh-CN.md)说面板有变化，就右键点 **Jianzipu notation**，选 **Hide/Delete palette**（隐藏/删除面板），再重新[加载](#加载面板)一次。

## 卸载

1. 在 MuseScore 里右键点 **Jianzipu notation**，选 **Hide/Delete palette**（隐藏/删除面板），然后关掉 MuseScore。
2. 在解压出来的文件夹里运行：

```powershell
powershell -ExecutionPolicy Bypass -File .\install.ps1 -Uninstall
```

字体会留下来，因为写了减字的乐谱还要用。想连字体一起删，就打开**设置 > 个性化 > 字体**，卸载 *Jianzipu Kai*、*ShanZiJianZiPu* 和 *Noto Qin Jianzipu*。

## 常见问题

### 弹窗不出来

- 只选一个减字。选的是音符，或者一次选了好几样东西，弹窗都不会出来。
- 在 **Plugins**（插件）菜单的 **Composing/arranging tools** 里点 **Jianzipu Notation**。这样弹窗会一直可用，直到你关掉这个窗口。
- 正常情况下，打开乐谱时弹窗会自动启动。如果你在 **Home > Plugins**（主页 > 插件）里把 **Jianzipu Notation (automatic start)** 关掉又打开过，MuseScore 就不会再自动启动它了。关掉 MuseScore，重新运行一次 `Install.cmd` 就好。

### 看到的是 `\3g` 这样的字母，不是减字

MuseScore 找不到字体。关掉 MuseScore，重新运行 `Install.cmd`，再打开乐谱。

别人打开你的乐谱也要装这个字体。从 MuseScore 导出的 PDF 和图片在哪里看都正常。

### 面板不见了

面板是跟着工作区走的。看看窗口底部的工作区名称对不对，或者重新[加载面板](#加载面板)。

### 安装程序说 MuseScore 还开着

关掉所有 MuseScore 窗口。要是还有这个提示，先保存好乐谱，再到任务管理器里结束 `MuseScore4.exe`。

## macOS 和 Linux

下面的步骤是按 MuseScore 在各系统上的文件夹位置写的，还没有人试过。试过以后请[告诉我结果](https://github.com/Brinsleym/jianzipu-musescore4-plugin/issues/new/choose)。

1. 关掉 MuseScore。
2. 安装 `plugin/Guqin/fonts` 里的 `JianzipuKai.ttf`。如果有用 1.1 或更早版本写的乐谱，另外两个字体也要装。
3. 把 `plugin/Guqin` 文件夹复制到 MuseScore 的插件文件夹 `~/Documents/MuseScore4/Plugins`。
4. 把 `extension/jianzipu-autostart` 文件夹复制到 MuseScore 的扩展文件夹：

   | 系统 | 扩展文件夹 |
   |---|---|
   | macOS | `~/Library/Application Support/MuseScore/MuseScore4/extensions` |
   | Linux | `~/.local/share/MuseScore/MuseScore4/extensions` |

5. 打开扩展文件夹里的 `config.json`，把下面两项加到列表里。没有这个文件就新建一个，内容照抄：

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

6. 启动 MuseScore，[加载面板](#加载面板)。

第 4、5 步可以跳过。那样的话，要在 **Home > Plugins**（主页 > 插件）里启用 **Jianzipu Notation**，而且每开一个窗口都要从 **Plugins**（插件）菜单启动一次。
