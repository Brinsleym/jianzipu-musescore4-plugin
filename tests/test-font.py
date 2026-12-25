# SPDX-License-Identifier: GPL-3.0-only
"""Checks that the font draws everything the popup and the palette can write.

    pip install -r tools/requirements.txt
    python tests/test-font.py
"""
import json
import subprocess
from pathlib import Path

import uharfbuzz as hb

ROOT = Path(__file__).resolve().parent.parent
FACE = hb.Face(hb.Blob.from_file_path(ROOT / "plugin/Guqin/fonts/JianzipuKai.ttf"))
FONT = hb.Font(FACE)

# Every choice for one string, then every part of a pinch with every stroke
SPELLINGS = json.loads(subprocess.run(
    ["node", "-e", r"""
        const J = require("./tools/jianzipu-node.js")
        const alone = J.SERIES.filter(s => s.alone).map(s => s.value), values = list => ["", ...list.map(e => e.value)], upTo = n => ["", ...Array.from({ length: n }, (_, i) => String(i + 1))]
        const part = o => Object.assign(J.emptyPart(), o), all = new Set()
        const add = (...parts) => all.add(J.write({ parts, pinch: "" }))
        const hands = [{}, { place: "s" }, { place: "jiu" }]
        for (const finger of values(J.FINGERS)) for (const hui of [...upTo(13), "wai"])
            for (const tenth of Number(hui) ? [...upTo(9), "b"] : [""]) hands.push({ finger, hui, tenth })
        const slides = [{}]
        for (const slide of ["s", "x"]) for (const slideHui of [...upTo(13), "w"])
            for (const slideTenth of Number(slideHui) ? [...upTo(9), "b"] : [""]) slides.push({ slide, slideHui, slideTenth })

        const bases = []
        for (const string of upTo(7)) for (const stroke of values(string ? J.STROKES.concat(J.DOUBLE_STROKES, J.SERIES) : J.STROKES.concat(J.SERIES)))
            if (string || stroke) bases.push({ string, stroke })
        const tones = stroke => values(J.TONES).filter(t => !alone.includes(stroke) || !t || t === "fa")
        for (const base of bases) for (const tone of tones(base.stroke)) {
            for (const hand of hands) add(part({ ...base, ...hand, tone }))
            for (const slide of slides) add(part({ ...base, ...hands[9], tone, ...slide }))
        }
        // 蠲 on two strings, and 拂 with the string where it ends
        for (const string of upTo(7).slice(1)) for (const other of upTo(7).slice(1)) for (const base of [
            { string, stroke: "j", inner: [other, ""].reverse() }, { string, stroke: "f", until: other }]) for (const tone of values(J.TONES)) {
            for (const hand of hands) add(part({ ...base, ...hand, tone }))
            for (const slide of slides.slice(0, 40)) add(part({ ...base, ...hands[9], tone, ...slide }))
        }
        for (const last of upTo(7)) add(part({ single: "zhi", inner: ["", last] }))
        for (const { value } of J.SINGLES) add(part({ single: value }))
        for (const hand of hands.slice(3)) add(part({ single: "qia", ...hand }))
        for (const { slide, ...to } of slides.slice(1)) for (const tone of ["", "ch"]) add(part({ single: slide, tone, ...to }))
        for (const first of upTo(7)) {
            add(part({ single: "sr1", inner: [first, ""] }))
            for (const last of upTo(7)) for (const hand of hands) add(part({ single: "li", inner: [first, last], ...hand }))
        }
        const halves = bases.filter(b => !alone.includes(b.stroke))
        const some = [{}, ...halves.map(b => part({ ...b })), ...hands.map((h, i) => part({ ...halves[8 + i % 90], ...h })),
            ...halves.flatMap(b => [1, 9].flatMap(h => ["fa", "ch", "zhu"].map(tone => part({ ...b, ...hands[h], tone })))),
            ...slides.map(s => part({ string: "3", ...s }))]
        for (const { value: pinch } of J.PINCHES) some.forEach((p, i) => {
            const other = some[(i * 7 + 3) % some.length]
            for (const parts of [[p, other], [other, p], [p, {}], [{}, p]])
                all.add(J.write({ pinch, parts: parts.map(q => part(q)) }))
        })
        const cells = J.paletteCells()
        for (const c of [...cells.common, ...cells.more]) all.add(c.text)
        console.log(JSON.stringify([...all]))"""],
    cwd=ROOT, check=True, capture_output=True, encoding="utf-8").stdout)

