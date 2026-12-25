// SPDX-License-Identifier: GPL-3.0-only
export const REPO = "https://github.com/Brinsleym/jianzipu-musescore4-plugin"
export const FONT_REPO = "https://github.com/Brinsleym/jianzipu-kai-font"

// The website this one belongs to, in the languages both have
const BRINSLEY = "https://www.brinsleymorrison.com"
const brinsley = (lang, path = "") => `${BRINSLEY}${lang === "zh" ? "/zh" : ""}/${path}`

// The same links as in its footer. The icons are from Ionicons as well, copyright Ionic, MIT licence
const SOCIAL = [
    ["YouTube", "https://www.youtube.com/@BrinsleyMorrison", "M508.64 148.79c0-45-33.1-81.2-74-81.2C379.24 65 322.74 64 265 64h-18c-57.6 0-114.2 1-169.6 3.6C36.6 67.6 3.5 104 3.5 149 1 184.59-.06 220.19 0 255.79q-.15 53.4 3.4 106.9c0 45 33.1 81.5 73.9 81.5 58.2 2.7 117.9 3.9 178.6 3.8q91.2.3 178.6-3.8c40.9 0 74-36.5 74-81.5 2.4-35.7 3.5-71.3 3.4-107q.34-53.4-3.26-106.9zM207 353.89v-196.5l145 98.2z"],
    ["GitHub", "https://github.com/Brinsleym", "M256 32C132.3 32 32 134.9 32 261.7c0 101.5 64.2 187.5 153.2 217.9a17.56 17.56 0 003.8.4c8.3 0 11.5-6.1 11.5-11.4 0-5.5-.2-19.9-.3-39.1a102.4 102.4 0 01-22.6 2.7c-43.1 0-52.9-33.5-52.9-33.5-10.2-26.5-24.9-33.6-24.9-33.6-19.5-13.7-.1-14.1 1.4-14.1h.1c22.5 2 34.3 23.8 34.3 23.8 11.2 19.6 26.2 25.1 39.6 25.1a63 63 0 0025.6-6c2-14.8 7.8-24.9 14.2-30.7-49.7-5.8-102-25.5-102-113.5 0-25.1 8.7-45.6 23-61.6-2.3-5.8-10-29.2 2.2-60.8a18.64 18.64 0 015-.5c8.1 0 26.4 3.1 56.6 24.1a208.21 208.21 0 01112.2 0c30.2-21 48.5-24.1 56.6-24.1a18.64 18.64 0 015 .5c12.2 31.6 4.5 55 2.2 60.8 14.3 16.1 23 36.6 23 61.6 0 88.2-52.4 107.6-102.3 113.3 8 7.1 15.2 21.1 15.2 42.5 0 30.7-.3 55.5-.3 63 0 5.4 3.1 11.5 11.4 11.5a19.35 19.35 0 004-.4C415.9 449.2 480 363.1 480 261.7 480 134.9 379.7 32 256 32z"],
    ["SoundCloud", "https://soundcloud.com/brinsleymorrison", "M5.8 278a2.11 2.11 0 00-2 2L0 308.64l3.74 28.16a2.12 2.12 0 002.05 2 2.14 2.14 0 002-2l4.44-28.17L7.83 280a2.14 2.14 0 00-2-2zM26.85 262.32a2.13 2.13 0 00-4.26 0l-5 46.32 5 45.3a2.13 2.13 0 004.26 0l5.73-45.31-5.73-46.32zM106.17 219.59a4 4 0 00-3.87 3.87l-4 85.22 4 55.08a3.88 3.88 0 007.75 0l4.53-55.08-4.53-85.22a4 4 0 00-3.88-3.87zM65.12 249.21a3.09 3.09 0 00-3 3l-4.52 56.45 4.51 54.63a3 3 0 006 0l5.13-54.63-5.13-56.48a3.1 3.1 0 00-2.99-2.97zM147.88 367.6a4.83 4.83 0 004.75-4.74l3.93-54.15-3.93-113.46a4.75 4.75 0 00-9.5 0l-3.49 113.45 3.49 54.17a4.81 4.81 0 004.75 4.73zM233.28 367.85a6.6 6.6 0 006.5-6.52l2.74-52.6-2.74-131a6.5 6.5 0 10-13 0l-2.45 131c0 .08 2.45 52.67 2.45 52.67a6.59 6.59 0 006.5 6.45zM190.26 367.65a5.67 5.67 0 005.62-5.64l3.34-53.33-3.34-114.28a5.63 5.63 0 10-11.25 0l-3 114.29 3 53.32a5.66 5.66 0 005.63 5.6zM85.56 367.15a3.53 3.53 0 003.44-3.41l4.83-55.09-4.83-52.4a3.44 3.44 0 00-6.88 0l-4.26 52.38 4.26 55.08a3.5 3.5 0 003.44 3.44zM44.84 364.13a2.67 2.67 0 002.57-2.52l5.43-53-5.42-55a2.57 2.57 0 00-5.14 0l-4.78 55 4.78 53a2.62 2.62 0 002.56 2.53zM211.69 192.53a6.1 6.1 0 00-6.07 6.09l-2.71 110.11 2.71 53a6.07 6.07 0 0012.13 0l3-53-3-110.13a6.1 6.1 0 00-6.06-6.07zM127 367.71a4.41 4.41 0 004.31-4.3l4.23-54.71-4.28-104.7a4.32 4.32 0 00-8.63 0l-3.74 104.7 3.75 54.73a4.38 4.38 0 004.36 4.28zM174.17 362.54l3.63-53.8-3.63-117.28a5.19 5.19 0 10-10.37 0l-3.23 117.28 3.23 53.83a5.18 5.18 0 0010.36 0zM449 241.1a62.42 62.42 0 00-24.33 4.9c-5-57.18-52.61-102-110.66-102a111.92 111.92 0 00-40.28 7.58c-4.75 1.85-6 3.76-6.06 7.46V360.4a7.66 7.66 0 006.8 7.5l174.56.11c34.78 0 63-28.41 63-63.45s-28.2-63.46-63-63.46zM254.79 158.87a7 7 0 00-6.94 7L245 308.75l2.85 51.87a6.94 6.94 0 1013.87-.06v.06l3.09-51.87-3.09-142.93a7 7 0 00-6.93-6.95z"],
    ["LinkedIn", "https://www.linkedin.com/in/brinsleymorrison", "M444.17 32H70.28C49.85 32 32 46.7 32 66.89v374.72C32 461.91 49.85 480 70.28 480h373.78c20.54 0 35.94-18.21 35.94-38.39V66.89C480.12 46.7 464.6 32 444.17 32zm-273.3 373.43h-64.18V205.88h64.18zM141 175.54h-.46c-20.54 0-33.84-15.29-33.84-34.43 0-19.49 13.65-34.42 34.65-34.42s33.85 14.82 34.31 34.42c-.01 19.14-13.31 34.43-34.66 34.43zm264.43 229.89h-64.18V296.32c0-26.14-9.34-44-32.56-44-17.74 0-28.24 12-32.91 23.69-1.75 4.2-2.22 9.92-2.22 15.76v113.66h-64.18V205.88h64.18v27.77c9.34-13.3 23.93-32.44 57.88-32.44 42.13 0 74 27.77 74 87.64z"]
]
const MAIL = "M424 80H88a56.06 56.06 0 00-56 56v240a56.06 56.06 0 0056 56h336a56.06 56.06 0 0056-56V136a56.06 56.06 0 00-56-56zm-14.18 92.63l-144 112a16 16 0 01-19.64 0l-144-112a16 16 0 1119.64-25.26L256 251.73l134.18-104.36a16 16 0 0119.64 25.26z"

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

