// SPDX-License-Identifier: GPL-3.0-only
// node tests/test.js
const assert = require("assert"), fs = require("fs"), path = require("path"), vm = require("vm")
const J = require("../tools/jianzipu-node.js")
const read = name => fs.readFileSync(path.join(__dirname, "..", name), "utf8")
const eq = (a, b) => assert.strictEqual(a, b)
const same = t => eq(J.write(J.parse(t)), t)

// Every spelling the popup and palette produce reads back unchanged
const cells = J.paletteCells()
for (const c of [...cells.common, ...cells.more]) same(c.text)
eq(new Set([...cells.common, ...cells.more].map(c => c.text)).size, cells.common.length + cells.more.length)
for (const t of ["\\3g/da^9", "\\6g/mi^7/6", "\\3g/s", "\\5g/jiu", "\\5t/zh^9/fa", "\\5g/da^10/zhu", "\\3g/da^9-s-z7-6",
    "\\3g-x-w", "\\li-z7-6/mi^9", "\\sr1-z3", "\\6g/da^9||\\3/s", "\\4/da^10|f\\7/s", "\\1g/mi/wai", "\\5g/mi^7/b",
    "[", ".", "]", "[.]", "[\\3g/da^7/6.]", "[\\6g/da^9||\\3/s]", "[\\|f.", "\\yin.", "\\3g/da^9-s-z7-6.]",
    "||", "\\|f", "\\6||", "||\\1", "\\6|f", "|f\\1", "\\f", "\\1f/s-zhi-3", "\\1f/da^9/zhu-zhi-7-s-z7-6", "\\2j-3/s", "\\2j-3/da^9/ch-x",
    "\\csuo", "\\3csuo/da^9", "\\4jsuo/fa", "\\6f/da^9||\\1j", "\\zhi", "\\zhi-3", "[\\2j-3/s.]",
    "\\5dz", "\\5dz/gui^5/6", "\\3dz/s", "[\\7dz/mi^10/zhu-x||\\1dz.]", "\\3g/gui^6/4/ch-s-z5-9", "\\5mg/gui", "\\3g/gui/wai", "\\qia/gui^5/6", "\\6/gui^5/6||\\3/s", "\\6/s|f\\3/gui^13/b",
    "\\s", "\\x", "\\s-w", "\\s-z10", "\\x-z7", "\\s-z7-9", "\\s/ch-z5-9", "[\\s-z7-9.]"]) same(t)

// Spellings from the old plugin are understood
eq(J.write(J.parse("\\4/da/10||\\7/s")), "\\4/da^10||\\7/s")
eq(J.write(J.parse("\\tao")), "\\qia")
eq(J.parse("\\g/7^6").parts[0].hui, "6")      // as drawn: 6 above 7
eq(J.write(J.parse("\\5g/mi^9/fa")), "\\5g/mi^9/fa")

// Every spelling in the original Guqin JianZiPu Editor (V5.26) is still readable
const old = require("./old-spellings.json")
assert(old.length > 200)
for (const t of old) assert(J.parse(t), "cannot read " + t)

for (const t of ["", "pizz.", "3", "/2", "\\", "\\8", "\\mt", "\\dz", "\\3g/xx", "\\3g||x", "\\3q", "\\3g da", "3.", "[pizz.]", "\\3g].", ".\\3g", "][",
    // the font has no drawing for these
    "\\3csuo/ch", "\\3jsuo||\\1", "\\1f-zhi-3||\\2", "\\2j-3||\\1", "\\3g-zhi-5", "\\f-zhi-3", "\\j-3", "\\1f-3", "\\2j-9", "\\zhi-9", "\\zhi-3/s", "\\1f-zhi",
    "\\s/da", "\\s^7", "\\s/s", "\\s-s", "\\s/fa", "\\x/zhu", "\\s||\\3", "\\3||\\x", "\\3s"]) eq(J.parse(t), null)

// The popup opens where the current technique is
for (const [t, page] of [["\\5", 0], ["\\5t", 0], ["\\4mt", 1], ["\\g", 0], ["\\yin", 0], ["\\fan", 0], ["\\li", 0], ["\\6g||\\3", 0], ["||", 0]])
    eq(J.firstPage(t), page)

