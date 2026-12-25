# 字体脚本说明

[English](README.md)

这些脚本用来画 Jianzipu Kai，也就是 `plugin/Guqin/fonts/JianzipuKai.ttf`。只有要改字体时才用得到。

## 准备

```
pip install fonttools uharfbuzz skia-python skia-pathops numpy scipy shapely
```

把下面的字体放进 `tools/font/src`。它们都采用 SIL 开放字体许可证：

| 文件 | 来源 | 用途 |
| --- | --- | --- |
| `TW-Kai-98_1.ttf`、`TW-Kai-Ext-B-98_1.ttf` | [CNS11643 全字庫正楷體](https://data.gov.tw/dataset/5961) | 毛笔笔画 |
| `LXGWWenKai-Regular.ttf`、`-Medium.ttf`、`-Light.ttf` | [霞鹜文楷](https://github.com/lxgw/LxgwWenKai) | 拉丁字母，以及部件的布局 |

## 生成字体

在 `tools/font` 里依次运行，一共大约要七分钟。

```
python nudge.py      # 找出离得太近的字：nudge.json
python build.py      # 画出所有图块：drawings.pickle
python compile.py    # 生成字体：JianzipuKai.ttf
```

把生成的字体复制到 `plugin/Guqin/fonts`，再回到主文件夹运行 `python tools/build-images.py` 和 `python tests/test-font.py`。

`python check.py old.ttf JianzipuKai.ttf` 会比较两个版本，并找出有毛病的轮廓。`python clash.py` 测量每个上半部分和下半部分之间的距离。`python review.py ../../plugin/Guqin/fonts/ShanZiJianZiPu.otf old.ttf JianzipuKai.ttf review` 会画出 [review](review) 里的对照图。

## 工作过程

1. 布局。`shapes.py` 借助 `jz.py`、`bot.py`、`left.py` 和 `full.py`，排好全部 5,202 个图块里的部件。`record.py` 把结果存进 `layout.json`，每个部件记一个方框和一个粗细。只有要改布局时才需要运行它。
2. 单笔。`strokes.py` 沿着手工定下的线，把全字庫正楷體的 62 个字拆成 224 笔。`tracing.py` 找出每一笔的中心线，和笔画一起存进 `strokes.json`。只有要加新字，或者要换一种拆法时才需要运行它。
3. 填满方框。`brush.py` 拉伸中心线，直到整个字填满它的方框。中心线周围的笔形按粗细缩放，跟着线转向，但不会被拉长，所以起笔、转折、钩和笔锋都能保持原样。
4. 特殊写法。`layout.py` 写明每个字由哪些笔画组成（`RECIPE`），还给其中一些笔画定了新的走向（`BEND`），比如不同高度的勹的外框。

判断改动好不好，要放大看，也要按乐谱里的实际大小看。有的笔画在一种大小下没问题，换一种大小就会太细，或者糊成一团。
