<div align="center">

<img src="docs/images/logo.svg" width="112" height="112" alt="">

# Jianzipu Notation for MuseScore 4

**Write guqin tablature (古琴减字谱) in MuseScore Studio much like you'd write dynamics: drag a character in from a palette, then fill in the rest in a popup.**

[![CI](https://github.com/Brinsleym/jianzipu-musescore4-plugin/actions/workflows/ci.yml/badge.svg)](https://github.com/Brinsleym/jianzipu-musescore4-plugin/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Brinsleym/jianzipu-musescore4-plugin?sort=semver&color=2f8a45)](https://github.com/Brinsleym/jianzipu-musescore4-plugin/releases/latest)
[![MuseScore Studio 4.7](https://img.shields.io/badge/MuseScore%20Studio-4.7-1a6fd4)](https://musescore.org)
[![Windows](https://img.shields.io/badge/installer-Windows-555)](docs/installation.md)
[![License: GPL v3](https://img.shields.io/badge/license-GPLv3-blue)](LICENSE)

[Install](#install) · [Use](#use) · [Character reference](docs/characters.md) · [How it works](docs/how-it-works.md) · [Contribute](CONTRIBUTING.md)

</div>

![A guqin score in MuseScore with the Jianzipu notation palette on the left and the popup open under a character](docs/images/overview.png)

## Demo

This is *Jiu Kuang* (酒狂, "Wine Mad"), written out with the plugin.

![The opening of Jiu Kuang: the title in seal script, then two systems of staff notation with a jianzipu character under every note](docs/images/jiu-kuang.png)

*The first eight bars, exported from MuseScore.*

![Bars 19 and 20 up close: a corner sign before the first character, a small circle and a stacked repeat sign after the last one, a pinch](docs/images/jiu-kuang-signs.png)

*A repeated passage: 「 marks where it begins, 。 marks where the phrase ends, and 从「再作 tells you to repeat from 「.*

![The same score open in MuseScore, with the Jianzipu notation palette on the left and the popup's Repeat and phrase page under a pinch](docs/images/jiu-kuang-popup.png)

*And here's the score in MuseScore, with the popup open under a pinch.*

The music is attributed to Ruan Ji (阮籍). The characters follow 《神奇秘谱》 (*Shenqi Mipu*, 1425), with hui positions as in modern editions, and the rhythm follows Yao Bingyan's (姚丙炎) version. The title font is 崇羲篆體 (Chong Xi Small Seal) by Academia Sinica, CC BY-ND 3.0 TW.

## Features

- You get a real MuseScore palette, with strings 一 to 七 first, then the common techniques and signs. Another 77 ready-made string and technique characters are waiting under **More**.
- When you select a character, a popup opens under it, like the one for dynamics. That's where you pick the technique, left-hand finger, hui position, tone, slide and string (for both strings, if it's a pinch), and add signs for repeats and phrases.
- The characters look like they do in print. Their font was made for this plugin and modelled on professionally printed guqin scores, and no combination overlaps, even in a crowded pinch.
- All the characters in a system sit on one line, and bars widen when they need more room.
- You never have to type or read codes. The palette, the popup and the page all show the finished characters.
- It feels at home in MuseScore, because the controls, colours, tooltips and keyboard navigation are MuseScore's own. Undo works as usual.
- Your older scores keep working. You can edit characters made with the [Guqin JianZiPu Editor](https://github.com/franklenglw/Guqin) too.

## Install

You'll need Windows and MuseScore Studio 4.7, but no administrator rights.

1. Download the zip from the [latest release](https://github.com/Brinsleym/jianzipu-musescore4-plugin/releases/latest) and extract it.
2. Close MuseScore, then double-click **`Install.cmd`**.
3. Open a score in MuseScore. In the **Palettes** panel, right-click the name of the top palette, choose **Load palette…**, and open `Documents\MuseScore4\Plugins\Guqin\Jianzipu notation.mpal`.

If you're on macOS or Linux, the [installation guide](docs/installation.md) has the manual steps. It also covers updating, removing and troubleshooting.

## Use

![Dragging string 6 onto a note, then choosing gou, the left thumb and hui 9 in the popup](docs/images/demo.gif)

1. Drag a character from the palette onto a note, or select the note and click the character.
2. Pick the rest in the popup. The arrows `‹` `›` move between its pages, and anything you've already chosen is green. Click a green choice again to remove it.
3. If you want to change something later, select the character and the popup comes back.

You can try this out on the [demo score](examples/jianzipu-demo.mscz). The [user guide](docs/usage.md) goes into more detail.

### Reading a character

A single character tells the player which string to pluck, how to pluck it, and where the left hand stops it.

<img src="docs/images/anatomy.svg" width="640" alt="The parts of one character: da is the left thumb, qi and liu are hui 7 and 6 tenths, gou is the middle finger pulling inward, san is string 3">

The [character reference](docs/characters.md) shows every character, along with its name and meaning.

## Documentation

| Page | What it covers |
|---|---|
| [Installation](docs/installation.md) | How to install, update, remove and troubleshoot the plugin |
| [User guide](docs/usage.md) | Working with the palette, the popup, pinches, slides and the keyboard |
| [Character reference](docs/characters.md) | Every string, technique, position and sign |
| [How it works](docs/how-it-works.md) | What the parts are, how characters are stored, and MuseScore's quirks |
| [Contributing](CONTRIBUTING.md) | How to report problems, build, test and release |
| [Changelog](CHANGELOG.md) | What changed in each version |

## Compatibility

| | Status |
|---|---|
| MuseScore Studio 4.7.8 on Windows 10 | Tested |
| Other 4.7 versions, Windows 11 | Should work, but not tested |
| macOS and Linux | Has to be installed by hand, not tested |
| MuseScore Studio 4.6 and earlier, MuseScore 3 | Not supported |

There are a few known limits:

- You can put characters on notes, but not on rests.
- 拂, 长锁, 急锁 and 蠲 aren't included yet.
- The signs 「, 。 and 从「再作 are only drawn, so they don't change playback. To hear the repeat, add MuseScore's own repeat barlines.
- If you change the font size of a character with these signs, it won't be centred any more. Take the signs off and put them back to fix that.
- Dragging out of the **More** panel does nothing in MuseScore 4.7.8, even with MuseScore's own items. Select a note and click the character there instead.
- MuseScore shows a row of its own text items at the top of **More**. It does this for every custom palette.
- The popup has only been checked with MuseScore's dark theme. It takes its colours from the theme, so the light one should work too.

Found something else? [Open an issue](https://github.com/Brinsleym/jianzipu-musescore4-plugin/issues/new/choose).

## Credits

- [Frank Leng](https://github.com/franklenglw/Guqin) made the original Guqin JianZiPu Editor for MuseScore 3 and the ShanZiJianZiPu font.
- [Yijun Hu](https://github.com/Adrakaris/guqin-jianzipu-font) made the Noto Qin Jianzipu font, and the spellings this project still uses.
- The characters in this project's own font, Jianzipu Kai, are drawn from the brush strokes of [TW-Kai](https://data.gov.tw/dataset/5961) (全字庫正楷體) by Taiwan's Ministry of Digital Affairs.
- The font's Latin letters come from [LXGW WenKai](https://github.com/lxgw/LxgwWenKai), which is based on [Klee](https://github.com/fontworks-fonts/Klee). The shapes in LXGW WenKai also helped to work out where each part of a character goes.
- The palette and the controls in the popup come from [MuseScore Studio](https://github.com/musescore/MuseScore).

This is an independent project. It isn't affiliated with or endorsed by MuseScore.

## License

The code is licensed under the [GNU General Public License v3.0](LICENSE). The fonts have their own license, the [SIL Open Font License 1.1](plugin/Guqin/fonts/OFL.txt).
