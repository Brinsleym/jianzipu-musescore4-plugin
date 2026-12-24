# SPDX-License-Identifier: GPL-3.0-only
"""Draws the character images, writes docs/characters.md in English and Chinese and measures the glyphs of the popup.

    pip install -r tools/requirements.txt
    python tools/build-images.py

The names and explanations come from plugin/Guqin/jianzipu.js, their Chinese from
tools/zh-CN.json, the shapes from the font. An explanation without Chinese stops the script.
"""
import json
import subprocess
from pathlib import Path

import uharfbuzz as hb

ROOT = Path(__file__).resolve().parent.parent
FONT = hb.Font(hb.Face(hb.Blob.from_file_path(ROOT / "plugin/Guqin/fonts/JianzipuKai.ttf")))
IMAGES = ROOT / "docs/images/characters"
CHINESE = json.loads((ROOT / "tools/zh-CN.json").read_text(encoding="utf-8"))

DATA = json.loads(subprocess.run(
    ["node", "-e", """
        const J = require("./tools/jianzipu-node.js")
        const pick = list => list.map(e => ({ value: e.value, name: e.name, hint: e.hint }))
        console.log(JSON.stringify({
            strokes: pick(J.STROKES), doubles: pick(J.DOUBLE_STROKES), pinches: pick(J.PINCHES),
            fingers: pick([J.OPEN, ...J.FINGERS, J.STAY]), tones: pick(J.TONES), slides: pick(J.SLIDES),
            singles: pick(J.SINGLES), marks: J.MARKS, numerals: J.NUMERALS,
            popup: [...new Set(["\\\\li", "||"].concat(["\\\\g", ...[1, 2, 3, 4, 5, 6, 7].map(i => "\\\\" + i)].map(t => t + "/da^7-s-z7"))
                .flatMap(t => J.pages(t)).flatMap(p => p.items).map(i => i.glyph))] }))"""],
    cwd=ROOT, check=True, capture_output=True, encoding="utf-8").stdout)


def english(text):
    return text


def chinese(text):
    return CHINESE[text]


def named(name, say):
    """A name such as 勾 gou. Chinese readers need no pinyin."""
    return name.split(" ")[0] if say is chinese else name


def outline(text):
    """The drawn character as SVG path data (y downwards) and its bounds."""
    buffer = hb.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    hb.shape(FONT, buffer)
    data, points, x = [], [], 0

    def add(command, *coordinates):
        moved = [(px + x + position.x_offset, -(py + position.y_offset))
                 for px, py in zip(coordinates[::2], coordinates[1::2])]
        points.extend(moved)
        data.append(command + " ".join(f"{px:g} {py:g}" for px, py in moved))

    pen = hb.DrawFuncs()
    pen.set_move_to_func(lambda px, py, _: add("M", px, py))
    pen.set_line_to_func(lambda px, py, _: add("L", px, py))
    pen.set_cubic_to_func(lambda *a: add("C", *a[:6]))
    pen.set_quadratic_to_func(lambda *a: add("Q", *a[:4]))
    pen.set_close_path_func(lambda _: data.append("Z"))
    for info, position in zip(buffer.glyph_infos, buffer.glyph_positions):
        FONT.draw_glyph(info.codepoint, pen, None)
        x += position.x_advance
    xs, ys = zip(*points)
    return "".join(data), (min(xs), min(ys), max(xs), max(ys))


def tile(text, size=64, margin=9, paper="#f8f8f8", ink="#1f1f22", radius=8, border=True):
    """The character centred on a light tile, so that it reads in GitHub's light and dark themes."""
    path, (left, top, right, bottom) = outline(text)
    scale = min((size - 2 * margin) / (right - left), (size - 2 * margin) / (bottom - top), size / 1100)
    dx = size / 2 - scale * (left + right) / 2
    dy = size / 2 - scale * (top + bottom) / 2
    edge = ' stroke="#d0d0d4"' if border else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}">'
            f'<rect x=".5" y=".5" width="{size - 1}" height="{size - 1}" rx="{radius}" fill="{paper}"{edge}/>'
            f'<path transform="translate({dx:.2f} {dy:.2f}) scale({scale:.5f})" fill="{ink}" d="{path}"/></svg>\n')


