# SPDX-License-Identifier: GPL-3.0-only
"""Turns the finished pictures into the sizes that the website loads.

    python website/tools/images.py <folder with top.png, close.png and book.png> <page 1 of the score as PNG, 432 dpi>

The first three come from guqin.py, see the README. The score is not in this repository; without it the
pictures of the score stay as they are.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "website/public/img"
INK = (27, 23, 20)


def save(image, name, widths, **options):
    for width in widths:
        small = image.resize((width, round(image.height * width / image.width)), Image.LANCZOS) if width != image.width else image
        file = OUT / f"{name}-{width}.webp"
        small.save(file, "WEBP", method=6, **options)
        print(f"{file.name}: {small.width} x {small.height}, {file.stat().st_size // 1024} KB")


def shadow(render):
    """Adds a soft shadow below the guqin, and the room around it that strings.js and home.mjs count on."""
    k, pad = render.width / 1600, round(70 * render.width / 1600)
    shape, dark = (Image.new("L", (render.width + 2 * pad, render.height + 2 * pad)) for _ in range(2))
    shape.paste(render.getchannel("A"), (pad, pad))
    for blur, down, depth in ((2.5, 2, .42), (9, 9, .34), (26, 26, .26)):
        layer = ImageChops.offset(shape, 0, round(down * k)).filter(ImageFilter.GaussianBlur(blur * k))
        dark = ImageChops.screen(dark, layer.point(lambda v: round(v * depth)))
    out = Image.new("RGBA", shape.size, (24, 14, 10, 255))
    out.putalpha(dark)
    top = Image.new("RGBA", shape.size)
    top.paste(render, (pad, pad))
    out.alpha_composite(top)
    return out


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
    renders = Path(sys.argv[1])
    OUT.mkdir(parents=True, exist_ok=True)
    if (renders / "top.png").exists():
        save(shadow(Image.open(renders / "top.png").convert("RGBA")), "guqin", (2880, 1920, 1280), quality=86, alpha_quality=90)
    for name in ("close", "book"):
        if (renders / f"{name}.png").exists():
            save(Image.open(renders / f"{name}.png").convert("RGB"), name, (2400, 1600, 960), quality=84)
    images = ROOT / "docs/images"
    save(Image.open(images / "jiu-kuang-popup.png").convert("RGB"), "musescore", (1344, 840), quality=92)
    save(Image.open(images / "jiu-kuang-signs.png").convert("RGB"), "signs", (Image.open(images / "jiu-kuang-signs.png").width,), lossless=True)
    if len(sys.argv) > 2:
        score(sys.argv[2])


if __name__ == "__main__":
    main()
