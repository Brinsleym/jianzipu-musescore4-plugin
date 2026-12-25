// SPDX-License-Identifier: GPL-3.0-only
import { REPO, doc, font, grid, picture } from "../layout.mjs"

export const name = "home", path = "/"

// The guqin with a drawing layer. The numbers fit the camera of tools/guqin.py
const guqin = (context, alt, eager) => `<div class="qin">${picture(context, "guqin", [1920, 1280, 2880], { alt, width: 2880, height: 733, sizes: "(max-width: 900px) 900px, 100vw", eager })}<svg viewBox="-0.797 -1.727 13.594 3.454" preserveAspectRatio="none" aria-hidden="true"></svg></div>`

// One part of a character in red, the others in grey
function part(strokes, letters) {
    const draw = (wanted, className) => `<path class="${className}" d="${strokes.filter(s => letters.includes(s.n) === wanted).map(s => s.d).join("")}"/>`
    return `<svg viewBox="-750 -750 1500 1500" aria-hidden="true">${grid()}<g transform="translate(-465 300)">${draw(false, "rest")}${draw(true, "this")}</g></svg>`
}

// The two lines of the score, each cut in the middle so that a phone can show the halves below each other
const LINES = [
    { top: 156, bottom: 259, cut: 320.8 },
    { top: 294, bottom: 390, cut: 313.6 }
]

function score(context) {
    const left = 36, right = 560
    return LINES.map(({ top, bottom, cut }, line) => `<div class="line">${[[left, cut], [cut, right]].map(([from, to]) =>
        `<div class="strip" data-line="${line}" data-from="${from}" data-to="${to}" data-top="${top}" data-bottom="${bottom}" style="--wide:${(to - from).toFixed(1)};--high:${bottom - top};--all:${((right - left) / (to - from) * 100).toFixed(3)}%;--shift:${((left - from) / (to - from) * 100).toFixed(3)}%">${
            picture(context, `score-${line + 1}`, [1310, 2620], { alt: "", width: 2620, height: line ? 479 : 515, sizes: "(max-width: 800px) 185vw, 1320px" })}</div>`).join("")}</div>`).join("\n")
}

export function render(t, context) {
    const { chinese, coming, lang, version, writing } = context
    const h = t.home, tiao = writing.tiao
    const meanings = lang === "zh" ? chinese : {}
    const used = Object.fromEntries(Object.entries(meanings).filter(([key]) => key.length < 90))
    const words = { writing: tiao.strokes, meanings: used, string: h.palette.string, stop: h.palette.stop }
    const download = `${REPO}/releases/download/v${version}/jianzipu-notation-${version}.zip`

    return `<section class="hero">
<div class="wrap">
<div class="say">
<h1>${h.heading}</h1>
<p class="lead">${h.lead}</p>
<p class="actions"><a class="button" href="${download}">${h.download}</a><a class="more" href="${doc(lang, "usage")}">${h.guide}</a></p>
<p class="note">${h.version(version)}</p>
</div>
<div class="demo">
<div class="written">
<svg id="square" data-code="${tiao.text.replaceAll("\\", "&#92;")}" viewBox="-760 -760 1520 1520" role="img" aria-label="${h.square}">${grid()}<g class="hand" transform="translate(-465 300)"></g><text class="live" y="0"></text></svg>
<div class="meaning">
<p id="reading" aria-live="polite"></p>
<button id="listen" class="listen" type="button"><svg viewBox="0 0 16 16" aria-hidden="true"><path d="M4 2.5v11l9-5.5z"/></svg>${h.listen}</button>
</div>
</div>
<div id="popup" class="popup" role="group" aria-label="${h.popup}" lang="en"></div>
<p class="note">${h.try}</p>
</div>
</div>
<figure id="guqin" class="guqin">${guqin(context, h.guqin, true)}</figure>
<p class="wrap note under">${h.seen}</p>
</section>

<section class="parts wrap">
<h2>${h.parts.heading}</h2>
<ol class="copy">
${h.parts.list.map(([letters, term, text]) => `<li>${part(tiao.strokes, letters)}<p><span class="kai">${term}</span> ${text}</p></li>`).join("\n")}
</ol>
<div class="prose">${h.parts.text}</div>
</section>

<section class="piece">
${picture(context, "close", [1600, 960, 2400], { alt: h.piece.close, width: 2400, height: 1350, className: "close" })}
<div class="wrap intro">
<div><h2>${h.piece.heading}</h2>
<button id="play" class="button" type="button" aria-pressed="false" data-play="${h.piece.play}" data-stop="${h.piece.stop}"><svg viewBox="0 0 16 16" aria-hidden="true"><path class="go" d="M4 2.5v11l9-5.5z"/><path class="halt" d="M3.5 3.5h9v9h-9z"/></svg><span>${h.piece.play}</span></button></div>
<div class="prose">${h.piece.text}</div>
</div>
<div class="wrap score" role="img" aria-label="${h.piece.score}">
${score(context)}
</div>
<div id="playing" class="playing">${guqin(context, "", false)}</div>
<p class="wrap note under">${h.piece.credits}</p>
</section>

<section class="inside">
<div class="wrap">
<div class="prose"><h2>${h.inside.heading}</h2>${h.inside.text}</div>
<figure>${picture(context, "musescore", [1344, 840], { alt: h.inside.alt, width: 1344, height: 853, sizes: "(max-width: 1000px) 100vw, 900px" })}<figcaption>${h.inside.caption}</figcaption></figure>
</div>
</section>

<section class="palette">
<div class="wrap">
<div class="prose"><h2>${h.palette.heading}</h2><p>${h.palette.text}</p></div>
<div class="sheet">
<div id="cell" class="cell" aria-live="polite"><p class="big jzp"></p><h3></h3><p class="means"></p></div>
<div>
<div id="cells" class="cells" role="group" aria-label="${h.palette.heading}"></div>
<button id="more" class="quiet" type="button" aria-expanded="false" data-more="${h.palette.more}" data-less="${h.palette.less}">${h.palette.more}</button>
</div>
</div>
</div>
</section>

<section class="signs wrap">
<figure>${picture(context, "signs", [1048], { alt: h.signs.alt, width: 1048, height: 382, sizes: "(max-width: 1000px) 100vw, 760px" })}</figure>
<div class="prose"><h2>${h.signs.heading}</h2>${h.signs.text}</div>
</section>

<section class="fontcall">
<p class="row jzp" aria-hidden="true">${["\\7t/zh^10/8||\\2g/da^11/6", "\\5mg/mi^10", "\\6t/da^7-s-z6-4", "\\3g/s", "\\li-z7-6/da^9", "\\qia/mi^10"].map(text => `<span>${text.replaceAll("\\", "&#92;")}</span>`).join("")}</p>
<div class="wrap"><h2>${h.fontcall.heading}</h2><p>${h.fontcall.text(context.facts)}</p><p><a class="button light" href="${font(lang)}">${h.fontcall.link}</a></p></div>
</section>

<section class="install wrap" id="install">
<h2>${h.install.heading}</h2>
<ol>${h.install.steps(download).map(step => `<li>${step}</li>`).join("\n")}</ol>
<div class="prose">${h.install.text(lang, coming)}</div>
</section>
<script type="application/json" id="words">${JSON.stringify(words).replaceAll("<", "\\u003c")}</script>
<script type="module" src="${context.stamp("js/home.js")}"></script>`
}