def anatomy(say):
    """Three on hui 7.6 with every part coloured and labelled."""
    contours = ["M" + c for c in outline("\\3g/da^7/6")[0].split("M")[1:]]
    # The font draws the parts in this order: outlines, colour, end of the line, label
    parts = [(contours[0:1], "#1f1f22", (206, 192, 172, 192), "end", "勾 gou", "middle finger, inward"),
             (contours[1:4], "#c2410c", (342, 240, 452, 240), "start", "三 san", "string 3"),
             (contours[4:5], "#1d4ed8", (236, 92, 172, 92), "end", "大 da", "left thumb"),
             (contours[5:6], "#15803d", (356, 62, 452, 62), "start", "七 qi", "hui 7 ..."),
             (contours[6:10], "#7e22ce", (352, 108, 452, 108), "start", "六 liu", "... and 6 tenths")]
    fonts = ("Microsoft YaHei, PingFang SC, Noto Sans SC, sans-serif" if say is chinese
             else "Segoe UI, Helvetica, Arial, Noto Sans SC, Microsoft YaHei, sans-serif")
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="640" height="300" viewBox="0 0 640 300" '
           f'font-family="{fonts}">'
           f'<title>{say("The parts of one jianzipu character")}</title>'
           '<rect x=".5" y=".5" width="639" height="299" rx="10" fill="#f8f8f8" stroke="#d0d0d4"/>']
    for paths, colour, (x1, y1, x2, y2), anchor, name, meaning in parts:
        text = x2 + (10 if anchor == "start" else -10)
        svg.append(f'<path transform="translate(204 220) scale(.2)" fill="{colour}" d="{"".join(paths)}"/>'
                   f'<path d="M{x1} {y1}H{x2}" stroke="{colour}" stroke-width="1.5"/>'
                   f'<text x="{text}" y="{y1 - 2}" text-anchor="{anchor}" fill="{colour}" font-size="19" font-weight="600">{named(name, say)}</text>'
                   f'<text x="{text}" y="{y1 + 18}" text-anchor="{anchor}" fill="#4b4b52" font-size="15">{say(meaning)}</text>')
    return "".join(svg) + "</svg>\n"


def ink():
    """Where the font draws each glyph of the popup: Qt has no way to ask for it."""
    lines = []
    for text in DATA["popup"]:
        left, top, right, bottom = outline(text)[1]
        lines.append(f"    {json.dumps(text)}: [{left:.0f}, {-bottom:.0f}, {right:.0f}, {-top:.0f}]")
    space = FONT.get_glyph_h_advance(FONT.get_nominal_glyph(ord(" ")))
    return (".pragma library\n// SPDX-License-Identifier: GPL-3.0-only\n"
            "// Written by tools/build-images.py: the ink of the popup's glyphs as [left, bottom, right, top], 1000 to the em\n\n"
            f"var SPACE = {space}\n\nvar BOXES = {{\n" + ",\n".join(lines) + "\n}\n")


def save(name, svg):
    (IMAGES / f"{name}.svg").write_text(svg, encoding="utf-8", newline="\n")


