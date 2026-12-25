// SPDX-License-Identifier: GPL-3.0-only
export const REPO = "https://github.com/Brinsleym/jianzipu-musescore4-plugin"
export const FONT_REPO = "https://github.com/Brinsleym/jianzipu-kai-font"

// A page of the documentation on GitHub, in the language of the reader
export const doc = (lang, name, part = "") => `${REPO}/blob/main/docs/${name}${lang === "zh" ? ".zh-CN" : ""}.md${part && `#${part}`}`

export const home = lang => lang === "zh" ? "/zh" : "/"
export const font = lang => lang === "zh" ? "/zh/font" : "/font"

// The red practice square of a copybook, around the middle of `size` units
export function grid(size = 1500) {
    const h = size / 2
    return `<g class="grid"><path d="M${-h} ${-h}L${h} ${h}M${h} ${-h}L${-h} ${h}M${-h} 0H${h}M0 ${-h}V${h}"/><rect x="${-h}" y="${-h}" width="${size}" height="${size}"/></g>`
}

export function picture(context, name, widths, { alt, width, height, sizes = "100vw", className = "", eager = false }) {
    const at = w => context.stamp(`img/${name}-${w}.webp`)
    return `<img class="${className}" src="${at(widths[0])}" srcset="${widths.map(w => `${at(w)} ${w}w`).join(", ")}" sizes="${sizes}" width="${width}" height="${height}" alt="${alt}"${
        eager ? " fetchpriority=\"high\"" : " loading=\"lazy\" decoding=\"async\""}>`
}

export function layout(t, context) {
    const { host, lang, page, path, body, stamp } = context
    const other = lang === "zh" ? "en" : "zh"
    const twin = page.hidden ? home(other) : `${other === "zh" ? "/zh" : ""}${page.path}`.replace(/(.)\/$/, "$1")
    const words = t[page.name]
    const links = page.hidden ? "<meta name=\"robots\" content=\"noindex\">" : `<link rel="canonical" href="${host}${path}">
<link rel="alternate" hreflang="${lang === "zh" ? "zh-Hans" : "en"}" href="${host}${path}">
<link rel="alternate" hreflang="${lang === "zh" ? "en" : "zh-Hans"}" href="${host}${twin}">
<meta property="og:type" content="website">
<meta property="og:title" content="${words.title}">
<meta property="og:description" content="${words.description}">
<meta property="og:image" content="${host}${stamp(`img/share-${page.name}.jpg`)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">`
    return `<!DOCTYPE html>
<html lang="${lang === "zh" ? "zh-Hans" : "en"}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${words.title}</title>
<meta name="description" content="${words.description}">
<meta name="theme-color" content="#F7F8F6">
<link rel="icon" href="${stamp("img/logo.svg")}" type="image/svg+xml">
${links}
<link rel="preload" href="${stamp("fonts/JianzipuKai.woff2")}" as="font" type="font/woff2" crossorigin>
<style>
@font-face { font-family: "Jianzipu Kai"; src: url("${stamp("fonts/JianzipuKai.woff2")}") format("woff2"); font-display: block }
${[["Alegreya Sans", "AlegreyaSans-400", 400], ["Alegreya Sans", "AlegreyaSans-500", 500], ["Alegreya Sans", "AlegreyaSans-700", 700],
    ["Alegreya Sans", "AlegreyaSans-800", 800], ["Site Kai", "WenKai-400", 400], ...lang === "zh" ? [["Site Hei", "NotoSansSC-700", 700]] : []]
        .map(([family, file, weight]) => `@font-face { font-family: "${family}"; src: url("${stamp(`fonts/${file}.woff2`)}") format("woff2"); font-weight: ${weight}; font-display: swap }`).join("\n")}
</style>
<link rel="stylesheet" href="${stamp("css/site.css")}">
</head>
<body class="${page.name}">
<a class="skip" href="#main">${t.skip}</a>
<header class="top">
<a class="name" href="${home(lang)}"><img src="${stamp("img/logo.svg")}" width="36" height="36" alt="">Jianzipu Notation</a>
<nav aria-label="${t.menu}">
<a href="${font(lang)}"${page.name === "font" ? " aria-current=\"page\"" : ""}>${t.nav.font}</a>
<a href="${doc(lang, "usage")}">${t.nav.guide}</a>
<a href="${REPO}">GitHub</a>
<a href="${twin}" hreflang="${other === "zh" ? "zh-Hans" : "en"}" lang="${other === "zh" ? "zh-Hans" : "en"}">${t.nav.language}</a>
</nav>
</header>
<main id="main">
${body}
</main>
<footer class="bottom">
<div class="wrap">
${t.footer(context)}
</div>
</footer>
</body>
</html>
`
}