LETTERS = {FONT.get_nominal_glyph(c): chr(c) for c in FACE.unicodes if chr(c) not in "[.]"}


def shape(spelling):
    buffer = hb.Buffer()
    buffer.add_str(spelling)
    buffer.guess_segment_properties()
    hb.shape(FONT, buffer)
    return buffer.glyph_infos, buffer.glyph_positions


failed = []
for spelling in SPELLINGS:
    left = [LETTERS.get(info.codepoint, "?") for info in shape(spelling)[0] if info.codepoint in LETTERS or not info.codepoint]
    if left:
        failed.append((spelling, "".join(left)))

for spelling, left in failed[:20]:
    print(f"{spelling} shows {left}")
if failed:
    raise SystemExit(f"{len(failed)} of {len(SPELLINGS)} spellings are not drawn")
print("ok:", len(SPELLINGS), "spellings are drawn")

# The signs beside a character leave it as it is, keep clear of it, and are as wide as the plugin thinks
BESIDE = [(start, stop, end) for start in ("", "[") for stop in ("", ".") for end in ("", "]")][1:]
SOME = SPELLINGS[::60] + [s for s in SPELLINGS if "|" in s and ("-s" in s or "-x" in s)][::3]
MARKED = [(s, *b, b[0] + s + b[1] + b[2]) for s in SOME for b in BESIDE]
SHIFTS = json.loads(subprocess.run(
    ["node", "-e", r"""
        const J = require("./tools/jianzipu-node.js")
        console.log(JSON.stringify(JSON.parse(require("fs").readFileSync(0, "utf8")).map(t => J.write(J.parse(t)) === t ? J.shift(t) : null)))"""],
    cwd=ROOT, check=True, capture_output=True, encoding="utf-8", input=json.dumps([m[4] for m in MARKED])).stdout)


def ink(spelling):
    """Every drawn glyph with its left and right end, and the width of the whole text."""
    x, drawn = 0, []
    for info, position in zip(*shape(spelling)):
        extents = FONT.get_glyph_extents(info.codepoint)
        if extents.width:
            drawn.append((info.codepoint, x + extents.x_bearing, x + extents.x_bearing + extents.width))
        x += position.x_advance
    return drawn, x


plain = {s: ink(s) for s in SOME}
nearest = 1000
for (spelling, start, stop, end, text), shift in zip(MARKED, SHIFTS):
    (alone, width), (drawn, total) = plain[spelling], ink(text)
    first, last = len(start), len(drawn) - len(stop) - len(end)
    middle = drawn[first:last]
    assert [g[0] for g in middle] == [g[0] for g in alone], f"{text} changes the character"
    moved = middle[0][1] - alone[0][1]
    assert shift is not None and abs((total / 2 - (moved + width / 2)) - shift) < 1, f"{text} is not centred"
    left, right = min(g[1] for g in middle), max(g[2] for g in middle)
    gaps = [left - g[2] for g in drawn[:first]] + [g[1] - right for g in drawn[last:]]
    gaps += [drawn[-1][1] - drawn[-2][2]] if stop and end else []
    nearest = min(nearest, *gaps)
    assert drawn[0][1] >= 0 or not start, f"{text} reaches out of its space"
assert nearest >= 20, f"a sign is only {nearest} from its character"
print("ok:", len(MARKED), "characters with signs beside them, nearest", nearest)
