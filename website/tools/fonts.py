# SPDX-License-Identifier: GPL-3.0-only
"""Cuts the fonts for the website's text down to the characters it uses. Run it after changing Chinese text.

    python website/tools/fonts.py <folder>

The folder holds the original fonts, all under the SIL Open Font License 1.1. They can be downloaded with
    npm pack @expo-google-fonts/alegreya-sans @expo-google-fonts/lxgw-wenkai-tc @expo-google-fonts/noto-sans-sc
"""
import re
import sys
from pathlib import Path

from fontTools import subset

ROOT = Path(__file__).resolve().parents[2]
SITE = ROOT / "website"
OUT = SITE / "public/fonts"

LATIN = "".join(map(chr, [*range(0x20, 0x7f), *range(0xa0, 0x180)])) + "ǎǐǒǔǚǘǜǖ–—‘’“”…‹›←→·"
CHINESE = re.compile(r"[⺀-鿿豈-﫿　-〿！-｠]")


def cut(source, name, text, features):
    options = subset.Options(flavor="woff2", layout_features=features, notdef_outline=True, name_IDs=["*"], hinting=False)
    font = subset.load_font(str(source), options)
    missing = set(text) - {chr(c) for c in font.getBestCmap()}
    worker = subset.Subsetter(options)
    worker.populate(text=text)
    worker.subset(font)
    file = OUT / f"{name}.woff2"
    subset.save_font(font, str(file), options)
    print(f"{file.name}: {file.stat().st_size // 1024} KB", "without " + "".join(sorted(missing)) if CHINESE.search("".join(missing)) else "")


def main():
    folder = Path(sys.argv[1])
    find = lambda name: next(folder.rglob(name))
    for weight, file in ((400, "AlegreyaSans_400Regular.ttf"), (500, "AlegreyaSans_500Medium.ttf"),
                         (700, "AlegreyaSans_700Bold.ttf"), (800, "AlegreyaSans_800ExtraBold.ttf")):
        cut(find(file), f"AlegreyaSans-{weight}", LATIN, ["kern", "liga", "mark", "ccmp", "lnum", "tnum"])

    english, chinese = ((SITE / f"src/text/{lang}.mjs").read_text(encoding="utf-8") for lang in ("en", "zh"))
    plugin = (ROOT / "plugin/Guqin/jianzipu.js").read_text(encoding="utf-8")
    meanings = (ROOT / "tools/zh-CN.json").read_text(encoding="utf-8")
    kai = CHINESE.findall(english) + CHINESE.findall(plugin) + CHINESE.findall("".join(re.findall(r'class=\\?"kai\\?">(.*?)<', chinese)))
    cut(find("LXGWWenKaiTC_400Regular.ttf"), "WenKai-400", "".join(sorted(set(kai))), ["ccmp"])
    # Bold Chinese: headings, buttons and the names in the palette
    bold = re.findall(r'(?:heading|download|play|stop|link|names|string|ours|plain): (.*)', chinese) + re.findall(r"<b>.*?</b>", chinese)
    cut(find("NotoSansSC_700Bold.ttf"), "NotoSansSC-700", "".join(sorted(set(CHINESE.findall("".join(bold) + plugin)))), ["ccmp", "palt", "kern"])


if __name__ == "__main__":
    main()
