# 参与开发

[English](CONTRIBUTING.md)

谢谢你来帮忙。会弹古琴的人来反馈问题，和贡献代码一样欢迎。

## 反馈问题和提建议

[提一个 issue](https://github.com/Brinsleym/jianzipu-musescore4-plugin/issues/new/choose)。如果是哪个减字写错了或者缺了，附上原谱的照片或扫描件会很有帮助。

## 目录

```text
plugin/Guqin/       插件、面板文件和字体
extension/          自动启动扩展
install.ps1         Windows 安装程序（由 Install.cmd 启动）
docs/               说明文档和图片
examples/           示例乐谱
tests/              减字、字体和安装程序的测试
tools/              生成面板、减字图片、减字一览和字体页插图的脚本
tools/font/         画字体的脚本
website/            展示网站，里面有单独的说明
```

各部分怎么配合，见[实现原理](docs/how-it-works.zh-CN.md)。

## 准备

需要 [Node.js](https://nodejs.org) 22.2 或更高版本。想试自己的改动，就关掉 MuseScore，运行 `install.ps1`，再打开 MuseScore。它只在启动时读取插件文件。

## 测试

```shell
node tests/test.js
node tools/build-palette.js --check
pip install -r tools/requirements.txt
python tests/test-font.py
```

在 Windows 上还要测试安装程序。它用的是临时文件夹，不会动你的 MuseScore：

```powershell
powershell -ExecutionPolicy Bypass -File tests\test-installer.ps1
```

弹窗只能在 MuseScore 里测试。提交 pull request 之前，请试一试添加、修改、撤销和删除减字。

## 修改减字、名称或解释

这些都在 `plugin/Guqin/jianzipu.js` 里，解释的中文在 `tools/zh-CN.json` 里。改完以后，重新生成用到它们的文件：

```shell
node tools/build-palette.js
python tools/build-images.py
```

生成的文件也要提交，过期的话 CI 会报错。

## 修改字体

怎么画、怎么检查，见[字体脚本说明](tools/font/README.zh-CN.md)。改完字体要运行 `python tools/build-images.py`，因为弹窗需要知道字体把每个部件画在哪里。[网站](website/README.zh-CN.md#改了东西以后)也有一个脚本要运行。

## 修改文档

每一页都有英文和中文两个版本，中文版的文件名以 `.zh-CN.md` 结尾。改了一个，请把另一个也改掉。减字一览是脚本生成的，见上面的“修改减字、名称或解释”。`docs/font.zh-CN.md` 里的图也由同一个脚本生成，文字是手写的。网站的文字在 `website/src/text` 里。

## 代码风格

- 弹窗要和 MuseScore 保持一致，用它自己的控件、间距和主题颜色。
- 不要让用户看到 `\3g` 这样的拼写。
- `JianzipuPopup.qml` 里不能出现“MuseScore”这个词，否则 MuseScore 会把这个文件当成另一个插件列出来。
- `install.ps1` 要能在 Windows PowerShell 5.1 里运行。

## 发布

1. 在 `plugin/Guqin/Jianzipu-Notation.qml` 和 `extension/jianzipu-autostart/manifest.json` 里改成新的版本号。
2. 把改动写进 `CHANGELOG.md` 和 `CHANGELOG.zh-CN.md`。如果需要重新加载面板，要写明。
3. 推送一个标签，比如 `v1.0.1`。GitHub Actions 会运行测试、打包 zip 并发布。

## 贡献内容的许可证

你贡献的内容会按本项目的 [GPL-3.0 许可证](LICENSE)发布。
