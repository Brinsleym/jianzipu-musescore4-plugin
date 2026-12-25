// SPDX-License-Identifier: GPL-3.0-only
import { FONT_REPO, REPO, doc } from "../layout.mjs"

const number = n => n.toLocaleString("en")

export default {
    skip: "Skip to the content",
    menu: "Main",
    nav: { font: "The font", guide: "Guide", language: "中文" },
    brinsley: {
        menu: "Brinsley Morrison", back: "Back to brinsleymorrison.com", compositions: "Compositions", blog: "Blog", about: "About me",
        email: "Email", privacy: "Privacy Policy"
    },
    about: "About this project",
    missing: {
        title: "Page not found", description: "This page does not exist.",
        heading: "This page doesn't exist", home: "The plugin", font: "The font"
    },

    home: {
        title: "Jianzipu Notation: guqin tablature for MuseScore Studio 4",
        description: "A free plugin that adds jianzipu, the tablature of the guqin, to MuseScore Studio 4. It has a palette, a popup like the one for dynamics and a brush font of its own.",
        heading: "Write guqin tablature in&nbsp;MuseScore",
        lead: "Jianzipu Notation is a free plugin for MuseScore Studio 4. Put a jianzipu character (<span class=\"kai\">减字</span>) on a note, then pick its string, fingers and position in the popup below it.",
        download: "Download for Windows",
        guide: "Read the guide",
        version: version => `Version ${version}, for MuseScore Studio 4.7 or later`,
        square: "A jianzipu character in a red practice square",
        listen: "Play the note",
        popup: "The plugin's popup",
        try: "This is the plugin's own popup, running in your browser. Whatever you pick shows up in the character and on the guqin.",
        guqin: "A black and red lacquered guqin seen from above, with seven strings and thirteen white dots along the far edge",
        seen: "The guqin as its player sees it. String 1 is the farthest away. The white dots are the thirteen hui, counted from the right.",

        parts: {
            heading: "How to read a character",
            list: [
                ["大", "大", "The left thumb stops the string."],
                ["七九", "七九", "It does so at hui 7 and nine tenths, just before hui 8."],
                ["乚", "挑", "The right index finger plucks outward. 挑 (tiao) is written as this hook."],
                ["六", "六", "All of this happens on string 6."]
            ],
            text: `<p>The hui (<span class="kai">徽</span>) are the dots inlaid along the edge of the guqin. Players count ten steps from each one to the next, so the thumb here is nine tenths of the way from hui 7 to hui 8.</p>
<p>A character says nothing about how long its note lasts. Old handbooks leave the rhythm to whoever plays from them, which is why modern editions print the characters under a staff, and why it helps to have them in a notation program.</p>`
        },

        piece: {
            close: "The strings of the guqin close up, over dark lacquer with fine cracks and white inlaid dots",
            heading: "Eight bars of Jiu Kuang",
            text: `<p>Jiu Kuang (<span class="kai">酒狂</span>, Wine Mad) is attributed to Ruan Ji, who lived in the third century. This is how it begins, written with the plugin and exported from MuseScore.</p>
<p>Press play and your browser works out each pitch from the characters: which string, where the finger stops it, and the tuning C&nbsp;D&nbsp;F&nbsp;G&nbsp;A&nbsp;c&nbsp;d. Only the rhythm is taken from the staff. The sound belongs to this page, the plugin doesn't change how MuseScore plays a score.</p>`,
            play: "Play the eight bars", stop: "Stop",
            score: "The first eight bars of Jiu Kuang on a staff, with a jianzipu character under every note",
            credits: "The characters follow Shenqi Mipu (<span class=\"kai\">神奇秘谱</span>, 1425), with positions in hui and tenths as in modern editions. The rhythm follows Yao Bingyan. Bars 1 to 4 are played twice."
        },

        inside: {
            heading: "Editing in MuseScore",
            text: `<p>The palette sits among MuseScore's own. Drag a character onto a note, or select the note and click the character, and the popup opens below it. What is already chosen is green, and clicking it again takes it away. For a pinch, two buttons switch between its strings.</p>
<p>The characters of a system stand on one line, and a bar gets wider when they need more room. Colours, tooltips, keyboard and undo are MuseScore's.</p>
<p>Scores made with Frank Leng's <a href="https://github.com/franklenglw/Guqin">Guqin JianZiPu Editor</a> still work, and you can change their characters in the popup too.</p>`,
            alt: "MuseScore Studio with a score of Jiu Kuang. The jianzipu palette is on the left, and the popup is open below a pinch in the second bar.",
            caption: "The same score in MuseScore Studio. The popup is open on its page for repeats and phrases."
        },

        palette: {
            heading: "What the palette holds",
            text: "The strings come first, then the right-hand techniques, the signs that stand between notes and the marks for repeats. Point at one or tap it to see what it means.",
            more: "Show the characters under More", less: "Hide the characters under More",
            string: "String #", stop: "."
        },

        signs: {
            heading: "Repeats, as the handbooks write them",
            text: `<p>These are bars 19 and 20 of Jiu Kuang. The <span class="kai corner">「</span> at the top left is where the passage starts, the small circle <span class="kai">。</span> ends the phrase, and <span class="kai">从「再作</span> at the end sends the player back to the <span class="kai corner">「</span>.</p>
<p>All three are on the last page of the popup and can be added to any character. They are only drawn, so MuseScore still needs its own repeat barlines to play the passage twice.</p>`,
            alt: "Two bars of music with repeat barlines. Seven jianzipu characters stand under the notes, the first with a small corner mark and the last with a circle and four tiny characters."
        },

        fontcall: {
            heading: "The brush font behind it",
            text: facts => `The characters are written in Jianzipu Kai, a font made for this plugin. It has ${number(facts.drawings)} drawings and combines them so that a finger, a position, a technique and a string share one square without touching.`,
            link: "See the font"
        },

        install: {
            heading: "Installing it on Windows",
            steps: download => [
                `<a href="${download}">Download the zip</a> and extract it.`,
                "Close MuseScore and double-click <b>Install.cmd</b>. It doesn't need administrator rights.",
                "Open a score. In the <b>Palettes</b> panel, right-click the name of the top palette, choose <b>Load palette…</b> and open <code>Documents\\MuseScore4\\Plugins\\Guqin\\Jianzipu notation.mpal</code>. This is only needed once."
            ],
            text: (lang, coming) => `<p>You need MuseScore Studio 4.7 or later. The plugin has only been tested with 4.7.8 on Windows 10. On macOS and Linux you can <a href="${doc(lang, "installation", "macos-and-linux")}">copy the files by hand</a>, but nobody has reported back on that yet.</p>
<p>Characters can only go on notes, not on rests, and <span class="kai">滚</span> and <span class="kai">短锁</span> are still missing. If something else goes wrong, the <a href="${doc(lang, "installation", "troubleshooting")}">installation page</a> has a list of fixes.</p>${coming && `
<p>The popup and the palette on this page are already from version ${coming}, which isn't out yet. The <a href="${REPO}/blob/main/CHANGELOG.md">changelog</a> lists what the download doesn't have.</p>`}`
        }
    },

    font: {
        title: "Jianzipu Kai: a brush font for guqin tablature",
        description: "The font behind the Jianzipu Notation plugin. Type a spelling and watch it become a jianzipu character, see how the strokes were made, and download the font for your own scores and texts.",
        heading: "Jianzipu Kai, a&nbsp;brush font for guqin tablature",
        lead: "Every character the plugin writes comes from this font. It is a Kaiti laid out like the jianzipu in printed guqin books, and it works without MuseScore too.",
        download: "Download the font",
        source: "Its source on GitHub",
        note: "One TTF file, free under the SIL Open Font License",
        again: "Write this character again",
        strip: "Click a character to see it written again.",

        book: {
            alt: "An open book on a wooden table. Its cream pages are printed with columns of jianzipu in black frames, titled 酒狂. A guqin and a brush lie beside it.",
            heading: "Set like an old handbook",
            text: "These pages hold the opening of Jiu Kuang in columns from right to left. The book is a 3D model, and what is printed on it is set in Jianzipu Kai."
        },

        tester: {
            heading: "Type a character",
            text: "The font turns a short spelling into a character wherever ligatures work, such as LibreOffice Writer or a web page. Change the spelling below or start from one of the examples.",
            label: "Spelling", size: "Size", examples: "Examples",
            names: ["挑 on string 6", "A pinch", "历, a brush", "With a slide", "A longer line"],
            unknown: "The font has no character for this spelling, so it shows the letters.",
            parts: [["\\6", "string 6"], ["t", "挑, the index finger outward"], ["/da", "the left thumb"], ["^7", "hui 7"], ["/9", "and nine tenths"]],
            all: lang => `<a href="${doc(lang, "how-it-works", "how-characters-are-stored")}">All spellings</a>`
        },

        stretch: {
            heading: "Strokes that keep their weight",
            text: "In a pinch, a <span class=\"kai\">五</span> may get about a third of the width it has elsewhere. Squeezing a finished letter into that space makes its upright strokes thin and its ends sharp. Here every stroke has a line that the brush follows. Only the line gets shorter, and the brush mark around it keeps its weight and the shape of its ends.",
            label: "Width of the letter", ours: "Jianzipu Kai", plain: "The same letter, squeezed"
        },

        letters: {
            heading: facts => `${facts.letters} letters in ${facts.strokes} strokes`,
            text: "The strokes come from TW-Kai, a Kaiti published by Taiwan's Ministry of Digital Affairs. These are the letters that were taken apart for them. Point at one or tap it to see it written.",
            write: "Write #"
        },

        built: {
            heading: "One pinch, five drawings",
            text: facts => `<p>Most characters are two drawings, one for the finger and its position and one for the technique with its string. A pinch usually has five: the frame, and a finger and a string on either side of it. The font has ${number(facts.drawings)} drawings and picks the ones that fit together.</p>
<p>The project's tests go through more than 830,000 characters to check that none is missing a part.</p>`,
            list: ["The frame of 撮, two strings at once", "Left middle finger at hui 10.8", "挑 on string 7", "Left thumb at hui 11.6", "勾 on string 2"],
            label: "Pull it apart"
        },

        table: {
            heading: "Eight techniques on seven strings",
            text: "All 56 combinations have a drawing of their own, so the number can use whatever room the technique leaves. <span class=\"kai\">四</span> is narrow beside the hook of <span class=\"kai\">打</span> and wide under <span class=\"kai\">抹</span>.",
            string: n => `String ${n}`
        },

        sizes: {
            heading: "On paper it is small",
            text: "In a score the characters are 18 points, about 6 mm. The first line has that size if your screen shows a centimetre as a centimetre.",
            unit: "pt"
        },

        use: {
            heading: "Using it yourself",
            text: lang => `<p>You can use the font for free, also in scores and books that you sell. If you change it and pass it on, it has to stay under the same <a href="${FONT_REPO}/blob/main/OFL.txt">licence</a>.</p>
<p>On a web page it needs nothing but CSS. Browsers turn the spelling into the character by themselves. The page you are reading uses <a href="/fonts/JianzipuKai.woff2" download>this WOFF2 file</a>.</p>`,
            history: `<p>The brush strokes are from <a href="https://data.gov.tw/dataset/5961">TW-Kai</a> (全字庫正楷體). The Latin letters are from <a href="https://github.com/lxgw/LxgwWenKai">LXGW WenKai</a>, which is based on <a href="https://github.com/fontworks-fonts/Klee">Klee</a>, and its shapes helped to work out where each part goes. The spellings come from Yijun Hu's <a href="https://github.com/Adrakaris/guqin-jianzipu-font">Noto Qin Jianzipu</a>.</p>
<p>The scripts that draw the font are in <a href="${FONT_REPO}">its own repository</a>, together with older versions of it.</p>`
        }
    },

    credits: ({ lang }) => `<div class="prose">
<p>Jianzipu Notation grew out of Frank Leng's <a href="https://github.com/franklenglw/Guqin">Guqin JianZiPu Editor</a> for MuseScore 3 and Yijun Hu's <a href="https://github.com/Adrakaris/guqin-jianzipu-font">Noto Qin Jianzipu</a> font. It is an independent project, not affiliated with or endorsed by MuseScore.</p>
<p>The code is under the GNU GPL v3 and the font under the SIL Open Font License 1.1. Both were made with the help of AI, and so was this page. If a character or an explanation looks wrong, please <a href="${REPO}/issues/new/choose">open an issue</a>.</p>
</div>
<ul>
<li><a href="${REPO}">Plugin on GitHub</a></li>
<li><a href="${FONT_REPO}">Font on GitHub</a></li>
<li><a href="${doc(lang, "usage")}">Guide</a></li>
<li><a href="${doc(lang, "characters")}">All characters</a></li>
<li><a href="${REPO}/blob/main/CHANGELOG.md">Changelog</a></li>
</ul>`
}
