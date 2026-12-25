# SPDX-License-Identifier: GPL-3.0-only
"""The pictures of docs/font.md, drawn from the font. tools/build-images.py saves them.

They hold no words, so the English and the Chinese page share them.
"""
import json

from drawing import ROOT, commands, shape

PAPER, EDGE, INK = "#f8f8f8", "#d0d0d4", "#1f1f22"
RED, BLUE, GREEN, PURPLE = "#c2410c", "#1d4ed8", "#15803d", "#7e22ce"


def compact(glyph):
    """The outline of a glyph as short SVG path data (y downwards): whole units, each point relative to the last one."""
    data, at = [], (0, 0)
    for letter, coordinates in commands(glyph):
        points = [(round(x), -round(y)) for x, y in zip(coordinates[::2], coordinates[1::2])]
        moved = "".join(f"{v:+d}" if i else str(v) for i, v in enumerate(v for x, y in points for v in (x - at[0], y - at[1])))
        data.append(letter.lower() + moved.replace("+", " "))
        if letter == "M":
            first = points[0]
        at = points[-1] if points else first
    return "".join(data).replace(" -", "-")


def ink(glyph):
    """Left, top, right and bottom of a glyph, y downwards."""
    points = [c for _, c in commands(glyph)]
    xs, ys = [x for c in points for x in c[::2]], [-y for c in points for y in c[1::2]]
    return (min(xs), min(ys), max(xs), max(ys)) if xs else None


def bounds(placed):
    boxes = [(b[0] + x, b[1] - y, b[2] + x, b[3] - y) for g, x, y in placed if (b := ink(g))]
    return min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)


class Picture:
    """An SVG file that holds every glyph once, however often it is drawn."""

    def __init__(self, width, height, paper=PAPER, edge=EDGE):
        self.width, self.height, self.used, self.body = width, height, {}, []
        self.add(f'<rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="10" fill="{paper}" stroke="{edge}"/>')

    def add(self, svg):
        self.body.append(svg)

    def glyph(self, glyph, x, y, scale, colour=INK, tall=None):
        """One glyph with its origin at x, y. `tall` is the scale for the height, if it is another one."""
        name = self.used.setdefault(glyph, f"g{len(self.used)}")
        size = f"{scale:.4g}" if tall is None else f"{scale:.4g} {tall:.4g}"
        self.add(f'<use href="#{name}" transform="translate({x:.1f} {y:.1f}) scale({size})" fill="{colour}"/>')

    def draw(self, placed, x, y, scale, colours=INK):
        """Placed glyphs, with the origin of the text at x, y. One colour, or one for each glyph."""
        for i, (glyph, gx, gy) in enumerate(p for p in placed if ink(p[0])):
            self.glyph(glyph, x + gx * scale, y - gy * scale, scale, colours if isinstance(colours, str) else colours[i])

    def centred(self, text, x, y, scale, colours=INK):
        """A character with the middle of its ink at x, y."""
        placed = shape(text)
        left, top, right, bottom = bounds(placed)
        self.draw(placed, x - scale * (left + right) / 2, y - scale * (top + bottom) / 2, scale, colours)

    def standing(self, text, x, y, scale, colours=INK):
        """A character on the line y, with the middle of its ink at x."""
        placed = shape(text)
        left, _, right, _ = bounds(placed)
        self.draw(placed, x - scale * (left + right) / 2, y, scale, colours)

    def svg(self):
        defs = "".join(f'<path id="{name}" d="{compact(glyph)}"/>' for glyph, name in self.used.items())
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width}" height="{self.height}" '
                f'viewBox="0 0 {self.width} {self.height}"><defs>{defs}</defs>{"".join(self.body)}</svg>\n')


def copybook():
    """Four large characters in the squares of a copybook."""
    side, edge = 232, 16
    p = Picture(4 * side + 2 * edge, side + 2 * edge)
    lines = "".join(f"M{edge + i * side} {edge}v{side}h{side}v{-side}z" for i in range(4))
    guides = "".join(f"M{edge + i * side} {edge}l{side} {side}m0 {-side}l{-side} {side}m{side / 2:g} 0v{-side}m{-side / 2:g} {side / 2:g}h{side}"
                     for i in range(4))
    p.add(f'<path d="{guides}" fill="none" stroke="#d9482b" stroke-opacity=".4" stroke-dasharray="5 5"/>'
          f'<path d="{lines}" fill="none" stroke="#d9482b" stroke-opacity=".8" stroke-width="1.5"/>')
    for i, text in enumerate([r"\6t/da^7/9", r"\5mg/mi^10", r"\7/da^7/6||\6/s", r"\li-z7-6/da^9"]):
        p.centred(text, edge + (i + .5) * side, edge + side / 2, .158)
    return p


