# SPDX-License-Identifier: GPL-3.0-only
"""Turns the finished pictures into the sizes that the website loads.

    python website/tools/images.py <folder with player.png and book.png> <page 1 of the score as PNG, 432 dpi>

The README says where the first two come from. Pictures that are not in the folder stay as they are, and so do
those of the score, which is not in this repository.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "website/public/img"
INK = (27, 23, 20)


def save(image, name, widths, **options):
    for width in widths:
        small = image.resize((width, round(image.height * width / image.width)), Image.LANCZOS) if width != image.width else image
        file = OUT / f"{name}-{width}.webp"
        small.save(file, "WEBP", method=6, **options)
        print(f"{file.name}: {small.width} x {small.height}, {file.stat().st_size // 1024} KB")


def score(page):
    """The first two lines of the score, as ink on nothing."""
    grey = np.array(Image.open(page).convert("L"))
    scale = grey.shape[1] / 595.44
    for name, top, bottom in (("score-1", 156, 259), ("score-2", 294, 390)):
        part = grey[round(top * scale):round(bottom * scale), round(36 * scale):round(560 * scale)]
        ink = np.empty((*part.shape, 4), np.uint8)
        ink[..., :3] = INK
        ink[..., 3] = 255 - part
        save(Image.fromarray(ink, "RGBA"), name, (2620, 1310), lossless=True)


def main():
    folder = Path(sys.argv[1])
    OUT.mkdir(parents=True, exist_ok=True)
    if (folder / "player.png").exists():
        # The strip with the hand and the incense burner, without the mark in the corner below it
        save(Image.open(folder / "player.png").convert("RGB").crop((0, 278, 1920, 1190)), "player", (1920, 1280, 800), quality=84)
    if (folder / "book.png").exists():
        save(Image.open(folder / "book.png").convert("RGB"), "book", (2400, 1600, 960), quality=84)
    images = ROOT / "docs/images"
    save(Image.open(images / "jiu-kuang-popup.png").convert("RGB"), "musescore", (1344, 840), quality=92)
    save(Image.open(images / "jiu-kuang-signs.png").convert("RGB"), "signs", (Image.open(images / "jiu-kuang-signs.png").width,), lossless=True)
    if len(sys.argv) > 2:
        score(sys.argv[2])


if __name__ == "__main__":
    main()
