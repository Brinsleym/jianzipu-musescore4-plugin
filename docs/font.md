# The font

[中文](font.zh-CN.md)

![Four large characters in the red squares of a copybook](images/font/copybook.svg)

Every character the plugin writes comes from Jianzipu Kai, a font made for this project. It is a brush Kaiti, laid out like the jianzipu in printed guqin books. The pictures here are drawn from the font file and are all SVGs, so you can open one and zoom in on the brush ends.

The four characters above are 挑 on string 6 with the left thumb at hui 7.9, 抹勾 on string 5 with the ring finger at hui 10, a pinch of strings 7 and 6, and 历 across strings 7 and 6.

## A page of music

These are the first ten bars of *Jiu Kuang* (酒狂), in columns from right to left like an old handbook. The [README](../README.md#demo) has the same opening under a staff in MuseScore.

![Six full columns of jianzipu and a shorter one on cream paper, read from right to left, ending with the sign for a repeat](images/font/jiu-kuang.svg)

## Strings and techniques

勾, 挑, 抹, 剔, 擘, 托, 打 and 摘 run across the top, and the seven strings down the side. All 56 combinations have a drawing of their own, so the number can use whatever room the technique leaves. 四 is narrow beside the hook of 打 and wide under 抹.

![A table of the eight right-hand techniques with each of the seven strings](images/font/strings-and-techniques.svg)

## Several sounds

拂, 蠲, 长锁 and 急锁 each stand for several sounds. They are in the first four rows, again with the seven strings. The last row has 拂 from string 1 to string 3, 蠲 on two strings, 长锁 and 急锁 under a position and as small signs, and the sign 至 with a string.

![拂, 蠲, 长锁 and 急锁 with each of the seven strings, and seven longer forms](images/font/series.svg)

## Fingers and positions

大 is the left thumb, 亻 the index finger, 中 the middle finger and 夕 the ring finger. ⻊ is 跪, the ring finger bent so that the back of its last joint presses the string. The upper five rows go from hui 1 to hui 13. The lower five add tenths: 六 (6), 三 (3), 半 (a half), 八 (8) and 四 (4).

![The five left-hand fingers with hui 1 to 13, first alone and then with tenths](images/font/positions.svg)

## Pinches

A pinch is only a little wider than a single character, but it can hold two strings, two fingers and two positions with tenths. The font has a separate set of narrow drawings for each side. The last character in each row is a 反撮.

![Eight pinches, some with a slide or a tone sign](images/font/pinches.svg)

## Signs

These stand between the notes, such as 吟, 猱 and 撞. After them come three slides on their own, 上七九, 下十 and 绰上五九, which stand under the note that the slide reaches. The last one is 从「再作, which sends the player back to the 「. Their names and meanings are in the [character reference](characters.md#signs-of-their-own).

![The eighteen signs that stand alone, three slides, and the sign for a repeat](images/font/signs.svg)

## How a character is made

Most characters are two drawings, one for the finger and its position and one for the technique with its string. A pinch usually has five. The font contains 4,758 drawings and picks the ones that fit together. The project's tests go through more than 830,000 characters to check that none of them is missing a part.

![The upper and the lower drawing of one character, the two together, and a pinch with its five drawings in different colours](images/font/assembled.svg)

The strokes are from TW-Kai, a Kaiti font published by Taiwan's Ministry of Digital Affairs. 61 of its letters were taken apart into 217 single strokes, and each stroke was given a line that the brush follows, drawn in red below.

![The three strokes of da, each with a red line along its middle, and the finished letter](images/font/strokes.svg)

When a stroke has to fit a small space, only that line is stretched or shortened. The brush mark around it is scaled to the right weight and keeps its shape. In the right-hand picture below, large drawings were shrunk into the same places instead, and 七 and 六 come out too thin for the frame around them.

| From the font | Large drawings, shrunk |
|:---:|:---:|
| <img src="images/font/fitted.svg" width="400" alt="A pinch in which all strokes have a similar weight"> | <img src="images/font/shrunk.svg" width="400" alt="The same pinch with thinner strokes in the two numbers at the bottom"> |

The [guide to the font's scripts](../tools/font/README.md) explains all the steps.

## Sizes

The numbers are points. Characters from the palette are 18 points.

![The same line of characters in six sizes from 10 to 60 points](images/font/sizes.svg)

## Letters and digits

Latin letters, digits and punctuation are from [LXGW WenKai](https://github.com/lxgw/LxgwWenKai). The full stop and the square brackets are missing here because the font uses them for 。, 「 and 从「再作.

![The Latin alphabet in capitals and small letters, the digits and some punctuation](images/font/letters.svg)

## Using it in other programs

You can download [JianzipuKai.ttf](https://github.com/Brinsleym/jianzipu-musescore4-plugin/raw/main/plugin/Guqin/fonts/JianzipuKai.ttf) and use it without MuseScore, for example in a text about guqin music. It works in programs that support ligatures, and has been tried in LibreOffice Writer and in web pages in Chromium. There's no popup there, so you type a short spelling and the font turns it into a character. `\6t/da^7/9` becomes the first character on this page. The spellings are listed in [How it works](how-it-works.md#how-characters-are-stored).

The font is under the [SIL Open Font License 1.1](../plugin/Guqin/fonts/OFL.txt). You can use it for free, also in scores and books that you sell. If you change the font and pass it on, it has to stay under the same license.
