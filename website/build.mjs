// SPDX-License-Identifier: GPL-3.0-only
// Builds the website into website/dist. It needs Node only, no packages:
//     node website/build.mjs            once
//     node website/build.mjs --serve    and shows it on http://localhost:4173, built again for every page view
import { cpSync, existsSync, mkdirSync, readFileSync, readdirSync, rmSync, statSync, writeFileSync } from "node:fs"
import { createHash } from "node:crypto"
import { createServer } from "node:http"
import { dirname, extname, join } from "node:path"
import { fileURLToPath, pathToFileURL } from "node:url"

const SITE = dirname(fileURLToPath(import.meta.url))
const REPO = dirname(SITE)
const DIST = join(SITE, "dist")

// The version to download is the last one with a date in the changelog. The plugin itself may already be
// further, and `coming` is its version then
function versions() {
    const read = path => readFileSync(join(REPO, path), "utf8")
    const version = /^## \[([\d.]+)\] - \d{4}-/m.exec(read("CHANGELOG.md"))[1]
    const own = /version: "([\d.]+)"/.exec(read("plugin/Guqin/Jianzipu-Notation.qml"))[1]
    return { version, coming: own === version ? "" : own }
}

// The plugin's own scripts as a module, so the popup and the palette on the website are always the current ones
function pluginModule() {
    const read = name => readFileSync(join(REPO, "plugin/Guqin", name), "utf8").replace(".pragma library", "")
    const names = ["pages", "choose", "next", "firstPage", "pageNamed", "parse", "write", "isPinch", "isBare", "paletteCells"]
    return `${read("jianzipu.js")}\n${read("ink.js")}\nexport { ${names.join(", ")}, BOXES }\n`
}

const json = path => JSON.parse(readFileSync(join(REPO, path), "utf8"))

function put(path, content) {
    const file = join(DIST, path)
    mkdirSync(dirname(file), { recursive: true })
    writeFileSync(file, content)
}

// A letter from the file's content after its name, so that browsers may keep a file for good
function stamp(path) {
    const hash = createHash("sha256").update(readFileSync(join(DIST, path))).digest("hex").slice(0, 8)
    return `/${path}?v=${hash}`
}

async function build() {
    rmSync(DIST, { recursive: true, force: true })
    mkdirSync(DIST, { recursive: true })
    cpSync(join(SITE, "public"), DIST, { recursive: true })
    for (const name of readdirSync(join(SITE, "src/js")))
        cpSync(join(SITE, "src/js", name), join(DIST, "js", name))
    for (const name of ["writing", "letters", "stretch"])
        cpSync(join(SITE, "src/data", `${name}.json`), join(DIST, "data", `${name}.json`))
    put("js/plugin.js", pluginModule())
    put("css/site.css", readFileSync(join(SITE, "src/css/site.css")))

    // The address of the website. Search engines and link previews need whole addresses
    const host = process.env.SITE_URL || ""
    const context = { host, facts: json("website/src/data/facts.json"), chinese: json("tools/zh-CN.json"), stamp, ...versions() }
    for (const name of ["writing", "letters", "stretch"])
        context[name] = json(`website/src/data/${name}.json`)

    const fresh = `?t=${Date.now()}`       // so that --serve sees changes
    const load = path => import(pathToFileURL(join(SITE, "src", path)).href + fresh)
    const [{ layout }, ...pages] = await Promise.all([load("layout.mjs"), load("pages/home.mjs"), load("pages/font.mjs"), load("pages/missing.mjs")])
    const text = { en: (await load("text/en.mjs")).default, zh: (await load("text/zh.mjs")).default }

    const addresses = []
    for (const page of pages) {
        for (const lang of page.languages || ["en", "zh"]) {
            const path = `${lang === "zh" ? "/zh" : ""}${page.path}`.replace(/(.)\/$/, "$1")
            const body = page.render(text[lang], { ...context, lang })
            put(path === "/" ? "index.html" : `${path.slice(1)}.html`, layout(text[lang], { ...context, lang, page, path, body }))
            if (!page.hidden)
                addresses.push(path)
        }
    }
    if (host) {
        put("sitemap.xml", `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${
            addresses.map(path => `<url><loc>${host}${path}</loc></url>`).join("\n")}\n</urlset>\n`)
        put("robots.txt", `User-agent: *\nAllow: /\nSitemap: ${host}/sitemap.xml\n`)
    }
    return addresses
}

const TYPES = {
    ".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8",
    ".json": "application/json", ".svg": "image/svg+xml", ".webp": "image/webp", ".jpg": "image/jpeg", ".png": "image/png",
    ".woff2": "font/woff2", ".xml": "application/xml", ".txt": "text/plain; charset=utf-8"
}

function serve(port) {
    createServer(async (request, response) => {
        try {
            const path = decodeURIComponent(new URL(request.url, "http://localhost").pathname)
            if (!extname(path))
                await build()
            const found = [path, `${path}.html`, join(path, "index.html")].map(name => join(DIST, name))
                .find(name => name.startsWith(DIST) && existsSync(name) && statSync(name).isFile())
            response.writeHead(found ? 200 : 404, { "content-type": TYPES[extname(found || ".html")] || "application/octet-stream" })
            response.end(readFileSync(found || join(DIST, "404.html")))
        } catch (error) {
            console.error(error)
            response.writeHead(500, { "content-type": "text/plain; charset=utf-8" })
            response.end(String(error.stack))
        }
    }).listen(port, () => console.log(`http://localhost:${port}`))
}

const addresses = await build()
console.log(`website/dist: ${addresses.join("  ")}`)
if (process.argv.includes("--serve"))
    serve(4173)