# The first ten bars of Jiu Kuang
JIU_KUANG = r"""
[\3d/s \6t/da^9 \zhua \3d/s \6t/da^7/9 \zhua  \3d/s \6m/da^7 \6/da^7||\3/s.
\3d/s \6t/da^7 \zhua \3d/s \6t/da^6/4 \zhua  \3d/s \6m/da^5/6 \6/da^5/6||\3/s. ]
\3d/s \6t/da^5/6 \zhua \3d/s \6t/da^6/4 \zhua  \3d/s \6m/da^7 \6/da^7||\3/s
\3d/s \6t/da^7 \zhua \3d/s \6t/da^7/9 \zhua  \3d/s \6m/mi^10 \6/mi^10||\3/s
[\5dz/mi^10 \li-z7-6/da^9 \qia/mi^10  \3d/s \6m/mi^10 \6/mi^10||\3/s. ]""".split()


def page(columns=7, wide=118, high=640, edge=26, scale=.067):
    """The opening of Jiu Kuang in columns from right to left, as in an old handbook."""
    p = Picture(columns * wide + 2 * edge, high + 2 * edge, "#f6f0e2", "#d8cfba")
    p.add(f'<rect x="{edge - 9}" y="{edge - 9}" width="{columns * wide + 18}" height="{high + 18}" fill="none" stroke="#5b5142" stroke-width="3"/>'
          f'<path d="M{edge} {edge}h{columns * wide}v{high}h{-columns * wide}z{"".join(f"M{edge + i * wide} {edge}v{high}" for i in range(1, columns))}" '
          'fill="none" stroke="#5b5142" stroke-opacity=".55"/>')
    items = []
    for text in JIU_KUANG:
        placed = [g for g in shape(text) if ink(g[0])]
        body = placed[text.startswith("[") and len(text) > 1:len(placed) - text.endswith(".")]
        items.append((placed, bounds(body)))
    gap, column, columns_ = 21, [], []
    for item in items:
        if column and sum(b[3] - b[1] for _, b in column + [item]) * scale + gap * (len(column) + 2) > high:
            columns_.append(column)
            column = []
        column.append(item)
    columns_.append(column)
    assert len(columns_) <= columns, f"needs {len(columns_)} columns"
    for i, column in enumerate(columns_):
        x = edge + (columns - i - .5) * wide
        full = sum(b[3] - b[1] for _, b in column) * scale
        between = (high - full) / (len(column) + 1) if i < len(columns_) - 1 else gap
        y = edge + between
        for placed, (left, top, right, bottom) in column:
            p.draw(placed, x - scale * (left + right) / 2, y - scale * top, scale, "#26221c")
            y += scale * (bottom - top) + between
    return p


def grid(rows, wide, high, scale, edge=18, colour=lambda row, column: INK, line=None):
    """A table of characters. Each stands in the middle of its cell; a list of glyphs is drawn as it is."""
    p = Picture(wide * len(rows[0]) + 2 * edge, high * len(rows) + 2 * edge)
    for r, row in enumerate(rows):
        for c, text in enumerate(row):
            if text:
                placed = shape(text) if isinstance(text, str) else text
                left, top, right, bottom = bounds(placed)
                p.draw(placed, edge + (c + .5) * wide - scale * (left + right) / 2,
                       edge + (r + .5) * high - scale * (top + bottom) / 2, scale, colour(r, c))
    return p


def strings_and_techniques():
    """Every technique with every string."""
    rows = [[""] + ["\\" + t for t in "gtmibudz"]] + [[f"\\{n}"] + [f"\\{n}{t}" for t in "gtmibudz"] for n in range(1, 8)]
    return grid(rows, 104, 96, .078, colour=lambda r, c: INK if r and c else RED)


def series():
    """拂, 蠲, 长锁 and 急锁 with every string, and what else they can have."""
    rows = [[f"\\{n}{t}" for n in range(1, 8)] for t in ("f", "j", "csuo", "jsuo")]
    return grid(rows + [[r"\1f/s-zhi-3", r"\2j-3/s", r"\3csuo/da^9", r"\4jsuo/mi^10/8", r"\csuo", r"\jsuo", r"\zhi-3"]], 134, 124, .1)


def positions():
    """The left-hand fingers with every hui, and again with tenths."""
    rows = [[shape(f"\\3g/{finger}^{hui}{tenth}")[1:2] for hui in range(1, 14)]
            for tenth in (0, 1) for finger, tenth in zip(("da", "sh", "zh", "mi", "gui"), ("/6", "/3", "/b", "/8", "/4") if tenth else [""] * 5)]
    return grid(rows, 73, 56, .066, edge=14)


def pinches():
    """The fullest characters there are."""
    return grid([[r"\6/da^7||\3/s", r"\7/da^7/6||\6/mi^10/8", r"\4/mi^10/8/zhu||\2/s", r"\5/s|f\3"],
                 [r"\4/da^13/9||\5/zh^12/b", r"\7/sh^9/ch||\4/da^11/4", r"\1/s||\6/da^10/8-s-z9", r"\2/da^8/5|f\7/mi^9/4"]], 236, 226, .15)


def signs():
    """The characters that stand on their own, and the sign for a repeat."""
    names = "yin nao zhu dou jin tui fu tan tuo dai qia zhua fan fanz li sr1 tc3s zhi s-z7-9 x-z10 s/ch-z5-9".split()
    rows = [["\\" + n for n in names[:11]], ["\\" + n for n in names[11:]] + ["]"]]
    return grid(rows, 104, 118, .1)


