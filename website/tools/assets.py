# SPDX-License-Identifier: GPL-3.0-only
"""Makes what the website shows from the font: run it after every change to the font.

    pip install -r website/tools/requirements.txt
    python website/tools/assets.py

It writes src/data/*.json (strokes that write themselves) and public/fonts/JianzipuKai.woff2.
Everything else on the website is live text in the font, so it follows by itself.
"""
import json

import numpy as np
from fontTools.ttLib import TTFont

import writing
from showcase import bounds
from writing import ROOT, brush, drawing, layout

SITE = ROOT / "website"

# Characters that write themselves
WRITTEN = {
    "tiao": r"\6t/da^7/9", "mogou": r"\5mg/mi^10", "cuo": r"\7/da^7/6||\6/s", "li": r"\li-z7-6/da^9",
    "san": r"\3g/s", "qia": r"\qia/mi^10", "slide": r"\6t/da^7-s-z6-4", "full": r"\7t/zh^10/8||\2g/da^11/6",
}
# The left hand is written before the right hand, and the frame of a pinch before its halves
ORDER = {"cuo": 0, "fcuo": 0, "fa": 1, "l": 1, "lh": 1, "b": 2, "h": 2, "li": 2, "sg": 2, "sl": 3}
FRAME = "曰日一丨"
# Letters whose strokes are kept in another order than the one in which they are written
WRITTEN_AS = {"隹": (0, 1, 6, 2, 3, 4, 7, 5), "艮": (1, 2, 3, 0, 4, 5), "声": (0, 3, 1, 2)}
# Strokes for the slider that stretches a letter
STRETCHED, HIGH, STEPS = "五", 400, 25


def box(text):
    """Left, top, right, bottom of the ink."""
    left, top, right, bottom = bounds([p for p in drawing.shape(text) if drawing.commands(p[0])])
    return [round(left), round(top), round(right), round(bottom)]


def character(text):
    """The strokes in the order in which a person writes them. p numbers the drawings in that order."""
    strokes, ink = writing.strokes(text), box(text)
    middle = (ink[0] + ink[2]) / 2
    pinch = any("cuo" in s["drawing"] for s in strokes)

    def turn(s):
        rank = ORDER[s["drawing"].split(".")[0]]
        right = pinch and rank and s["x"] > middle      # the right half of a pinch comes after the left one
        return (rank > 0, right, rank, s["part"], 0 if rank else FRAME.find(s["letter"]))

    strokes.sort(key=turn)
    parts = list(dict.fromkeys(s["part"] for s in strokes))
    return {"text": text, "box": ink,
            "strokes": [{"d": s["d"], "l": s["l"], "w": s["w"], "n": s["letter"], "p": parts.index(s["part"])} for s in strokes]}


def letters():
    """The 56 letters of TW-Kai that were taken apart, each stroke with its line."""
    out = {}
    for name, strokes in brush.DATA.items():
        found = []
        for i in WRITTEN_AS.get(name, range(len(strokes))):
            s = strokes[i]
            q = np.array(s["points"], float)
            # The outline is dense enough for straight lines between its curve points
            step = max(1, len(q) // 90)
            points = q[::step, :2]
            line = np.array(s["centre"], float)
            half = np.hypot(*(q[:, :2] - q[:, 2:4]).T).max()
            found.append({"d": "M" + "L".join(f"{round(x)} {-round(y)}" for x, y in points) + "z",
                          "l": writing.polyline(line, 0, 0, half * .9), "w": round(half * 2.3)})
        out[name] = found
    return out


def stretched():
    """One letter in ever wider boxes: strokes laid out anew, and the first drawing simply stretched."""
    frames = []
    for w in np.linspace(240, 840, STEPS):
        frames.append({"w": round(w), "strokes": [{"d": writing.path(p, on, 0, 0), "l": writing.polyline(line, 0, 0, 0)}
                                                  for (p, on), line in writing.lay(STRETCHED, round(w), HIGH, 56, False)]})
    return {"height": HIGH, "frames": frames}


def save(name, data):
    file = SITE / "src/data" / f"{name}.json"
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
    print(f"{file.relative_to(ROOT)}: {file.stat().st_size // 1024} KB")


def main():
    save("writing", {name: character(text) for name, text in WRITTEN.items()})
    save("letters", letters())
    save("stretch", stretched())
    font = TTFont(ROOT / "plugin/Guqin/fonts/JianzipuKai.ttf", recalcTimestamp=False)
    save("facts", {"drawings": len(layout.LAY), "strokes": sum(map(len, brush.DATA.values())), "letters": len(brush.DATA)})
    font.flavor = "woff2"
    (SITE / "public/fonts").mkdir(parents=True, exist_ok=True)
    font.save(SITE / "public/fonts/JianzipuKai.woff2")


if __name__ == "__main__":
    main()