const icon = path => `<svg viewBox="0 0 512 512" aria-hidden="true"><path d="${path}"/></svg>`

// The way back to brinsleymorrison.com and its menu, at the bottom of every page
function menu(t, lang) {
    const { back, compositions, blog, about } = t.brinsley
    return [[back, brinsley(lang)], [compositions, brinsley(lang, "compositions/")], [blog, brinsley(lang, "blog/")], [about, brinsley(lang, "about/")]]
}

const arrow = "<svg viewBox=\"0 0 16 16\" aria-hidden=\"true\"><path d=\"M14 8H2.5M7 3 2 8l5 5\"/></svg>"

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
<div class="brand">
<a class="mark" href="${home(lang)}" tabindex="-1" aria-hidden="true"><img src="${stamp("img/logo.svg")}" width="36" height="36" alt=""></a>
<a class="name" href="${home(lang)}">Jianzipu Notation</a>
<a class="back" href="${brinsley(lang)}" aria-label="${t.brinsley.back}">${arrow}brinsleymorrison.com</a>
</div>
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
<section class="credits" aria-label="${t.about}">
<div class="wrap">
${t.credits(context)}
</div>
</section>
<footer class="bottom">
<ul class="social">
<li><a href="${brinsley(lang, "about/#contact")}" aria-label="${t.brinsley.email}">${icon(MAIL)}</a></li>
${SOCIAL.map(([name, href, path]) => `<li><a href="${href}" aria-label="${name}">${icon(path)}</a></li>`).join("\n")}
</ul>
<nav aria-label="${t.brinsley.menu}">
${menu(t, lang).map(([text, href], i) => i ? `<a href="${href}">${text}</a>` : `<a class="back" href="${href}">${arrow}${text}</a>`).join("\n")}
</nav>
<p>Copyright © ${new Date().getUTCFullYear()} Brinsley Morrison | <a href="${brinsley(lang, "privacypolicy/")}">${t.brinsley.privacy}</a></p>
</footer>
</body>
</html>
`
}
