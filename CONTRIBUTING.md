# Contributing

[中文](CONTRIBUTING.zh-CN.md)

Thank you for helping. Reports from guqin players are as welcome as code.

## Report a problem or suggest something

[Open an issue](https://github.com/Brinsleym/jianzipu-musescore4-plugin/issues/new/choose). For a wrong or missing character, a photo or scan of the printed notation helps a lot.

## Project layout

```text
plugin/Guqin/       The plugin, the palette file and the fonts
extension/          The auto-start extension
install.ps1         The Windows installer (Install.cmd starts it)
docs/               Guides and images
examples/           A demo score
tests/              Tests for the characters, the font and the installer
tools/              Scripts that build the palette, the character images, the reference page and the font pictures
tools/font/         Scripts that draw the font
website/            The showcase website, with its own guide
```

[How it works](docs/how-it-works.md) explains how the parts fit together.

## Set up

You need [Node.js](https://nodejs.org) 22.2 or later. Close MuseScore and run `install.ps1` to try your changes, then open MuseScore again. MuseScore reads plugin files only when it starts.

## Test

```shell
node tests/test.js
node tools/build-palette.js --check
pip install -r tools/requirements.txt
python tests/test-font.py
```

On Windows, also test the installer. It uses a throwaway folder and leaves your MuseScore alone:

```powershell
powershell -ExecutionPolicy Bypass -File tests\test-installer.ps1
```

The popup can only be tested in MuseScore. Please try adding, changing, undoing and deleting a character before you open a pull request.

## Change a character, name or explanation

They all live in `plugin/Guqin/jianzipu.js`, and the Chinese explanations in `tools/zh-CN.json`. Afterwards, rebuild what is made from them:

```shell
node tools/build-palette.js
python tools/build-images.py
```

Commit the results. CI fails if they are out of date.

## Change the font

The [font's own guide](tools/font/README.md) explains how to draw and check it. Run `python tools/build-images.py` afterwards: the popup needs to know where the font draws each part. The [website](website/README.md#when-something-changes) has a script of its own to run.

## Change the documentation

Every page exists in English and in Chinese, where the file name ends in `.zh-CN.md`. If you change one, please change the other too. The character reference is made by a script, as described above. So are the pictures in `docs/font.md`, but its text is written by hand. The website has its texts in `website/src/text`.

## Code style

- Keep the popup close to MuseScore: use its own controls, spacing and theme colours.
- Never show spellings such as `\3g` to the user.
- `JianzipuPopup.qml` must not contain the word "MuseScore". MuseScore would list the file as a plugin of its own.
- Keep `install.ps1` working in Windows PowerShell 5.1.

## Release

1. Set the new version in `plugin/Guqin/Jianzipu-Notation.qml` and `extension/jianzipu-autostart/manifest.json`.
2. Describe the changes in `CHANGELOG.md` and `CHANGELOG.zh-CN.md`, and say so if people need to load the palette again.
3. Push a tag such as `v1.0.1`. GitHub Actions tests it, builds the zip and publishes the release.

## License of contributions

Contributions are accepted under the project's [GPL-3.0 license](LICENSE).
