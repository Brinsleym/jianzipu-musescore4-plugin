# SPDX-License-Identifier: GPL-3.0-only
"""Reads the drawn characters out of the font, for the scripts that make the documentation's images."""
from pathlib import Path

import uharfbuzz as hb

ROOT = Path(__file__).resolve().parent.parent
FONT = hb.Font(hb.Face(hb.Blob.from_file_path(ROOT / "plugin/Guqin/fonts/JianzipuKai.ttf")))


def shape(text):
    """The glyphs that the font draws for a text, each with its place: (glyph, x, y)."""
    buffer = hb.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    hb.shape(FONT, buffer)
    placed, x = [], 0
    for info, position in zip(buffer.glyph_infos, buffer.glyph_positions):
        placed.append((info.codepoint, x + position.x_offset, position.y_offset))
        x += position.x_advance
    return placed


def commands(glyph):
    """The outline of a glyph as (letter, coordinates), y upwards."""
    found = []
    pen = hb.DrawFuncs()
    pen.set_move_to_func(lambda x, y, _: found.append(("M", (x, y))))
    pen.set_line_to_func(lambda x, y, _: found.append(("L", (x, y))))
    pen.set_cubic_to_func(lambda *a: found.append(("C", a[:6])))
    pen.set_quadratic_to_func(lambda *a: found.append(("Q", a[:4])))
    pen.set_close_path_func(lambda _: found.append(("Z", ())))
    FONT.draw_glyph(glyph, pen, None)
    return found


def outline(text):
    """The drawn character as SVG path data (y downwards) and its bounds."""
    data, points = [], []
    for glyph, x, y in shape(text):
        for command, coordinates in commands(glyph):
            moved = [(px + x, -(py + y)) for px, py in zip(coordinates[::2], coordinates[1::2])]
            points.extend(moved)
            data.append(command + " ".join(f"{px:g} {py:g}" for px, py in moved))
    xs, ys = zip(*points)
    return "".join(data), (min(xs), min(ys), max(xs), max(ys))
