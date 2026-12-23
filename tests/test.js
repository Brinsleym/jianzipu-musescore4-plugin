// SPDX-License-Identifier: GPL-3.0-only
// node tests/test.js
const assert = require("assert"), J = require("../tools/jianzipu-node.js")
const eq = (a, b) => assert.strictEqual(a, b)
const same = t => eq(J.write(J.parse(t)), t)

// Every spelling the popup and palette produce reads back unchanged
const cells = J.paletteCells()
for (const c of [...cells.common, ...cells.more]) same(c.text)
eq(new Set([...cells.common, ...cells.more].map(c => c.text)).size, cells.common.length + cells.more.length)
for (const t of ["\\3g/da^9", "\\6g/mi^7/6", "\\3g/s", "\\5g/jiu", "\\5t/zh^9/fa", "\\5g/da^10/zhu", "\\3g/da^9-s-z7-6",
    "\\3g-x-w", "\\li-z7-6/mi^9", "\\sr1-z3", "\\6g/da^9||\\3/s", "\\4/da^10|f\\7/s", "\\1g/mi/wai", "\\5g/mi^7/b"]) same(t)

// Spellings from the old plugin are understood
eq(J.write(J.parse("\\4/da/10||\\7/s")), "\\4/da^10||\\7/s")
eq(J.write(J.parse("\\tao")), "\\qia")
eq(J.parse("\\g/7^6").parts[0].hui, "6")      // as drawn: 6 above 7
eq(J.write(J.parse("\\5g/mi^9/fa")), "\\5g/mi^9/fa")

// Every spelling in the original Guqin JianZiPu Editor (V5.26) is still readable
const old = require("./old-spellings.json")
assert(old.length > 200)
for (const t of old) assert(J.parse(t), "cannot read " + t)

for (const t of ["", "pizz.", "3", "/2", "\\", "\\8", "\\mt", "\\3g/xx", "\\3g||", "\\3q", "\\3g da"]) eq(J.parse(t), null)

// The popup opens where the current technique is
for (const [t, page] of [["\\5", 0], ["\\5t", 0], ["\\4mt", 1], ["\\g", 0], ["\\yin", 0], ["\\fan", 1], ["\\li", 0], ["\\6g||\\3", 0]])
    eq(J.firstPage(t), page)

// Building a character step by step
let t = "\\3"
t = J.choose(t, "stroke", "g"); eq(t, "\\3g")
t = J.choose(t, "finger", "da"); eq(t, "\\3g/da")
t = J.choose(t, "hui", "7"); eq(t, "\\3g/da^7")
t = J.choose(t, "tenth", "6"); eq(t, "\\3g/da^7/6")
t = J.choose(t, "tone", "ch"); eq(t, "\\3g/da^7/6/ch")
t = J.choose(t, "slide", "s"); t = J.choose(t, "slideHui", "6"); eq(t, "\\3g/da^7/6/ch-s-z6")
eq(J.choose(t, "slide", "s"), "\\3g/da^7/6/ch")
eq(J.choose(t, "hui", "7"), "\\3g/da/ch-s-z6")
eq(J.choose("\\3g/da^7/6", "hui", "wai"), "\\3g/da/wai")
eq(J.choose("\\3g/da^7/6", "place", "s"), "\\3g/s")
eq(J.choose("\\3g/s", "finger", "mi"), "\\3g/mi")
eq(J.choose("\\3g", "stroke", "g"), "\\3")
eq(J.choose("\\g", "stroke", "g"), "\\g")      // never empty
eq(J.choose("\\3g", "stroke", "mt"), "\\3mt")
eq(J.choose("\\6g/da^9", "pinch", "||"), "\\6g/da^9||\\1")
eq(J.choose("\\6g/da^9||\\1", "string", "3"), "\\6g/da^9||\\3")
eq(J.choose("\\6g/da^9||\\3", "place", "s"), "\\6g/da^9||\\3/s")
eq(J.choose("\\6g||\\3", "pinch", "|f"), "\\6g|f\\3")
eq(J.choose("\\6g||\\3", "pinch", "||"), "\\6g")
eq(J.choose("\\li", "inner0", "7"), "\\li-z7")
eq(J.choose("\\yin", "single", "nao"), "\\nao")

// Walk everything reachable by a few clicks: pages stay valid and never dead-end
let seen = new Set(["\\3", "\\g", "\\yin", "\\li", "\\sr1"]), front = [...seen]
for (let depth = 0; depth < 4 && seen.size < 60000; depth++) {
    const next = []
    for (const s of front) {
        const pages = J.pages(s)
        assert(pages.length > 0, "no pages for " + s)
        for (const p of pages) {
            assert(p.length >= 1 && p.length <= 8, s)
            for (const i of p) {
                const n = J.choose(s, i.field, i.value)
                same(n)
                if (!seen.has(n)) { seen.add(n); next.push(n) }
            }
        }
    }
    front = next
}
console.log("ok:", old.length, "old spellings,", seen.size, "characters reached,", cells.common.length, "+", cells.more.length, "palette cells")

// MuseScore takes every .qml that mentions its name for a plugin of its own
const fs = require("fs"), path = require("path"), root = path.join(__dirname, "..")
const read = name => fs.readFileSync(path.join(root, name), "utf8")
assert(!read("plugin/Guqin/JianzipuPopup.qml").includes("MuseScore"), "JianzipuPopup.qml must not contain the word MuseScore")

// One version number everywhere
const version = JSON.parse(read("extension/jianzipu-autostart/manifest.json")).version
assert(read("plugin/Guqin/Jianzipu-Notation.qml").includes(`version: "${version}"`), "plugin and extension versions differ")
assert(read("CHANGELOG.md").includes(`## [${version}]`), "CHANGELOG.md does not mention " + version)
