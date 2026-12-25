// SPDX-License-Identifier: GPL-3.0-only
import { FONT_REPO, grid, picture } from "../layout.mjs"

export const name = "font", path = "/font"

const safe = text => text.replaceAll("\\", "&#92;")
const SQUARES = ["cuo", "mogou", "tiao", "li", "qia"]
const LINE = ["\\3g/s", "\\6t/da^9", "\\zhua", "\\3g/s", "\\6t/da^7/9", "\\zhua", "\\3g/s", "\\6m/da^7", "\\6/da^7||\\3/s.", "\\3g/s", "\\6t/da^7", "\\zhua", "\\3g/s",
    "\\6t/da^6/4", "\\zhua", "\\3g/s", "\\6m/da^5/6", "\\6/da^5/6||\\3/s.", "\\3g/s", "\\6t/da^5/6", "\\zhua", "\\3g/s", "\\6t/da^6/4", "\\zhua", "\\3g/s", "\\6m/da^7", "\\6/da^7||\\3/s"]
const EXAMPLES = ["\\6t/da^7/9", "\\7t/zh^10/8||\\2g/da^11/6", "\\li-z7-6/da^9", "\\6t/da^7-s-z6-4", LINE.slice(0, 9).join(" ")]
const TECHNIQUES = [["g", "勾"], ["t", "挑"], ["m", "抹"], ["i", "剔"], ["b", "擘"], ["u", "托"], ["d", "打"], ["z", "摘"]]

const CSS = `@font-face {
    font-family: "Jianzipu Kai";
    src: url("JianzipuKai.woff2") format("woff2");
}
.jianzipu { font-family: "Jianzipu Kai" }`
const HTML = "<span class=\"jianzipu\">\\6t/da^7/9</span>"
const code = text => `<pre tabindex="0"><code>${text.replaceAll("&", "&amp;").replaceAll("<", "&lt;")}</code></pre>`

export function render(t, context) {
    const f = t.font, { facts, lang, letters, stretch, writing } = context
    const pinch = writing.full
    const parts = [0, 1, 2, 3, 4].map(p => `<path class="part part-${p}" d="${pinch.strokes.filter(s => s.p === p).map(s => s.d).join("")}"/>`).join("")

    return `<section class="opening">
<div class="wrap">
<h1>${f.heading}</h1>
<div>
<p class="lead">${f.lead}</p>
<p class="actions"><a class="button" href="${FONT_REPO}/raw/main/fonts/JianzipuKai.ttf">${f.download}</a><a class="more" href="${FONT_REPO}">${f.source}</a></p>
<p class="note">${f.note}</p>
</div>
</div>
<div class="wrap">
<div class="squares">${SQUARES.map(key => `<button type="button" data-write="${key}" aria-label="${f.again}"><svg viewBox="-750 -750 1500 1500" aria-hidden="true">${grid()}<g class="hand"></g></svg></button>`).join("")}</div>
<p class="note under">${f.strip}</p>
</div>
</section>

<section class="book">
${picture(context, "book", [1600, 960, 2400], { alt: f.book.alt, width: 2400, height: 1440 })}
<div class="wrap split"><h2>${f.book.heading}</h2><p class="prose">${f.book.text}</p></div>
</section>

<section class="tester wrap">
<div class="split"><h2>${f.tester.heading}</h2><p class="prose">${f.tester.text}</p></div>
<div class="try">
<div class="controls">
<div class="spell"><label for="spelling">${f.tester.label}</label><input id="spelling" type="text" value="${safe(EXAMPLES[0])}" spellcheck="false" autocomplete="off" autocapitalize="off"></div>
<div class="examples" role="group" aria-label="${f.tester.examples}">${EXAMPLES.map((text, i) => `<button type="button" data-spelling="${safe(text)}">${f.tester.names[i]}</button>`).join("")}</div>
<div class="size"><label for="size">${f.tester.size}</label><input id="size" type="range" min="40" max="380" value="340"></div>
<dl class="key">${f.tester.parts.map(([part, meaning]) => `<div><dt><code>${safe(part)}</code></dt><dd>${meaning}</dd></div>`).join("")}</dl>
<p class="note">${f.tester.all(lang)}</p>
</div>
<div><p id="typed" class="typed jzp" aria-hidden="true">${safe(EXAMPLES[0])}</p>
<p id="unknown" class="note" role="status" data-text="${f.tester.unknown}"></p></div>
</div>
</section>

<section class="stretch">
<div class="wrap">
<div class="split"><h2>${f.stretch.heading}</h2><p class="prose">${f.stretch.text}</p></div>
<div class="pair">
<figure><svg id="ours" viewBox="0 -430 900 460" aria-hidden="true"></svg><figcaption>${f.stretch.ours}</figcaption></figure>
<figure><svg id="plain" viewBox="0 -430 900 460" aria-hidden="true"></svg><figcaption>${f.stretch.plain}</figcaption></figure>
</div>
<div class="size"><label for="width">${f.stretch.label}</label><input id="width" type="range" min="0" max="${stretch.frames.length - 1}" value="1"></div>
</div>
</section>

<section class="letters wrap">
<div class="split"><h2>${f.letters.heading(facts)}</h2><p class="prose">${f.letters.text}</p></div>
<div id="letters" class="sheet56" data-label="${f.letters.write}" style="--count:${Object.keys(letters).length}"></div>
</section>

<section class="built">
<div class="wrap">
<svg id="pinch" viewBox="-60 -960 1220 1340" role="img" aria-label="${f.built.heading}">${parts}</svg>
<div>
<h2>${f.built.heading}</h2>
<div class="prose">${f.built.text(facts)}</div>
<ul>${f.built.list.map((text, i) => `<li data-part="${i}"><i class="part-${i}"></i>${text}</li>`).join("")}</ul>
<button id="apart" class="quiet" type="button" aria-pressed="false">${f.built.label}</button>
</div>
</div>
</section>

<section class="table wrap">
<div class="split"><h2>${f.table.heading}</h2><p class="prose">${f.table.text}</p></div>
<div class="scroll" tabindex="0" role="group" aria-label="${f.table.heading}">
<table>
<thead><tr><td></td>${TECHNIQUES.map(([, sign]) => `<th scope="col" class="kai">${sign}</th>`).join("")}</tr></thead>
<tbody>${[1, 2, 3, 4, 5, 6, 7].map(n => `<tr><th scope="row">${f.table.string(n)}</th>${TECHNIQUES.map(([key]) => `<td class="jzp">${safe(`\\${n}${key}`)}</td>`).join("")}</tr>`).join("\n")}</tbody>
</table>
</div>
</section>

<section class="sizes">
<div class="wrap split"><h2>${f.sizes.heading}</h2><p class="prose">${f.sizes.text}</p></div>
<div class="rows">${[18, 28, 44, 72, 120].map(size => `<div class="wrap"><span>${size} ${f.sizes.unit}</span><p class="jzp" style="font-size:${size}pt" aria-hidden="true">${safe(LINE.join(" "))}</p></div>`).join("")}</div>
</section>

<section class="use wrap">
<h2>${f.use.heading}</h2>
<div class="prose">${f.use.text(lang)}
${code(CSS)}
${code(HTML)}
${f.use.history}</div>
</section>
<script type="module" src="${context.stamp("js/font.js")}"></script>`
}
