// SPDX-License-Identifier: GPL-3.0-only
// node tests/test-website.mjs
// Who is sent to the Chinese pages of the website, and who is not
import assert from "node:assert"
import worker from "../website/public/_worker.js"

const SITE = "https://example.com"
const ASSETS = { fetch: request => new Response(`page ${new URL(request.url).pathname}`) }

async function visit(path, country, headers = {}) {
    const request = new Request(SITE + path, { headers })
    if (country)
        request.cf = { country }
    const response = await worker.fetch(request, { ASSETS })
    return response.status === 302 ? response.headers.get("Location").replace(SITE, "") : await response.text()
}

assert.equal(await visit("/", "CN"), "/zh")
assert.equal(await visit("/font", "CN"), "/zh/font")
assert.equal(await visit("/?from=wechat", "CN"), "/zh?from=wechat")
assert.equal(await visit("/", "CN", { "Sec-Fetch-Site": "none" }), "/zh")
assert.equal(await visit("/", "CN", { "Sec-Fetch-Site": "cross-site", "Referer": "https://github.com/" }), "/zh")

// "English" in the menu of a Chinese page works in China too
assert.equal(await visit("/", "CN", { "Sec-Fetch-Site": "same-origin" }), "page /")
assert.equal(await visit("/font", "CN", { "Referer": `${SITE}/zh/font` }), "page /font")
assert.equal(await visit("/", "CN", { "Referer": "not an address" }), "/zh")

// The English pages of brinsleymorrison.com link to the English pages here
assert.equal(await visit("/", "CN", { "Sec-Fetch-Site": "same-site" }), "page /")
assert.equal(await visit("/font", "CN", { "Referer": "https://www.brinsleymorrison.com/" }), "page /font")
assert.equal(await visit("/", "CN", { "Referer": "https://www.brinsleymorrison.com.example.org/" }), "/zh")

// Everybody else, and every other page
for (const country of ["GB", "US", "TW", "HK", "SG", "T1", undefined])
    assert.equal(await visit("/", country), "page /")
assert.equal(await visit("/zh", "CN"), "page /zh")
assert.equal(await visit("/fonts/JianzipuKai.woff2", "CN"), "page /fonts/JianzipuKai.woff2")

const kept = await worker.fetch(Object.assign(new Request(SITE), { cf: { country: "CN" } }), { ASSETS })
assert.equal(kept.headers.get("Cache-Control"), "no-store")
console.log("ok: website redirect")
