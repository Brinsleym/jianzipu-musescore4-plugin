# How it works

[中文](how-it-works.zh-CN.md)

Four parts work together.

| Part | Files | Job |
|---|---|---|
| Palette | [`Jianzipu notation.mpal`](../plugin/Guqin) | A normal MuseScore palette. Each cell is a lyric in the guqin font |
| Font | [`JianzipuKai.ttf`](../plugin/Guqin/fonts), [`tools/font`](../tools/font) | Draws the characters |
| Popup | [`Jianzipu-Notation.qml`](../plugin/Guqin/Jianzipu-Notation.qml), [`JianzipuPopup.qml`](../plugin/Guqin/JianzipuPopup.qml), [`jianzipu.js`](../plugin/Guqin/jianzipu.js) | A plugin without a window. It watches the selection and shows the popup |
| Auto-start | [`extension/jianzipu-autostart`](../extension/jianzipu-autostart) | Starts the plugin when a score opens |

## How characters are stored

A character in a score is a lyric. The font replaces a short spelling with one drawn character, so MuseScore can edit, export and print it like any other text. Users never see the spelling, except in the status bar and in the text editor.

| Spelling | Meaning |
|---|---|
| `\3` | String 3 |
| `\3g` | String 3 with 勾 |
| `\3g/da` | … stopped by the left thumb |
| `\3g/da^7/6` | … at hui 7 and 6 tenths |
| `\3g/da^7/6/ch` | … with 绰 |
| `\3g/da^9-s-z7-6` | At hui 9, then sliding up to hui 7.6 |
| `\1f/s-zhi-3` | 拂 from string 1 to string 3, all open |
| `\2j-3/s` | 蠲 on strings 2 and 3, both open |
| `\3csuo/da^9` | 长锁 on string 3 at hui 9. 急锁 is `jsuo` |
| `\6g\|\|\1` | Strings 6 and 1 pinched together |
| `\yin` | The sign 吟 |
| `\qia/mi^10` | 掐起 while the ring finger holds hui 10 |
| `\3g/gui^5/6` | The bent ring finger, 跪, at hui 5.6 |
| `\s-z7-9` | A slide on its own, up to hui 7.9. `\s/ch-z7-9` has 绰 above it |
| `[\3g.]` | 「 before a character, 。 and 从「再作 after it. Each can also stand alone |

[`jianzipu.js`](../plugin/Guqin/jianzipu.js) reads and writes these spellings. It also decides which pages the popup shows and what the palette holds. It has no user interface, so the tests can run it in Node.js.

## The font

Printed jianzipu is not made of finished characters: there are millions of combinations. Jianzipu Kai puts each one together from two or three drawings, like a typesetter:

- **The lower block** is the string number inside the technique, such as 七 in 挑. There is a drawing for each pair, in three heights: alone, under 散, and under a left-hand position. The font looks at what follows and picks the right one.
- **The upper block** is the finger with its hui and tenths. There is a drawing for each combination.
- **Pinches** have their own narrow versions of both blocks, for the left and the right half.
- **绰** and **注** change the lower block, because they need room beside it. **上** and **下** stand to the right.
- **「**, **。** and **从「再作** are letters of their own. They stand beside any character without changing it.

The drawings are made by scripts in [`tools/font`](../tools/font), from 217 single brush strokes of TW-Kai. Stretching a finished outline would flatten its brush ends. So only the line that the brush follows is stretched to fit its place. The mark of the brush around it, with its entry, shoulder, hook and taper, is scaled to the right weight and keeps its form. Numbers move and shrink until they keep their distance from the technique around them. The [font page](font.md) has pictures of all this, and the [guide to the scripts](../tools/font/README.md) has the details.

## Why lyrics

MuseScore places staff texts one by one, each below its own note, and ignores them when it spaces a bar. Lyrics share one line per system and make bars wider. That is what tablature needs, but it takes some care:

- **Centring.** MuseScore takes everything before the first letter for a verse number, such as the `\3` of `\3g`, and shifts the lyric. The plugin turns off the score's `lyricsAlignVerseNumber` setting.
- **Signs beside a character.** MuseScore centres the whole text, so a 。 would push its character to the left of the note. The plugin gives the lyric an offset of half the difference. MuseScore counts offsets when it spaces a bar, so the character stays under its note and the signs still get their room. The offset fits the font size at that moment.
- **Distances.** The plugin sets `lyricsMinTopDistance` to at least 2.5 and `lyricsMinDistance` to at least 0.5, as in printed scores.
- **Verses.** Everything dropped on a note arrives in verse 1. The plugin moves a character to the next free verse if there are words or another character. It replaces the lyric for this, because changing the verse resets the font.
- **Older scores.** Up to version 1.1, characters had another font, and up to version 1.0 they were staff texts. Selecting one changes all of them, in one step that can be undone.

The plugin does this once for each new character, when it is selected. It leaves a character alone afterwards, so undo and redo keep working.

## The popup

MuseScore has no public way to add a popup to an element. The plugin builds one from the same parts as MuseScore's own (`StyledPopupView`, `FlatButton`, `StyledIconLabel`), and takes the position from the model behind the dynamics popup.

- **Finding the score.** The plugin walks through the window's items to find the score view.
- **Watching the selection.** Plugins get no signal when the selection changes, so a timer checks it every 80 ms.
- **Drawing small parts.** The font draws a part such as 大 where it sits in a character. Qt cannot tell where that is, so `tools/build-images.py` writes it to [`ink.js`](../plugin/Guqin/ink.js), and the popup centres each part with it. Such parts also have no width, and Qt Quick skips text without width, so the popup puts a space in front.

These are internal parts of MuseScore 4.7. A later version may change them.

## Why there is an auto-start extension

MuseScore can run a plugin when a score opens, but in 4.7.8 this never works for `.qml` plugins. They are registered as `musescore://…`, while the code that runs them looks for `action://…`.

An extension may choose its own address. `jianzipu-autostart` is registered as `action://…`, so MuseScore finds it, and its only job is to start the plugin.

If a later version of MuseScore fixes this, the extension can go.

## Fonts on Windows

MuseScore finds a font only if Windows lists it as "Name (TrueType)", even when the file is an `.otf`. `install.ps1` registers fonts that way for the current user.
