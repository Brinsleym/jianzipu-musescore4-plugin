# Changelog

This project follows [Semantic Versioning](https://semver.org), and this file follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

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

[1.1.0]: https://github.com/Brinsleym/jianzipu-musescore4-plugin/releases/tag/v1.1.0
[1.0.0]: https://github.com/Brinsleym/jianzipu-musescore4-plugin/releases/tag/v1.0.0
