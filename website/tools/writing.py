# SPDX-License-Identifier: GPL-3.0-only
"""The single brush strokes of a character, in the order in which they are written, for the website.

The font keeps each drawing as one outline. tools/font/ still knows the strokes it was made of, so they are laid out
again here and put where the font puts the drawing. Needs no source fonts, only strokes.json and layout.json.
"""
import functools
import sys
import types

import numpy as np

ROOT = __import__("pathlib").Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/font")]
# tw.py opens the source fonts as soon as it is imported. Nothing here needs what it reads from them
sys.modules["tw"] = types.SimpleNamespace(contours=None, flat=None, corners=None)

import brush  # noqa: E402
import drawing  # noqa: E402
import layout  # noqa: E402

LSB, WIDE, PINCH, HALF = 45, 840, 1000, 430         # as in tools/font/compile.py
ADVANCE, HALF_RIGHT = WIDE + 2 * LSB, PINCH - HALF - (PINCH + 2 * LSB)


@functools.lru_cache(None)
def lay(name, w, h, t, flat):
    """brush.lay, with the centre line of every stroke beside its outline."""
    outlines, _ = brush.lay(name, w, h, t, flat)
    if name == "。":
        return [(o, None) for o in outlines]
    strokes, lines, span = brush.letter(name)
    # The same search for the size as in brush.lay, but only its result is needed: the outline tells where each line went
    found = []
    for (points, on), stroke, (_, line) in zip(outlines, strokes, lines):
        lo, hi = points.min(0), points.max(0)
        a, b = line.min(0), line.max(0)
        found.append(((points, on), (line, a, b, lo, hi)))
    # Lines share one scale. Fit it to the boxes of all outlines at once
    A, B = np.vstack([l for _, l in lines]), np.vstack([p for p, _ in outlines])
    out = []
    for (points, on), (line, a, b, lo, hi) in found:
        size = np.maximum(b - a, 1e-6)
        inset = min(t * .5, *(np.maximum(hi - lo, 1) * .5))
        scaled = (line - a) / size
        flat_axis = (b - a) < .02
        placed = lo + inset + scaled * np.maximum(hi - lo - 2 * inset, 0)
        placed[:, flat_axis] = ((lo + hi) / 2)[flat_axis]
        out.append(((points, on), placed))
    return out


def names():
    """The drawing behind each glyph of the font, and how far compile.py moved it to the right."""
    found, order = {}, 2 + 95                       # .notdef, none and the letters come first
    for name in layout.LAY:
        kind = name.split(".")[0]
        if kind == "m":
            continue
        if kind == "l" or name in ("fa.top", "fa.up", "t.ch", "t.zhu"):
            found[order] = name, LSB - ADVANCE
        elif kind == "sl":
            found[order] = name, 0
        else:
            found[order] = name, LSB
        order += 1
        if kind in ("h", "lh", "fa"):
            found[order] = name, LSB + HALF_RIGHT
            order += 1
    return found


NAMES = names()
MARKS = {"[": ("m.start", LSB - 20), ".": ("m.stop", LSB + 20), "]": ("m.end", LSB + 15)}


def path(points, on, dx, dy):
    """An outline of lines and quadratic curves as SVG path data, y downwards."""
    p = [(round(x + dx), -round(y + dy)) for x, y in points]
    n, first = len(p), int(np.nonzero(on)[0][0])
    data, at, i = [f"M{p[first][0]} {p[first][1]}"], p[first], first + 1
    step = lambda q: f"{q[0] - at[0]} {q[1] - at[1]}"
    while i <= first + n:
        j = i % n
        if on[j]:
            if i < first + n:
                data.append("l" + step(p[j]))
                at = p[j]
            i += 1
        else:
            end = p[(i + 1) % n]
            data.append(f"q{step(p[j])} {step(end)}")
            at = end
            i += 2
    return "".join(data).replace(" -", "-") + "z"


def polyline(line, dx, dy, reach):
    """The centre line, made longer at both ends so that a wide pen covers the brush ends."""
    line = line + (dx, dy)
    for end, inner in ((0, 6), (-1, -7)):
        d = line[end] - line[inner]
        d = d / max(np.hypot(*d), 1e-6)
        line = np.vstack([line[:1] + d * reach, line]) if end == 0 else np.vstack([line, line[-1:] + d * reach])
    keep = np.r_[0, np.arange(1, len(line) - 1, max(1, len(line) // 12)), len(line) - 1]
    return "M" + "L".join(f"{round(x)} {-round(y)}" for x, y in line[np.unique(keep)])


def strokes(text):
    """The strokes of a spelling: outline (d), pen line (l) and pen width (w), and where they come from: which of the
    glyphs (part), its drawing, the letter in it, and the middle of the stroke (x)."""
    out = []
    for part, (glyph, gx, gy) in enumerate(p for p in drawing.shape(text) if drawing.commands(p[0])):
        if glyph not in NAMES:
            raise KeyError(f"glyph {glyph} of {text} is not a drawing")
        name, dx = NAMES[glyph]
        for letter, box, weight, flat in layout.parts(name):
            x0, y0, x1, y1 = box
            size = brush.size(letter, box, weight, flat)
            x, y = gx + dx + x0, gy + ((y0 + y1) / 2 if flat else y0)
            for (points, on), line in lay(*size):
                if line is None:
                    continue
                width = max(60, 2.6 * weight)
                out.append({"d": path(points, on, x, y), "l": polyline(line, x, y, weight * .7), "w": round(width),
                            "part": part, "letter": letter.split(".")[0], "drawing": name, "x": x + float(points[:, 0].mean())})
    return out
