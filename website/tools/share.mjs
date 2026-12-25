// SPDX-License-Identifier: GPL-3.0-only
// Takes the pictures that chat programs show beside a link to the website, 1200 x 630.
// Needs Playwright and the website on http://localhost:4173:
//     node website/build.mjs --serve
//     node website/tools/share.mjs
import { createRequire } from "node:module"
import { dirname, join } from "node:path"
import { fileURLToPath } from "node:url"

const { chromium } = createRequire(import.meta.url)("playwright")
const OUT = join(dirname(dirname(fileURLToPath(import.meta.url))), "public/img")

const STYLE = `
    header, .actions, .note, .lead, section ~ section, .credits, footer { display: none !important }
    body { width: 1200px; height: 630px; overflow: hidden }
    .hero > .wrap, .opening .wrap:first-child { display: block; padding: 56px 64px 0 }
    h1 { font-size: 104px !important; max-width: none !important }
    .hero > .wrap { padding-top: 40px }
    .hero h1 { font-size: 88px !important }
    .demo { grid-template-columns: 340px minmax(0, 1fr) !important; margin-top: 34px !important; min-height: 0 !important }
    .squares { margin-top: 44px !important }
    .opening .wrap { padding-inline: 64px }`

const browser = await chromium.launch()
for (const [name, path] of [["home", "/"], ["font", "/font"]]) {
    const page = await browser.newPage({ viewport: { width: 1200, height: 630 }, reducedMotion: "reduce" })
    await page.goto(`http://localhost:4173${path}`)
    await page.addStyleTag({ content: STYLE })
    await page.evaluate(() => document.fonts.ready)
    await page.waitForTimeout(800)
    await page.screenshot({ path: join(OUT, `share-${name}.jpg`), type: "jpeg", quality: 88 })
}
await browser.close()