def assembled():
    """Two drawings that make one character, and five that make a pinch."""
    p = Picture(960, 300)
    scale, y = .2, 205
    upper, lower = (lambda g: (g[1:2], g[0:1]))(shape(r"\7t/da^7/6"))
    for placed, x, colours in ((upper, 125, RED), (lower, 365, BLUE), (lower + upper, 600, [BLUE, RED]),
                               (shape(r"\7/da^7/6||\6/s"), 840, [BLUE, RED, INK, GREEN, PURPLE])):
        left, _, right, _ = bounds(placed)
        p.draw(placed, x - scale * (left + right) / 2, y, scale, colours)
    p.centred("+", 245, 150, .07, "#6b6b73")
    p.centred("=", 482, 150, .07, "#6b6b73")
    p.add(f'<path d="M720 50v200" stroke="{EDGE}"/>')
    return p


def fitted(shrunk):
    """A pinch from the font, or put together from the drawings of large characters, each scaled to the same place."""
    p = Picture(460, 420)
    scale, x, y = .32, 230 - .32 * 545, 300
    whole = shape(r"\7/da^7/6||\6/s")
    large = [shape(r"\7")[0], shape(r"\7t/da^7/6")[1], None, shape(r"\6")[0], shape(r"\7t/s")[1]]
    for (glyph, gx, gy), other in zip([g for g in whole if ink(g[0])], large):
        if not shrunk or other is None:
            p.glyph(glyph, x + gx * scale, y - gy * scale, scale)
            continue
        a, b = ink(glyph), ink(other[0])
        kx, ky = (a[2] - a[0]) / (b[2] - b[0]), (a[3] - a[1]) / (b[3] - b[1])
        p.glyph(other[0], x + scale * (gx + a[0] - b[0] * kx), y + scale * (a[1] - gy - b[1] * ky), scale * kx, INK, scale * ky)
    return p


def strokes():
    """The letter 大 as it is taken apart: three strokes, each with the line that the brush follows."""
    data = json.loads((ROOT / "tools/font/strokes.json").read_text(encoding="utf-8"))["大"]
    p = Picture(960, 268)
    scale = .24

    def stroke(one, x, y, fill, line):
        path = lambda points: "M" + "L".join(f"{x + px * scale:.1f} {y - py * scale:.1f}" for px, py, *_ in points)
        p.add(f'<path d="{path(one["points"])}Z" fill="{fill}"/>')
        if line:
            p.add(f'<path d="{path(one["centre"][::4])}" fill="none" stroke="{RED}" stroke-width="2" stroke-linecap="round"/>')

    for i, one in enumerate(data):
        across = [q[0] for q in one["points"]]
        stroke(one, 130 + 215 * i - scale * (min(across) + max(across)) / 2, 205, "#c9c9cf", True)
    for one in data:
        stroke(one, 690, 205, INK, False)
    return p


def sizes():
    """One line of characters from small to large, with the size in points."""
    texts = [r"\3g/s", r"\6t/da^7/9", r"\zhua", r"\6m/da^5/6", r"\6/da^7||\3/s", r"\li-z7-6/da^9", r"\qia/mi^10", r"\5i", r"\7t/da^9/ch", r"\4/jiu",
             r"\5mg/mi^10", r"\yin", r"\2b/da^7", r"\7/da^7/6||\6/s", r"\4m/sh^8/b", r"\nao", r"\1u/s", r"\6gi/zh^10/8", r"\3d/mi^12",
             r"\5/s|f\3", r"\7z/da^6/2", r"\tui", r"\2t/fa", r"\li-z7-1"]
    p = Picture(960, 470)
    y = 0
    for points in (10, 14, 18, 28, 40, 60):
        size = points * 4 / 3
        y += size * 1.12 + 16
        scale, x = size / 1000, 84
        base = y - .3 * size
        p.draw(shape(str(points)), 22, base, .017, "#6b6b73")
        for text in texts:
            placed = shape(text)
            left, _, right, _ = bounds(placed)
            if x + scale * (right - left) > 940:
                break
            p.draw(placed, x - scale * left, base, scale)
            x += scale * (right - left + 160)
    p.height = round(y + 18)
    p.body[0] = p.body[0].replace('height="469"', f'height="{p.height - 1}"')
    return p


def letters():
    p = Picture(960, 190)
    for i, line in enumerate(["ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz", "0123456789  & ? ! % ( ) # * + = @"]):
        p.standing(line, 480, 62 + i * 50, .046)
    return p


def pictures():
    """File name and SVG of every picture."""
    drawn = {"copybook": copybook(), "jiu-kuang": page(), "strings-and-techniques": strings_and_techniques(), "series": series(), "positions": positions(),
            "pinches": pinches(), "signs": signs(), "assembled": assembled(), "fitted": fitted(False), "shrunk": fitted(True),
            "strokes": strokes(), "sizes": sizes(), "letters": letters()}
    return {name: picture.svg() for name, picture in drawn.items()}
