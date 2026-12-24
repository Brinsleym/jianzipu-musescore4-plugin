<div align="center">

<img src="docs/images/logo.svg" width="112" height="112" alt="">

# Jianzipu Notation for MuseScore 4

**Write guqin tablature / Jianzipu (古琴减字谱) in MuseScore Studio.**

[![CI](https://github.com/Brinsleym/jianzipu-musescore4-plugin/actions/workflows/ci.yml/badge.svg)](https://github.com/Brinsleym/jianzipu-musescore4-plugin/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Brinsleym/jianzipu-musescore4-plugin?sort=semver&color=2f8a45)](https://github.com/Brinsleym/jianzipu-musescore4-plugin/releases/latest)
[![License: GPL v3](https://img.shields.io/badge/license-GPLv3-blue)](LICENSE)

[中文](README.zh-CN.md) · [Install](#install) · [Use](#use) · [Character reference](docs/characters.md) · [How it works](docs/how-it-works.md) · [Contribute](CONTRIBUTING.md)

</div>

![A guqin score in MuseScore with the Jianzipu notation palette on the left and the popup open under a character](docs/images/overview.png)

This plugin gives MuseScore a palette of jianzipu characters. You put one on a note the way you would add a dynamic, and a popup opens under it where you set the string, technique, left-hand finger, hui position, tone and slide. If it's a pinch, you can do that for both strings. The popup also has the signs for repeats and phrases.

Strings 一 to 七 are at the top of the palette, followed by the common techniques and signs. Click **More** and you get another 77 characters with the string and technique already combined. You never have to type a code or read one, since the palette and the popup show the same finished characters as the page.

The font was made for this plugin and is modelled on professionally printed guqin scores. Whatever you combine, the parts of a character don't overlap, and that goes for crowded pinches too. MuseScore keeps the characters of a system on one line and widens a bar when they need more room.

The popup uses MuseScore's own controls, colours, tooltips and keyboard navigation, and undo works as usual. Scores made with the older [Guqin JianZiPu Editor](https://github.com/franklenglw/Guqin) still work, and you can edit the characters in them.

## Demo

These pictures are from *Jiu Kuang* (酒狂, "Wine Mad"), written with the plugin. The first eight bars, exported from MuseScore:

![The opening of Jiu Kuang with its title in seal script and two systems of staff notation, with a jianzipu character under every note](docs/images/jiu-kuang.png)

Bars 19 and 20 are played twice. The passage starts at the 「, the phrase ends at the 。, and 从「再作 means repeat from the 「.

![Bars 19 and 20 up close, with a corner sign before the first character and a small circle and a stacked repeat sign after the last one, which is a pinch](docs/images/jiu-kuang-signs.png)

The same score while it's being edited, with the popup open under a pinch:

![The same score open in MuseScore, with the Jianzipu notation palette on the left and the popup's Repeat and phrase page under a pinch](docs/images/jiu-kuang-popup.png)

- **A MuseScore palette.** Strings 一 to 七 are on the first row, with common techniques and signs following. 77 ready-made string and technique characters are also present, under **More**.
- **A popup similar to the one for dynamics.** Opens under the selected character and offers technique, left-hand finger, hui position, tone, slide and string, for both strings of a pinch, and signs for repeats and phrases.
- **Characters like in print.** The font is custom made for this plugin. No character overlaps or messy typesetting.
- **Tidy lines.** All characters of a system stand on one line, and bars widen when more room is needed.
- **What you see is what you get.** The palette, the popup and the page all show the finished characters. You never type or read codes.
- **At home in MuseScore.** It uses MuseScore's own controls, colours, tooltips and keyboard navigation, and undo works as usual.
- **Keeps older scores working.** Characters made with the [Guqin JianZiPu Editor](https://github.com/franklenglw/Guqin) can be edited too.

## Install

You need Windows and a minimum of MuseScore Studio 4.7. No administrator rights are needed.

1. Download the zip from the [latest release](https://github.com/Brinsleym/jianzipu-musescore4-plugin/releases/latest) and extract it.
2. Close MuseScore and double-click **`Install.cmd`**.
3. Open a score. In the **Palettes** panel, right-click the name of the top palette, choose **Load palette…** and open `Documents\MuseScore4\Plugins\Guqin\Jianzipu notation.mpal`.

I've only tested it with MuseScore Studio 4.7.8 on Windows 10. Other 4.7 versions and Windows 11 should work. MuseScore Studio 4.6 and earlier aren't supported, and neither is MuseScore 3.

On macOS and Linux you have to copy the files by hand. The steps are in the [installation guide](docs/installation.md), but nobody has tested them yet, so please [report](https://github.com/Brinsleym/jianzipu-musescore4-plugin/issues/new/choose) how it goes if you try. The same guide explains how to update or remove the plugin and what to do when something doesn't work.

## Use

![Dragging string 6 onto a note, then choosing gou, the left thumb and hui 9 in the popup](docs/images/demo.gif)

1. Drag a character from the palette onto a note. Selecting the note and clicking the character does the same.
2. Choose the rest in the popup. `‹` and `›` turn its pages. Anything the character already has is green, and clicking it again takes it off.
3. To change a character later, select it and the popup opens again.

There's a [demo score](examples/jianzipu-demo.mscz) to try this on. Pinches, slides and keyboard use are explained in the [user guide](docs/usage.md).

### Reading a character

Each character tells the player which string to pluck and how, and where the left hand stops it.

<img src="docs/images/anatomy.svg" width="640" alt="The parts of one character: da is the left thumb, qi and liu are hui 7 and 6 tenths, gou is the middle finger pulling inward, san is string 3">

The [character reference](docs/characters.md) lists every string, technique, position and sign with its name and meaning.

## Known limits

- Characters only go on notes. You can't put one on a rest.
- 拂, 长锁, 急锁 and 蠲 aren't included yet.
- 「, 。 and 从「再作 are only drawn. MuseScore won't play the repeat unless you add its own repeat barlines as well.
- Changing the font size of a character with one of those signs moves it off centre. Take the signs off and put them back to centre it again.
- In MuseScore 4.7.8 you can't drag anything out of the **More** panel, not even MuseScore's own items. Select a note and click the character there.
- The row of text items at the top of **More** is MuseScore's. It appears in every custom palette.
- I've only checked the popup with MuseScore's dark theme. It takes its colours from the theme, so the light one should work too.

If you run into anything else, or a character is wrong or missing, please [open an issue](https://github.com/Brinsleym/jianzipu-musescore4-plugin/issues/new/choose). A photo or scan of the printed notation helps a lot.

## Development

[How it works](docs/how-it-works.md) describes the parts of the plugin, how characters are stored in a score, and the MuseScore quirks it has to work around. Building, testing and releasing are covered in [CONTRIBUTING.md](CONTRIBUTING.md), and changes are listed in the [changelog](CHANGELOG.md).

## Credits

- [Frank Leng](https://github.com/franklenglw/Guqin) made the original Guqin JianZiPu Editor for MuseScore 3 and the ShanZiJianZiPu font.
- [Yijun Hu](https://github.com/Adrakaris/guqin-jianzipu-font) made the Noto Qin Jianzipu font and the spellings that this project still uses.
- The brush strokes in Jianzipu Kai, this project's font, are from [TW-Kai](https://data.gov.tw/dataset/5961) (全字庫正楷體) by Taiwan's Ministry of Digital Affairs.
- Its Latin letters are from [LXGW WenKai](https://github.com/lxgw/LxgwWenKai), which is based on [Klee](https://github.com/fontworks-fonts/Klee). LXGW WenKai's shapes were also used to work out where each part goes.
- The palette and the popup's controls are part of [MuseScore Studio](https://github.com/musescore/MuseScore).

This is an independent project, not affiliated with or endorsed by MuseScore.

## License

The code is licensed under the [GNU General Public License v3.0](LICENSE) and the fonts under the [SIL Open Font License 1.1](plugin/Guqin/fonts/OFL.txt).
