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
    "\\3g-x-w", "\\li-z7-6/mi^9", "\\sr1-z3", "\\6g/da^9||\\3/s", "\\4/da^10|f\\7/s", "\\1g/mi/wai", "\\5g/mi^7/b",
    "||", "\\|f", "\\6||", "||\\1", "\\6|f", "|f\\1"]) same(t)

// Spellings from the old plugin are understood
eq(J.write(J.parse("\\4/da/10||\\7/s")), "\\4/da^10||\\7/s")
eq(J.write(J.parse("\\tao")), "\\qia")
eq(J.parse("\\g/7^6").parts[0].hui, "6")      // as drawn: 6 above 7
eq(J.write(J.parse("\\5g/mi^9/fa")), "\\5g/mi^9/fa")

// Every spelling in the original Guqin JianZiPu Editor (V5.26) is still readable
const old = require("./old-spellings.json")
assert(old.length > 200)
for (const t of old) assert(J.parse(t), "cannot read " + t)

for (const t of ["", "pizz.", "3", "/2", "\\", "\\8", "\\mt", "\\3g/xx", "\\3g||x", "\\3q", "\\3g da"]) eq(J.parse(t), null)

// The popup opens where the current technique is
for (const [t, page] of [["\\5", 0], ["\\5t", 0], ["\\4mt", 1], ["\\g", 0], ["\\yin", 0], ["\\fan", 0], ["\\li", 0], ["\\6g||\\3", 0], ["||", 0]])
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

// Both strings of a pinch can be changed: 0 is the left one, 1 the right one
eq(J.choose("\\6g/da^9||\\1", "string", "3", 1), "\\6g/da^9||\\3")
eq(J.choose("\\6g/da^9||\\1", "string", "5", 0), "\\5g/da^9||\\1")
eq(J.choose("\\6g/da^9||\\3", "place", "s", 1), "\\6g/da^9||\\3/s")
eq(J.choose("\\2||\\5", "finger", "mi", 0), "\\2/mi||\\5")
eq(J.choose("\\2||\\5", "finger", "mi", 1), "\\2||\\5/mi")
eq(J.choose("\\2/mi||\\5", "hui", "10", 0), "\\2/mi^10||\\5")
eq(J.choose("\\2/mi||\\5/da", "hui", "13", 1), "\\2/mi||\\5/da^13")
eq(J.choose("\\2||\\5", "stroke", "g", 0), "\\2g||\\5")
for (const pinch of ["||", "|f"]) for (const half of [0, 1]) {
    const offered = J.pages("\\2" + pinch + "\\5", half).flatMap(p => p.items)
    const values = field => offered.filter(i => i.field === field).map(i => i.value).join()
    eq(values("string"), "1,2,3,4,5,6,7")
    eq(offered.find(i => i.field === "string" && i.checked).value, half ? "5" : "2")
    eq(values("finger"), "da,sh,zh,mi")
    eq(values("hui"), "1,2,3,4,5,6,7,8,9,10,11,12,13,wai")
}

// A pinch from the palette has no strings yet: choose the left one, then the right one
let at = { half: 0, page: 0 }
t = "||"
for (const [string, result, half] of [["6", "\\6||", 1], ["1", "\\6||\\1", 1]]) {
    eq(J.pages(t, at.half)[at.page].items[0].field, "string")
    const n = J.choose(t, "string", string, at.half)
    eq(n, result)
    at = J.next(t, n, at.half, at.page)
    eq(at.half, half)
    t = n
}
eq(J.choose("\\|f", "string", "6", 0), "\\6|f")
eq(J.choose("||", "pinch", "|f", 0), "\\|f")
eq(J.choose("||", "pinch", "||", 0), "||")          // never empty
eq(J.choose("||\\1", "pinch", "||", 0), "\\1")

