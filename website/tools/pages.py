# SPDX-License-Identifier: GPL-3.0-only
"""The two printed pages of the open book, for book.py. Needs rsvg-convert and LXGW WenKai TC for the title.

    python website/tools/pages.py <folder> [text file with the spellings]

Without a file it sets the ten bars of 酒狂 that the font page in docs/ shows, which fill the right page. A # starts
a heading, on a line of its own. The picture on the website has more of the piece than this repository holds.
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from showcase import JIU_KUANG, Picture, bounds, ink, shape  # noqa: E402

INK = "#17130f"
WIDE, HIGH, EDGE, TOP, BOTTOM = 1000, 1500, 70, 130, 90


def leaf(items, columns=6, scale=.092):
    """One page: a double frame and ruled columns, read from right to left. Returns it and how much text it took."""
    inner, tall = WIDE - 2 * EDGE, HIGH - TOP - BOTTOM
    step = inner / columns
    p = Picture(WIDE, HIGH, "none", "none")
    p.body.clear()
    rules = "".join(f"M{EDGE + i * step:.1f} {TOP}v{tall}" for i in range(1, columns))
    p.add(f'<rect x="{EDGE - 14}" y="{TOP - 14}" width="{inner + 28}" height="{tall + 28}" fill="none" stroke="{INK}" stroke-width="9"/>'
          f'<path d="M{EDGE} {TOP}h{inner}v{tall}h{-inner}z{rules}" fill="none" stroke="{INK}" stroke-width="2.2"/>')
    column, y, used = 0, TOP + 30, 0
    middle = lambda: EDGE + inner - (column + .5) * step
    for text in items:
        if text.startswith("#"):
            if y > TOP + 40:
                column, y = column + 1, TOP + 30
            if column >= columns:
                break
            size = step * .62
            for letter in text[1:]:
                p.add(f'<text x="{middle():.1f}" y="{y + size * .86:.1f}" text-anchor="middle" font-family="LXGW WenKai TC" '
                      f'font-weight="700" font-size="{size:.0f}" fill="{INK}">{letter}</text>')
                y += size * 1.12
            y += 30
            if len(text) > 2:           # a title has a column to itself, a number does not
                column, y = column + 1, TOP + 30
            used += 1
            continue
        placed = [g for g in shape(text) if ink(g[0])]
        body = placed[text.startswith("[") and len(text) > 1:len(placed) - text.endswith(".")]
        left, top, right, bottom = bounds(body)
        height = (bottom - top) * scale
        if y + height > HIGH - BOTTOM - 22:
            column, y = column + 1, TOP + 30
        if column >= columns:
            break
        # A circle or a corner mark beside the character stays clear of the ruled line
        x, room = -scale * (left + right) / 2, step / 2 - 6
        wide = bounds(placed)
        x -= max(0, x + scale * wide[2] - room) + min(0, x + scale * wide[0] + room)
        p.draw(placed, middle() + x, y - top * scale, scale, INK)
        y += height + 27
        used += 1
    return p.svg(), used


def paper(printed, seed):
    """Ink on old paper: a warm tone with soft stains and fine fibres."""
    page = Image.open(printed).convert("RGBA")
    noise = np.random.default_rng(seed)
    tone = np.ones((page.height, page.width))
    for cells, depth in ((6, .035), (40, .02), (page.width // 3, .02)):
        spots = Image.fromarray(noise.integers(0, 256, (cells * 3 // 2, cells), np.uint8)).resize(page.size, Image.BICUBIC)
        tone += (np.asarray(spots.filter(ImageFilter.GaussianBlur(1)), float) / 255 - .5) * 2 * depth
    sheet = np.clip(tone[..., None] * (232, 218, 189), 0, 255).astype(np.uint8)
    out = Image.fromarray(sheet)
    out.paste(page.convert("RGB"), (0, 0), page.getchannel("A"))
    return out


def main():
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    text = Path(sys.argv[2]).read_text(encoding="utf-8").split() if len(sys.argv) > 2 else ["#酒狂", "#一", *JIU_KUANG]
    for name in ("leafR", "leafL"):
        svg, used = leaf(text)
        text = text[used:]
        (folder / f"{name}.svg").write_text(svg, encoding="utf-8")
        subprocess.run(["rsvg-convert", "-w", "2400", "-o", folder / f"{name}.png", folder / f"{name}.svg"], check=True)
        paper(folder / f"{name}.png", len(text)).save(folder / f"{name}.jpg", quality=93)


if __name__ == "__main__":
    main()