def reference(say, other):
    """The page with every character. `other` links to the page in the other language."""
    page = [f"# {say('Character reference')}", "", other, "",
            "<!-- Written by tools/build-images.py. Change plugin/Guqin/jianzipu.js or tools/zh-CN.json instead. -->", "",
            say("Everything the palette and the popup can write. Parts that never stand alone are shown on string 3 (三)."), ""]

    def table(title, note, rows):
        """rows: file name, spelling, name, meaning"""
        page.extend([f"## {say(title)}", "", say(note), "",
                     f"| {say('Character')} | {say('Name')} | {say('Meaning')} |", "|:---:|---|---|"])
        for file, text, name, meaning in rows:
            save(file, tile(text))
            name = named(name, say)
            page.append(f'| <img src="images/characters/{file}.svg" width="48" height="48" alt="{name}"> | {name} | {say(meaning)} |')
        page.append("")

    def rows(kind, spell):
        return [(f"{kind}-{e['value'].replace('||', 'cuo').replace('|f', 'fancuo')}", spell(e["value"]), e["name"], e["hint"])
                for e in DATA[kind]]

    table("Strings", "The first row of the palette.",
          [(f"string-{i}", f"\\{i}", DATA["numerals"][i], f"String {i}") for i in range(1, 8)])
    table("Right-hand techniques", "How the string is plucked.", rows("strokes", lambda v: "\\" + v))
    table("Combined techniques", "Two strokes in one character. They always need a string.",
          rows("doubles", lambda v: "\\3" + v))
    table("Pinches", "Two strings at once, here 6 and 1.", rows("pinches", lambda v: "\\6g" + v + "\\1"))
    table("Left hand", "Which finger stops the string, or none.", rows("fingers", lambda v: "\\3g/" + v))
    table("Positions",
          "The hui (徽) where the left hand stops the string, from 1 to 13. Tenths (分) say how far past it.",
          [("hui-7", "\\3g/da^7", "七徽", "Hui 7"), ("hui-7-6", "\\3g/da^7/6", "七徽六分", "Hui 7 and 6 tenths"),
           ("hui-7-half", "\\3g/da^7/b", "七徽半", "Halfway between hui 7 and 8"),
           ("hui-outside", "\\3g/da/wai", "徽外", "Beyond hui 13")])
    table("Tone", "Added to a plucked note.", rows("tones", lambda v: "\\3g/da^9/" + v))
    table("Slides after the note", "They can also name the hui they reach.",
          rows("slides", lambda v: "\\3g/da^9-" + v)
          + [("slides-to", "\\3g/da^9-s-z7-6", "上七六", "Slide up to hui 7 and 6 tenths")])
    table("Signs of their own", "Left-hand ornaments and other signs that stand between the notes.",
          rows("singles", lambda v: "\\" + v)
          + [("singles-qia-at", "\\qia/mi^10", "名十掐起", "掐起 while the left ring finger holds hui 10")])
    table("Repeats and phrases", "They stand beside a character, here string 3, or alone.",
          [(f"marks-{e['value']}", {"start": "[\\3g", "stop": "\\3g.", "end": "\\3g]"}[e["value"]], e["name"], e["hint"])
           for e in DATA["marks"]])
    return "\n".join(page)


def main():
    IMAGES.mkdir(parents=True, exist_ok=True)
    for old in IMAGES.glob("*.svg"):
        old.unlink()

    for file, text in [("characters.md", reference(english, "[中文](characters.zh-CN.md)")),
                       ("characters.zh-CN.md", reference(chinese, "[English](characters.md)")),
                       ("images/anatomy.svg", anatomy(english)),
                       ("images/anatomy.zh-CN.svg", anatomy(chinese))]:
        (ROOT / "docs" / file).write_text(text, encoding="utf-8", newline="\n")

    # The project's logo: string 3, gou, thumb at hui 7.6
    (ROOT / "docs/images/logo.svg").write_text(
        tile("\\3g/da^7/6", size=160, margin=26, paper="#2d2d30", ink="#f4f4f5", radius=32, border=False), encoding="utf-8", newline="\n")
    (ROOT / "plugin/Guqin/ink.js").write_text(ink(), encoding="utf-8", newline="\n")
    print("ok:", len(list(IMAGES.glob("*.svg"))), "character images")


if __name__ == "__main__":
    main()
