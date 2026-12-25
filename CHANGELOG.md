# Changelog

[中文](CHANGELOG.zh-CN.md)

This project follows [Semantic Versioning](https://semver.org), and this file follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [1.3.0] - Unreleased

**After updating, [load the palette again](https://github.com/Brinsleym/jianzipu-musescore4-plugin/blob/main/docs/installation.md#update).** The old palette still works, but lacks the new characters.

### Added

- 拂 and 蠲, with all strings, fingers, positions and tones, and in pinches.
- 拂 can name the string where it ends, as in 拂一至三. 至 with its string can also stand under a later note.
- 蠲 can have two strings, as in 散蠲二三.
- 长锁 and 急锁. Alone they are small signs. With a string they are a whole character that can have a position.
- The popup's **Right hand** page has the four new techniques. A page for the last string follows 拂, and one for the second string follows 蠲.
- 打摘, the ring finger inward and then outward, on every string.
- 跪, the bent ring finger. It can stand wherever 大, 食, 中 and 名 can, with every hui and tenth, and in pinches.
- 上 and 下 on their own, to stand under the note that a slide reaches, as in 上七九. 绰 can stand above them.

### Changed

- 抹挑 and 抹勾 leave more height for the string number, so 四 is open and easy to read. The size of the characters is the same.
- Under 抹 the string number is taller, and both are narrower, so 四, 五 and 六 are easier to read.
- The string number inside 挑 is smaller and keeps clear of the left hand above it.
- 散 is narrower, with a thinner level stroke.
- In a pinch the left hand stands lower, clear of the bar, and the numbers beside it are a little smaller.

### Known limits

- 滚 and 短锁 are not included yet.
- 长锁 and 急锁 cannot have 绰 or 注 or be part of a pinch. Neither can 拂 with its last string or 蠲 on two strings be part of a pinch.

## [1.2.0] - 2026-12-24

**After updating, [load the palette again](https://github.com/Brinsleym/jianzipu-musescore4-plugin/blob/main/docs/installation.md#update).** The old palette still works, but shows the old characters and lacks the new ones.

Older scores open and look as before. Select any character in one to change all of its characters to the new font. <kbd>Ctrl</kbd>+<kbd>Z</kbd> takes it back.

### Added

- Jianzipu Kai, a new font for all characters. Its shapes, sizes and spacing follow professionally printed guqin scores.
- 爪起, a sign of its own beside 掐起 and 带起.
- 掐起 can carry the finger that holds the string, its hui and the tenths, as in 名十掐起. The popup has pages for them.
- Signs for repeats and phrases: 「, 从「再作 and 。. They stand beside any character or alone. Drag one from the palette onto a note, or select a character and choose it on the popup's new **Repeat and phrase** page.

### Changed

- The finger, the hui and the tenths are large and easy to read, and fill the width of the character. They used to be tiny.
- Parts of a character no longer touch or overlap, whatever the combination.
- Strokes look written with a brush, with entries, shoulders, hooks and tapers. Their weight fits the size of each part.
- Characters start at the same height, with or without a left-hand position. Signs such as 吟 are half as large and start there too.
- 剔, 绰, 注, 反撮 and other signs have their printed forms.
- Pinches are as high as other characters and narrower than before.
- Slides are small signs at the upper right of their character.
- Neighbouring characters keep a little more distance, so it is clear which one a slide belongs to.
- The installer replaces an older version of the font, also while Windows still uses the old file.

### Fixed

- <kbd>Ctrl</kbd>+<kbd>Z</kbd> works after turning a page of the popup with the mouse. It did nothing until you clicked in the score.

### Known limits

- 拂, 长锁, 急锁 and 蠲 are not included yet.
- 「, 。 and 从「再作 are only drawn and do not change playback.
- If you change the font size of a character with such signs, take the signs off and put them back to centre it again.
- A sign from the palette that joined a character takes two <kbd>Ctrl</kbd>+<kbd>Z</kbd> to undo.
- String 四 is still rather flat under 抹挑 and 抹勾.

## [1.1.0] - 2026-12-24

**After updating, [load the palette again](https://github.com/Brinsleym/jianzipu-musescore4-plugin/blob/main/docs/installation.md#update).** Characters from the old palette still follow the height of each note until you select them.

### Added

- 撮 in the palette, before 反撮.
- Both strings of a pinch can be changed. **Left string** and **Right string** at the top of the popup choose which one, with every option for each: string, technique, finger, hui, tenths, tone and slide.
- A title on every page of the popup.

### Changed

- All characters of a system stand on one even line instead of following the notes, and bars widen when characters need more room. For this, characters are now lyrics instead of staff texts, so they go on notes and no longer on rests.
- Selecting a character in an older score lines up all characters of that score. <kbd>Ctrl</kbd>+<kbd>Z</kbd> takes it back.
- All 13 hui are on one page, and so are the tenths. Each has its number below, such as 徽 9 or 分 6, so they no longer look like strings.
- All signs are on one page.

## [1.0.0] - 2026-12-23

First release, for MuseScore Studio 4.7.

### Added

- **Jianzipu notation** palette with 32 common characters, and 77 string and technique characters under **More**.
- Popup for technique, left-hand finger, hui position, tone, slide, pinch and string.
- Auto-start extension, so the popup is ready whenever a score opens.
- Installer for Windows that needs no administrator rights.
- Support for characters made with the Guqin JianZiPu Editor V5.26.

[1.3.0]: https://github.com/Brinsleym/jianzipu-musescore4-plugin/compare/v1.2.0...main
[1.2.0]: https://github.com/Brinsleym/jianzipu-musescore4-plugin/releases/tag/v1.2.0
[1.1.0]: https://github.com/Brinsleym/jianzipu-musescore4-plugin/releases/tag/v1.1.0
[1.0.0]: https://github.com/Brinsleym/jianzipu-musescore4-plugin/releases/tag/v1.0.0
