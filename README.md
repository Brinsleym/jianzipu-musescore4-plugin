<div align="center">

<img src="docs/images/logo.svg" width="112" height="112" alt="">

# Jianzipu Notation for MuseScore 4

**Write guqin tablature (古琴减字谱) in MuseScore Studio the way you write dynamics: drag a character from a palette, then finish it in a popup.**

[![CI](https://github.com/Brinsleym/jianzipu-musescore4-plugin/actions/workflows/ci.yml/badge.svg)](https://github.com/Brinsleym/jianzipu-musescore4-plugin/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Brinsleym/jianzipu-musescore4-plugin?sort=semver&color=2f8a45)](https://github.com/Brinsleym/jianzipu-musescore4-plugin/releases/latest)
[![MuseScore Studio 4.7](https://img.shields.io/badge/MuseScore%20Studio-4.7-1a6fd4)](https://musescore.org)
[![Windows](https://img.shields.io/badge/installer-Windows-555)](docs/installation.md)
[![License: GPL v3](https://img.shields.io/badge/license-GPLv3-blue)](LICENSE)

[Install](#install) · [Use](#use) · [Character reference](docs/characters.md) · [How it works](docs/how-it-works.md) · [Contribute](CONTRIBUTING.md)

</div>

![A guqin score in MuseScore with the Jianzipu notation palette on the left and the popup open under a character](docs/images/overview.png)

## Demo

*Jiu Kuang* (酒狂, "Wine Mad"), written with this plugin.

![The opening of Jiu Kuang: the title in seal script, then two systems of staff notation with a jianzipu character under every note](docs/images/jiu-kuang.png)

*The first eight bars, exported from MuseScore.*

![Bars 19 and 20 up close: a corner sign before the first character, a small circle and a stacked repeat sign after the last one, a pinch](docs/images/jiu-kuang-signs.png)

*A repeated passage: 「 where it begins, 。 where the phrase ends, and 从「再作 to repeat from 「.*

![The same score open in MuseScore, with the Jianzipu notation palette on the left and the popup's Repeat and phrase page under a pinch](docs/images/jiu-kuang-popup.png)

*The same score in MuseScore, with the popup open under a pinch.*

Music attributed to Ruan Ji (阮籍). Characters after 《神奇秘谱》 (*Shenqi Mipu*, 1425), with hui positions as in modern editions. Rhythm after Yao Bingyan's (姚丙炎) version. Title font: 崇羲篆體 (Chong Xi Small Seal) by Academia Sinica, CC BY-ND 3.0 TW.

## Features

- **A real MuseScore palette.** Strings 一 to 七 come first, then the common techniques and signs. 77 ready-made string and technique characters wait under **More**.
- **A popup like the one for dynamics.** It opens under the selected character and offers technique, left-hand finger, hui position, tone, slide and string, for both strings of a pinch, and signs for repeats and phrases.
- **Characters like in print.** The font is made for this plugin and modelled on professionally printed guqin scores. No combination overlaps, not even crowded pinches.
- **Tidy lines.** All characters of a system stand on one line, and bars widen when they need more room.
- **What you see is what you get.** The palette, the popup and the page all show the finished characters. You never type or read codes.
- **At home in MuseScore.** It uses MuseScore's own controls, colours, tooltips and keyboard navigation, and undo works as usual.
- **Keeps older scores working.** Characters made with the [Guqin JianZiPu Editor](https://github.com/franklenglw/Guqin) can be edited too.

## Install

You need Windows and MuseScore Studio 4.7. No administrator rights are needed.

1. Download the zip from the [latest release](https://github.com/Brinsleym/jianzipu-musescore4-plugin/releases/latest) and extract it.
2. Close MuseScore, then double-click **`Install.cmd`**.
3. Open a score in MuseScore. In the **Palettes** panel, right-click the name of the top palette, choose **Load palette…**, and open `Documents\MuseScore4\Plugins\Guqin\Jianzipu notation.mpal`.

The [installation guide](docs/installation.md) covers updating, removing, troubleshooting, and manual steps for macOS and Linux.

## Use

![Dragging string 6 onto a note, then choosing gou, the left thumb and hui 9 in the popup](docs/images/demo.gif)

1. **Drag** a character from the palette onto a note. You can also select a note and click the character.
2. **Choose** the rest in the popup. The arrows `‹` `›` move between its pages, and green marks what is already chosen. Click a green choice again to remove it.
3. **Change** it later by selecting the character: the popup comes back.

Try it with the [demo score](examples/jianzipu-demo.mscz), or read the [user guide](docs/usage.md).

### Reading a character

One character tells the player which string to pluck, how, and where the left hand stops it.

<img src="docs/images/anatomy.svg" width="640" alt="The parts of one character: da is the left thumb, qi and liu are hui 7 and 6 tenths, gou is the middle finger pulling inward, san is string 3">

The [character reference](docs/characters.md) shows every character with its name and meaning.

## Documentation

| Page | What it covers |
|---|---|
| [Installation](docs/installation.md) | Installing, updating, removing, troubleshooting |
| [User guide](docs/usage.md) | The palette, the popup, pinches, slides, keyboard |
| [Character reference](docs/characters.md) | All strings, techniques, positions and signs |
| [How it works](docs/how-it-works.md) | The parts, how characters are stored, MuseScore's quirks |
| [Contributing](CONTRIBUTING.md) | Reporting problems, building, testing, releasing |
| [Changelog](CHANGELOG.md) | What changed in each version |

## Compatibility

| | Status |
|---|---|
| MuseScore Studio 4.7.8 on Windows 10 | Tested |
| Other 4.7 versions, Windows 11 | Should work, not tested |
| macOS and Linux | Manual installation, not tested |
| MuseScore Studio 4.6 and earlier, MuseScore 3 | Not supported |

**Known limits**

- Characters go on notes, not on rests.
- 拂, 长锁, 急锁 and 蠲 are not included yet.
- The signs 「, 。 and 从「再作 are only drawn. For playback, add MuseScore's own repeat barlines.
- If you change the font size of a character with such signs, take the signs off and put them back to centre it again.
- Dragging out of the **More** panel does nothing in MuseScore 4.7.8, even for MuseScore's own items. Select a note and click the character there instead.
- MuseScore shows a row of its own text items at the top of **More** for every custom palette.
- The popup has been checked with MuseScore's dark theme only. It takes its colours from the theme, so the light one should work too.

Found something else? [Open an issue](https://github.com/Brinsleym/jianzipu-musescore4-plugin/issues/new/choose).

## Credits

- [Frank Leng](https://github.com/franklenglw/Guqin) made the original Guqin JianZiPu Editor for MuseScore 3 and the ShanZiJianZiPu font.
- [Yijun Hu](https://github.com/Adrakaris/guqin-jianzipu-font) made the Noto Qin Jianzipu font and the spellings that this project still uses.
- [TW-Kai](https://data.gov.tw/dataset/5961) (全字庫正楷體) by Taiwan's Ministry of Digital Affairs provides the brush strokes that the characters of this project's font, Jianzipu Kai, are drawn from.
- [LXGW WenKai](https://github.com/lxgw/LxgwWenKai), based on [Klee](https://github.com/fontworks-fonts/Klee), provides that font's Latin letters. Its shapes were also used to work out where each part goes.
- [MuseScore Studio](https://github.com/musescore/MuseScore) provides the palette and the controls used in the popup.

This is an independent project. It is not affiliated with or endorsed by MuseScore.

## License

The code is licensed under the [GNU General Public License v3.0](LICENSE). The fonts are licensed separately under the [SIL Open Font License 1.1](plugin/Guqin/fonts/OFL.txt).