// Marks of older versions get the spellings of the new font, one line at a time
eq(J.respell(["\\4/da/10||\\7/s"]), "\\4/da^10||\\7/s")
eq(J.respell(["\\3g/7", "\\tao"]), "\\3g^7\n\\qia")
eq(J.respell(["\\3g", "pizz."]), null)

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
    eq(values("finger"), "da,sh,zh,mi,gui")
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

// 掐起 can say which finger holds the string, and where. 爪起 is a sign of its own, not 撞 and a letter
t = J.choose("\\qia", "finger", "mi"); eq(t, "\\qia/mi")
t = J.choose(t, "hui", "10"); eq(t, "\\qia/mi^10")
t = J.choose(t, "tenth", "8"); eq(t, "\\qia/mi^10/8")
eq(J.choose(t, "hui", "wai"), "\\qia/mi/wai")
eq(J.choose(J.choose("\\qia/mi^10", "hui", "10"), "finger", "mi"), "\\qia")
eq(J.choose("\\qia/mi^10", "single", "zhua"), "\\zhua")
eq(J.parse("\\zhua").parts[0].single, "zhua"); eq(J.parse("\\zhu").parts[0].single, "zhu")
eq(J.pages("\\qia").map(p => p.title).join(), "Signs,Left hand,Hui,Repeat and phrase")
eq(J.pages("\\qia/mi^10").map(p => p.title).join(), "Signs,Left hand,Hui,Tenths past the hui,Repeat and phrase")
eq(J.pages("\\zhua").map(p => p.title).join(), "Signs,Repeat and phrase")

// 上 and 下 on their own say where they lead, and nothing else
t = J.choose("\\jin", "single", "s"); eq(t, "\\s")
t = J.choose(t, "slideHui", "7"); eq(t, "\\s-z7"); eq(J.next("\\s", t, 0, 1).page, 1)
t = J.choose(t, "slideTenth", "9"); eq(t, "\\s-z7-9")
t = J.choose(t, "tone", "ch"); eq(t, "\\s/ch-z7-9")
t = J.choose(t, "single", "x"); eq(t, "\\x/ch-z7-9")
eq(J.choose(t, "tone", "ch"), "\\x-z7-9"); eq(J.choose(t, "slideHui", "7"), "\\x/ch"); eq(J.choose(t, "slideHui", "w"), "\\x/ch-w")
eq(J.choose(t, "single", "jin"), "\\jin"); eq(J.choose("\\s", "single", "s"), "\\s"); eq(J.choose("\\3g-s-z7", "slide", "x"), "\\3g-x-z7")
eq(J.pages(t).map(p => p.title).join(), "Slide,Slide to hui,Slide to tenths past the hui,Signs,Repeat and phrase")
assert(J.pages(t).flatMap(p => p.items).every(i => !["string", "stroke", "finger", "pinch"].includes(i.field)))

// 拂 can say where it ends, 蠲 can have two strings. Both go away with the technique, and neither fits into a pinch
const titles = (t, half) => J.pages(t, half).map(p => p.title), offers = (t, field) => J.pages(t).flatMap(p => p.items).filter(i => i.field === field).length
t = J.choose("\\1/s", "stroke", "f"); eq(t, "\\1f/s"); eq(titles(t)[1], "Last string"); eq(offers(t, "pinch"), 2)
t = J.choose(t, "until", "3"); eq(t, "\\1f/s-zhi-3"); eq(offers(t, "pinch"), 0)
eq(J.choose(t, "until", "3"), "\\1f/s"); eq(J.choose(t, "stroke", "g"), "\\1g/s"); eq(J.choose(t, "stroke", "f"), "\\1/s")
t = J.choose("\\2j/s", "inner1", "3"); eq(t, "\\2j-3/s"); eq(titles(t)[1], "Second string"); eq(offers(t, "pinch"), 0)
eq(J.choose(t, "stroke", "f"), "\\2f/s"); eq(titles("\\2j||\\1").includes("Second string"), false)
eq(offers("\\3csuo", "tone"), 1); eq(offers("\\3g", "tone"), 3); eq(J.choose("\\3g/da/ch", "stroke", "csuo"), "\\3csuo/da")
eq(J.pages("\\3||\\1")[1].items.length, 10); eq(J.pages("\\3g")[0].items.length, 12)
eq(titles("\\zhi").join(), "Last string,Signs,Repeat and phrase"); eq(J.choose("\\zhi", "inner1", "3"), "\\zhi-3")

