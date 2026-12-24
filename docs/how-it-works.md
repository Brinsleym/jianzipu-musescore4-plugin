# How it works

Three parts work together.

| Part | Files | Job |
|---|---|---|
| Palette | [`Jianzipu notation.mpal`](../plugin/Guqin) | A normal MuseScore palette. Each cell is a lyric in the guqin font |
| Popup | [`Jianzipu-Notation.qml`](../plugin/Guqin/Jianzipu-Notation.qml), [`JianzipuPopup.qml`](../plugin/Guqin/JianzipuPopup.qml), [`jianzipu.js`](../plugin/Guqin/jianzipu.js) | A plugin without a window. It watches the selection and shows the popup |
| Auto-start | [`extension/jianzipu-autostart`](../extension/jianzipu-autostart) | Starts the plugin when a score opens |

## How characters are stored

A character in a score is a lyric. The guqin fonts replace a short spelling with one drawn character through ligatures, so MuseScore can edit, export and print it like any other text. Users never see the spelling, except in the status bar and in the text editor.

| Spelling | Meaning |
|---|---|
| `\3` | String 3 |
| `\3g` | String 3 with 勾 |
| `\3g/da` | … stopped by the left thumb |
| `\3g/da^7/6` | … at hui 7 and 6 tenths |
| `\3g/da^7/6/ch` | … with 绰 |
| `\3g/da^9-s-z7-6` | At hui 9, then sliding up to hui 7.6 |
| `\6g\|\|\1` | Strings 6 and 1 pinched together |
| `\yin` | The sign 吟 |

[`jianzipu.js`](../plugin/Guqin/jianzipu.js) reads and writes these spellings. It also decides which pages the popup shows and what the palette holds. It has no user interface, so the tests can run it in Node.js.

## Why lyrics

MuseScore places staff texts one by one, each below its own note, and ignores them when it spaces a bar. Lyrics share one line per system and make bars wider. That is what tablature needs, but it takes some care:

- **Centring.** MuseScore takes everything before the first letter for a verse number, such as the `\3` of `\3g`, and shifts the lyric. The plugin turns off the score's `lyricsAlignVerseNumber` setting.
- **Height.** MuseScore measures the letters of the spelling, not the drawn character. Pinches are taller, so the plugin sets `lyricsMinTopDistance` to at least 2.5.
- **Verses.** Everything dropped on a note arrives in verse 1. The plugin moves a character to the next free verse if there are words or another character. It replaces the lyric for this, because changing the verse resets the font.
- **Older scores.** Up to version 1.0, characters were staff texts. Selecting one turns all of them into lyrics, in one step that can be undone.

The plugin does this once for each new character, when it is selected. It leaves a character alone afterwards, so undo and redo keep working.

## The popup

MuseScore has no public way to add a popup to an element. The plugin builds one from the same parts as MuseScore's own (`StyledPopupView`, `FlatButton`, `StyledIconLabel`), and takes the position from the model behind the dynamics popup.

- **Finding the score.** The plugin walks through the window's items to find the score view.
- **Watching the selection.** Plugins get no signal when the selection changes, so a timer checks it every 80 ms.
- **Drawing small parts.** Parts such as 大 have no width of their own in the font, and Qt Quick skips text without width. The popup puts a space in front and moves the drawing back.

These are internal parts of MuseScore 4.7. A later version may change them.

## Why there is an auto-start extension

MuseScore can run a plugin when a score opens, but in 4.7.8 this never works for `.qml` plugins. They are registered as `musescore://…`, while the code that runs them looks for `action://…`.

An extension may choose its own address. `jianzipu-autostart` is registered as `action://…`, so MuseScore finds it, and its only job is to start the plugin.

If a later version of MuseScore fixes this, the extension can go.

## Fonts on Windows

MuseScore finds a font only if Windows lists it as "Name (TrueType)", even when the file is an `.otf`. `install.ps1` registers the fonts that way for the current user.