// Adding a pinch goes on to its right string; taking it away returns to the button for it
at = J.next("\\6g", "\\6g||\\1", 0, 1); eq(at.half, 1); eq(J.pages("\\6g||\\1", 1)[at.page].items[0].field, "string")
at = J.next("\\6g||\\1", "\\6g", 1, 2); eq(at.half, 0); assert(J.pages("\\6g", 0)[at.page].items.some(i => i.field === "pinch"))
eq(J.next("\\6g||\\1", "\\6g|f\\1", 1, 2).page, 2)
// Going to the other string stays with the same kind of choice, whatever pages lie before it
at = J.pageNamed("\\2||\\5/mi^9", 1, "Hui"); eq(J.pages("\\2||\\5/mi^9", 1)[at].items[0].field, "hui")
eq(J.pageNamed("\\2||\\5", 1, "Tenths past the hui"), 0)

// Strings, hui and tenths are all numerals: each page says which it is, and so does each hui and tenth
for (const text of ["\\3g/da^7/6-s-z6-5", "\\3||\\5/mi^9", "\\li-z7-6/mi^9"]) {
    const list = J.pages(text, 1), titles = list.map(p => p.title)
    assert(titles.every(Boolean)); eq(new Set(titles).size, titles.length)
    for (const i of list.flatMap(p => p.items))
        eq(i.unit, !Number(i.value) ? "" : /hui/i.test(i.field) ? "徽" : /tenth/i.test(i.field) ? "分" : "")
}

// Characters share one lyrics line, below any sung words. A second one on the same note goes to the next free line
for (const [here, words, marks, line] of [[[], [], [], 0], [[], [], [0, 0], 0], [[0], [], [0], 1], [[0], [0], [], 1], [[], [0], [], 1],
    [[], [0], [1], 1], [[0], [1], [0], 2], [[0, 1], [0], [1], 2]]) eq(J.lineFor(here, words, marks), line)

// 撮 comes right before 反撮 in the palette
const order = cells.common.map(c => c.text)
eq(order.indexOf("||"), order.indexOf("\\|f") - 1); assert(order.includes("||"))

eq(J.choose("\\6g||\\3", "pinch", "|f"), "\\6g|f\\3")
eq(J.choose("\\6g||\\3", "pinch", "||"), "\\6g")
eq(J.choose("\\li", "inner0", "7"), "\\li-z7")
eq(J.choose("\\yin", "single", "nao"), "\\nao")

// Walk what can be reached by clicking: pages stay valid and never dead-end. The limit keeps
// this to seconds; it covers every two choices in a row and many longer series
const LIMIT = 4000
const start = ["\\3", "\\g", "\\yin", "\\li", "\\sr1", "||", "\\|f", "\\2/mi||\\5", "\\3g/da^9-s-z7"]
const seen = new Map(start.map(t => [t, 0])), queue = [...start]
let deepest = 0
for (let s; (s = queue.shift()) !== undefined;) for (const half of J.parse(s).pinch ? [0, 1] : [0]) {
    const pages = J.pages(s, half)
    assert(pages.length > 0, "no pages for " + s)
    pages.forEach((p, page) => {
        assert(p.columns <= 8 && p.items.length >= 1 && p.items.length <= 2 * p.columns, s)
        for (const i of p.items) {
            const n = J.choose(s, i.field, i.value, half)
            if (seen.has(n)) continue
            same(n)
            const at = J.next(s, n, half, page)
            assert(J.pages(n, at.half)[at.page], s + " -> " + n)
            seen.set(n, seen.get(s) + 1)
            if (seen.size < LIMIT) queue.push(n)
            deepest = seen.get(n)
        }
    })
}
assert(deepest >= 3 && queue.length === 0)
console.log("ok:", old.length, "old spellings,", seen.size, "characters reached,", cells.common.length, "+", cells.more.length, "palette cells")

// MuseScore takes every .qml that mentions its name for a plugin of its own
const fs = require("fs"), path = require("path"), root = path.join(__dirname, "..")
const read = name => fs.readFileSync(path.join(root, name), "utf8")
assert(!read("plugin/Guqin/JianzipuPopup.qml").includes("MuseScore"), "JianzipuPopup.qml must not contain the word MuseScore")

// One version number everywhere
const version = JSON.parse(read("extension/jianzipu-autostart/manifest.json")).version
assert(read("plugin/Guqin/Jianzipu-Notation.qml").includes(`version: "${version}"`), "plugin and extension versions differ")
assert(read("CHANGELOG.md").includes(`## [${version}]`), "CHANGELOG.md does not mention " + version)
