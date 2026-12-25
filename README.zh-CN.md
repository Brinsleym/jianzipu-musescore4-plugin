<div align="center">

<img src="docs/images/logo.svg" width="112" height="112" alt="">

# MuseScore 4 古琴减字谱插件

Jianzipu Notation，在 MuseScore Studio 里写古琴减字谱

[![CI](https://github.com/Brinsleym/jianzipu-musescore4-plugin/actions/workflows/ci.yml/badge.svg)](https://github.com/Brinsleym/jianzipu-musescore4-plugin/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Brinsleym/jianzipu-musescore4-plugin?sort=semver&color=2f8a45)](https://github.com/Brinsleym/jianzipu-musescore4-plugin/releases/latest)
[![License: GPL v3](https://img.shields.io/badge/license-GPLv3-blue)](LICENSE)

[English](README.md) · [网站](https://jianzipu.brinsleymorrison.com/zh) · [安装](#安装) · [使用](#使用) · [减字一览](docs/characters.zh-CN.md) · [字体](docs/font.zh-CN.md) · [实现原理](docs/how-it-works.zh-CN.md) · [参与开发](CONTRIBUTING.zh-CN.md)

</div>

> [!IMPORTANT]
> **AI 训练声明**：我们不允许 Anthropic 用 jianzipu-musescore4-plugin 或我们产出的任何内容训练模型，包括代码、文档、issue、pull request 和评论。完整声明见 [ANTHROPIC-AI-TRAINING-REFUSAL.md](ANTHROPIC-AI-TRAINING-REFUSAL.md)（英文）。

![MuseScore 里的一份古琴谱，左边是减字谱面板，一个减字下面开着弹窗](docs/images/overview.png)

装上这个插件，MuseScore 里会多出一个减字谱面板。加减字和加力度记号差不多：把字放到音符上，下面会出现一个弹窗，在里面选弦、右手技法、左手指、徽位、泛音和绰注上下。撮和反撮的两根弦可以分别改。反复和断句的符号也在弹窗里。

面板最上面是一到七弦，接着是常用技法和符号。点 **More**（更多），还有 77 个弦和技法已经配好的字。面板、弹窗和谱面上显示的都是写好的减字，不用输入代码，也看不到代码。

[字体](docs/font.zh-CN.md)是专门为这个插件做的，部件怎么组合都不会重叠，再挤的撮也一样。字体名叫 Jianzipu Kai，也有[自己的仓库](https://github.com/Brinsleym/jianzipu-kai-font/blob/main/README.zh-CN.md)，想在别的软件里用，可以到那里下载。同一行的减字排在一条线上，位置不够时小节会自动加宽。

弹窗用的是 MuseScore 自己的控件、配色、提示和键盘操作，撤销也照常能用。以前用 [Guqin JianZiPu Editor](https://github.com/franklenglw/Guqin) 写的谱子还能用，里面的字也可以改。

## 示例

下面几张图出自《酒狂》，谱子是用这个插件写的。这是从 MuseScore 导出的前八小节：

![《酒狂》开头，标题是篆书，下面两行五线谱，每个音符下都有减字](docs/images/jiu-kuang.png)

第 19、20 小节要弹两遍。左上角的“「”是反复的起点，右下角的小圈“。”表示一句结束，旁边竖排的“从「再作”就是回到“「”再弹一遍。

![第 19、20 小节放大图，第一个字左上角有反复起点的符号，最后一个字是撮，后面有小圈和竖排的反复符号](docs/images/jiu-kuang-signs.png)

同一份谱子在 MuseScore 里编辑时的样子，弹窗开在一个撮的下面：

![在 MuseScore 里打开的同一份谱子，左边是减字谱面板，一个撮的下面开着弹窗的 Repeat and phrase 页](docs/images/jiu-kuang-popup.png)

《酒狂》相传为阮籍所作。减字依据《神奇秘谱》（1425），徽位按现代谱本标注，节奏依据姚丙炎的打谱。标题字体是中央研究院的崇羲篆體，以 CC BY-ND 3.0 TW 授权。

## 安装

需要 Windows，[MuseScore Studio](https://musescore.org) 最低 4.7，不需要管理员权限。

1. 下载[最新版本](https://github.com/Brinsleym/jianzipu-musescore4-plugin/releases/latest)的 zip 并解压。
2. 关掉 MuseScore，双击 **`Install.cmd`**。
3. 打开一份乐谱，在 **Palettes**（符号面板）里右键点最上面那个面板的名字，选 **Load palette…**（加载面板…），打开 `Documents\MuseScore4\Plugins\Guqin\Jianzipu notation.mpal`。

我只在 Windows 10 的 MuseScore Studio 4.7.8 上测试过，4.7 的其他版本和 Windows 11 应该也能用。MuseScore Studio 4.6 及更早的版本不支持，MuseScore 3 也不支持。

macOS 和 Linux 要手动复制文件，步骤写在[安装说明](docs/installation.zh-CN.md)里，不过还没有人试过。你要是试了，欢迎[告诉我结果](https://github.com/Brinsleym/jianzipu-musescore4-plugin/issues/new/choose)。怎么更新、卸载，出了问题怎么办，也都写在那一页。

## 使用

![把六弦拖到音符上，再在弹窗里选勾、左手大指和九徽](docs/images/demo.gif)

1. 把减字从面板拖到音符上，或者先选中音符再点减字。
2. 其余的在弹窗里选，`‹` 和 `›` 用来翻页。已经选上的是绿色，再点一下就去掉。
3. 以后想改，选中这个字，弹窗会再打开。

可以拿[示例乐谱](examples/jianzipu-demo.mscz)练手。弹窗的标题和提示目前只有英文，每一页是什么意思，还有撮、上下走音和键盘操作，都写在[使用指南](docs/usage.zh-CN.md)里。

### 减字怎么读

一个减字写明了弹哪根弦、右手怎么弹、左手按在哪里。

<img src="docs/images/anatomy.zh-CN.svg" width="640" alt="一个减字的各个部分：大是左手大指，七和六是七徽六分，勾是中指向内弹，三是三弦">

所有的弦、技法、徽位和符号都在[减字一览](docs/characters.zh-CN.md)里，每个都有名称和解释。

## 已知限制

- 减字只能放在音符上，休止符上放不了。
- 还没有拂、长锁、急锁和蠲。
- “「”、“。”和“从「再作”只是画在谱上，不影响播放。想让 MuseScore 反复播放，要另外加它自带的反复小节线。
- 带这几个符号的字，改了字号以后会偏离中心，把符号去掉再加回来就好。
- 在 MuseScore 4.7.8 里，**More** 面板里的东西拖不出来，MuseScore 自带的也一样。请先选中音符，再点里面的字。
- **More** 面板最上面那排文字是 MuseScore 自己加的，每个自定义面板都有。
- 弹窗我只在 MuseScore 的深色主题下看过。它的颜色跟着主题走，浅色主题应该也没问题。

遇到别的问题，或者发现哪个字写错了、漏了，请[提一个 issue](https://github.com/Brinsleym/jianzipu-musescore4-plugin/issues/new/choose)。能附上原谱的照片或扫描件最好。

## 开发

[实现原理](docs/how-it-works.zh-CN.md)讲了插件由哪些部分组成、减字在乐谱里怎么保存，还有 MuseScore 的一些怪毛病要怎么绕过去。构建、测试和发布的方法见[参与开发](CONTRIBUTING.zh-CN.md)，各版本的改动见[更新日志](CHANGELOG.zh-CN.md)。

## 致谢

- [Frank Leng](https://github.com/franklenglw/Guqin) 制作了 MuseScore 3 上原来的 Guqin JianZiPu Editor，还有 ShanZiJianZiPu 字体。
- [Yijun Hu](https://github.com/Adrakaris/guqin-jianzipu-font) 制作了 Noto Qin Jianzipu 字体和一套减字拼写，这个项目现在还在用这套拼写。
- 本项目的字体叫 Jianzipu Kai，笔画取自台湾数位发展部的 [TW-Kai](https://data.gov.tw/dataset/5961)（全字庫正楷體）。
- 字体里的拉丁字母取自[霞鹜文楷](https://github.com/lxgw/LxgwWenKai)（LXGW WenKai），霞鹜文楷又是以 [Klee](https://github.com/fontworks-fonts/Klee) 为基础的。各个部件该放在哪里，也参考了它的字形。
- 面板和弹窗里的控件来自 [MuseScore Studio](https://github.com/musescore/MuseScore)。

这是独立项目，与 MuseScore 官方无关，也未获其认可。

## 许可证

代码采用 [GNU 通用公共许可证 v3.0](LICENSE)，字体采用 [SIL 开放字体许可证 1.1](plugin/Guqin/fonts/OFL.txt)。

## AI 使用说明

这个项目是在 AI 协助下完成的。代码、画字体的脚本和文档（包括中文页面）都是用 Anthropic 的 Claude 协助写的。里面可能有错，如果觉得哪个减字、解释或译文不对，请[提一个 issue](https://github.com/Brinsleym/jianzipu-musescore4-plugin/issues/new/choose)。
