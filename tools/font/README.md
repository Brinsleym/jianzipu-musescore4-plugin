# The font's scripts

[中文](README.zh-CN.md)

These scripts draw Jianzipu Kai, `plugin/Guqin/fonts/JianzipuKai.ttf`. You only need them to change the font.

## Set up

```
pip install fonttools uharfbuzz skia-python skia-pathops numpy scipy shapely
```

Put these fonts into `tools/font/src`. All of them are under the SIL Open Font License:

| File | From | Used for |
| --- | --- | --- |
| `TW-Kai-98_1.ttf`, `TW-Kai-Ext-B-98_1.ttf` | [CNS11643 全字庫正楷體](https://data.gov.tw/dataset/5961) | The brush strokes |
| `LXGWWenKai-Regular.ttf`, `-Medium.ttf`, `-Light.ttf` | [LXGW WenKai](https://github.com/lxgw/LxgwWenKai) | Latin letters, and the layout |

## Build

Run these in `tools/font`. Together they take about seven minutes.

```
python nudge.py      # finds letters that come too close to each other: nudge.json
python build.py      # all drawings: drawings.pickle
python compile.py    # the font: JianzipuKai.ttf
```

Copy the font to `plugin/Guqin/fonts`. Then run `python tools/build-images.py` and `python tests/test-font.py` in the main folder.

`python check.py old.ttf JianzipuKai.ttf` compares two versions and looks for faulty outlines. `python clash.py` measures the distance between every upper and lower block. `python review.py ../../plugin/Guqin/fonts/ShanZiJianZiPu.otf old.ttf JianzipuKai.ttf review` draws the sheets in [review](review).

## How it works

1. **Where things go.** `shapes.py` arranges the parts of all 3,957 drawings, using `jz.py`, `bot.py`, `left.py` and `full.py`. `record.py` keeps the result, one box and one weight for each part, in `layout.json`. Run it only to change the arrangement.
2. **Single strokes.** `strokes.py` takes 56 letters of TW-Kai apart into 195 strokes, along lines set by hand. `tracing.py` finds the centre line of each stroke and saves both in `strokes.json`. Run it only to add a letter or to change how one is taken apart.
3. **Fitting.** `brush.py` stretches the centre lines until the letter fills its box. The mark of the brush around them is scaled to the weight and turned with the line, but never stretched, so entries, shoulders, hooks and tapers keep their form.
4. **Special forms.** `layout.py` says which strokes make up each letter (`RECIPE`) and gives some of them a new course (`BEND`), such as the frame of 勹 for each height.

To judge a change, look at it large and at the size of a score. A stroke that looks fine at one size can be too thin or clogged at the other.