// 「, 。 and 从「再作 stand around any character, or alone, and stay while the character changes
t = J.choose("\\3g", "stop", "stop"); eq(t, "\\3g.")
t = J.choose(t, "start", "start"); eq(t, "[\\3g.")
t = J.choose(t, "end", "end"); eq(t, "[\\3g.]")
t = J.choose(t, "finger", "da"); eq(t, "[\\3g/da.]")
t = J.choose(t, "pinch", "||"); eq(t, "[\\3g/da||\\7.]")
for (const half of [0, 1]) eq(J.choose(t, "stop", "stop", half), "[\\3g/da||\\7]")
t = J.choose(t, "pinch", "||"); eq(t, "[\\3g/da.]")
eq(J.choose("[\\yin", "single", "nao"), "[\\nao")
eq(J.choose(".", "stop", "stop"), ".")          // never empty
eq(J.choose(".", "string", "3"), "\\3.")
eq(J.choose("]", "single", "zhua"), "\\zhua]")
eq(J.pages("]").map(p => p.title).join(), "Repeat and phrase,String,Signs")
eq(J.next(".", "\\3.", 0, 1).page, 0)

// Dropped on a note that has a character, they join it. Two characters stay apart
for (const [a, b, joined] of [["\\3g", ".", "\\3g."], ["[\\3g.", "]", "[\\3g.]"], ["\\3g.", ".", "\\3g."], ["[", ".", "[."],
    ["]", "\\6||\\1", "\\6||\\1]"], ["\\3g", "\\4", null], ["\\3g.", "[\\4", null], ["la", ".", null]]) eq(J.join(a, b), joined)

// The text moves by half of what stands on one side only. Alone, nothing moves
for (const t of ["\\3g", "[", ".]", "la"]) eq(J.shift(t), 0)
assert(J.shift("[\\3g") < 0 && J.shift("\\3g.") > 0 && J.shift("\\3g.]") > J.shift("[\\3g.]"))

// Walk what can be reached by clicking: pages stay valid and never dead-end. The limit keeps
// this to seconds; it covers every two choices in a row and many longer series
const LIMIT = 4000
const ink = vm.runInNewContext(read("plugin/Guqin/ink.js").replace(".pragma library", "") + "; BOXES")
const start = ["[", "\\6-s||\\1.", "\\3", "\\g", "\\yin", "\\qia", "\\li", "\\sr1", "||", "\\|f", "\\2/mi||\\5", "\\3g/da^9-s-z7", "\\1f/s-zhi-3", "\\2j-3/s", "\\csuo", "\\zhi", "\\s-z7"]
const seen = new Map(start.map(t => [t, 0])), queue = [...start]
let deepest = 0
for (let s; (s = queue.shift()) !== undefined;) for (const half of J.parse(s).pinch ? [0, 1] : [0]) {
    const pages = J.pages(s, half)
    assert(pages.length > 0, "no pages for " + s)
    pages.forEach((p, page) => {
        assert(p.columns <= 9 && p.items.length >= 1 && p.items.length <= 3 * p.columns, s)
        for (const i of p.items) {
            assert(ink[i.glyph], "ink.js does not have " + i.glyph)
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
assert(!read("plugin/Guqin/JianzipuPopup.qml").includes("MuseScore"), "JianzipuPopup.qml must not contain the word MuseScore")

// One version number everywhere
const version = JSON.parse(read("extension/jianzipu-autostart/manifest.json")).version
assert(read("plugin/Guqin/Jianzipu-Notation.qml").includes(`version: "${version}"`), "plugin and extension versions differ")
assert(read("CHANGELOG.md").includes(`## [${version}]`), "CHANGELOG.md does not mention " + version)
