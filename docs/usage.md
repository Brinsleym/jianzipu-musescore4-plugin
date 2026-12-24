# User guide

- [The palette](#the-palette)
- [The popup](#the-popup)
- [Pinches](#pinches)
- [Slides](#slides)
- [Li and san ru yi](#li-and-san-ru-yi)
- [Changing and deleting](#changing-and-deleting)
- [Spacing](#spacing)
- [Sung words](#sung-words)
- [Keyboard](#keyboard)

## The palette

<img src="images/palette.png" width="377" alt="The Jianzipu notation palette: strings, techniques and signs">

| Rows | Contents |
|---|---|
| 1 | Strings 一 to 七 |
| 2 and 3 | The eight right-hand techniques, then 历, 撮, 反撮, 掐撮三声, 散如一, 泛起 and 泛止 |
| 4 and 5 | Left-hand signs such as 吟, 猱, 进 and 退 |

Rest the mouse on a character to see its name and meaning. The rows wrap differently if your panel is wider or narrower.

There are two ways to add a character:

- **Drag** it onto a note.
- **Select** a note, then **click** the character.

Click **More** for 77 ready-made characters: every technique, single and combined, on every string. Select a note first and then click one of them.

<img src="images/more.png" width="560" alt="The More panel with every technique on every string">

## The popup

<img src="images/popup.png" width="514" alt="The popup under a character, with the tooltip for tiao">

The popup opens under a character when you add or select it. Green marks what the character already has. Click another choice to replace it, or click the green one again to remove it. The string always stays.

The title says what a page is for. For a character on a string, the arrows go through these pages:

| Page | Choices |
|---|---|
| Right hand | 勾 挑 抹 剔 擘 托 打 摘 |
| Combined | 抹挑, 抹勾, 勾剔, and the pinches 撮 and 反撮 |
| Left hand | 散 (open), 大, 食, 中, 名, 就 (stay) |
| Hui | 徽 1 to 徽 13, and 外 |
| Tenths past the hui | 分 1 to 分 9, and 半. This page appears once you choose a hui |
| Tone and slide | 泛, 绰, 注, then 上 and 下 |
| String | 一 to 七 |

If you start with a technique from the palette instead of a string, the strings come first. A sign such as 吟 shows the other signs, so you can swap it.

All names and meanings are in the [character reference](characters.md).

## Pinches

<img src="images/pinch.png" width="514" alt="The popup under a pinch, with the Left string and Right string buttons and all 13 hui">

1. Build the first string, for example 勾 on string 6.
2. On the **Combined** page, choose 撮 or 反撮.
3. The popup adds a second string and shows the string page. Choose the string you want.

You can also start with 撮 or 反撮 from the palette. Choose the left string, then the right one.

**Left string** and **Right string** at the top of the popup choose which half you change. Each half has its own string, technique, finger, hui, tenths, tone and slide.

Choose the green pinch again to go back to one string.

## Slides

Choose 上 or 下 on the tone and slide page. More pages then follow for the hui and tenths where the slide ends. You can leave those out.

## Li and san ru yi

- **历** asks for its first and last string.
- **散如一** asks for its string.

## Changing and deleting

- **Change:** select the character and use the popup.
- **Move:** drag it, as with any text in MuseScore.
- **Delete:** select it and press <kbd>Delete</kbd>.
- **Undo:** <kbd>Ctrl</kbd>+<kbd>Z</kbd> takes back one choice at a time.

Clicking a selected character again opens MuseScore's text editor, which shows its own toolbar. Press <kbd>Esc</kbd> to return to the popup.

Scores made with the Guqin JianZiPu Editor can hold several characters in one text, one per line. The popup changes the last one.

## Spacing

All characters of a system stand on one line, below the lowest note. Bars widen when the characters need more room. A second character on the same note goes on a line below the first.

Characters are lyrics to MuseScore, so its lyrics settings move them. Choose **Format > Style > Lyrics** and change the margins there.

The first character you add to a score changes two of those settings. It turns off **Align verse numbers** and raises **Min. margin to current staff** to 2.5 sp, so that characters are centred and tall pinches stay clear of low notes. If your score also has numbered verses, their numbers no longer hang to the left of the words.

Characters made with version 1.0 follow the height of each note. Select one of them to line up all characters of the score.

## Sung words

Select a note and press <kbd>Ctrl</kbd>+<kbd>L</kbd> as usual. The words go on their own line below the characters. If the words are there first, the characters go below the words.

## Keyboard

With the popup open:

| Key | Action |
|---|---|
| <kbd>Tab</kbd> | Go into the popup |
| <kbd>←</kbd> <kbd>→</kbd> | Go to the previous or next choice, and on to the next page |
| <kbd>↑</kbd> <kbd>↓</kbd> | Go to the other row |
| <kbd>Enter</kbd> | Choose |
| <kbd>Esc</kbd> | Close the popup |
