.pragma library
// SPDX-License-Identifier: GPL-3.0-only

// How a jianzipu character is spelled for the two guqin fonts, and what the
// popup offers for it. The fonts turn these spellings into one drawn character,
// so they are only ever stored in the score, never shown to the user.

var FONTS = ["ShanZiJianZiPu", "Noto Qin Jianzipu"]

// Set by the first helper that starts, so opening a second score does not
// start a second one.
var helperRunning = false

var NUMERALS = ["", "一", "二", "三", "四", "五", "六", "七", "八", "九", "十", "十一", "十二", "十三"]

// box: ink of the glyph in font units [left, bottom, right, top], 1024 per em
var FIGURE_BOX = [36, -298, 876, 562]

var STROKES = [
    { value: "g", name: "勾 gou", hint: "Middle finger, inward" },
    { value: "t", name: "挑 tiao", hint: "Index finger, outward" },
    { value: "m", name: "抹 mo", hint: "Index finger, inward" },
    { value: "i", name: "剔 ti", hint: "Middle finger, outward" },
    { value: "b", name: "擘 bo", hint: "Thumb, inward" },
    { value: "u", name: "托 tuo", hint: "Thumb, outward" },
    { value: "d", name: "打 da", hint: "Ring finger, inward" },
    { value: "z", name: "摘 zhai", hint: "Ring finger, outward" }
]

// The fonts only have these together with a string number
var DOUBLE_STROKES = [
    { value: "mt", name: "抹挑 mo tiao", hint: "Index finger, inward then outward" },
    { value: "mg", name: "抹勾 mo gou", hint: "Index finger inward, then middle finger inward" },
    { value: "gi", name: "勾剔 gou ti", hint: "Middle finger, inward then outward" }
]

var PINCHES = [
    { value: "||", name: "撮 cuo", hint: "Pluck two strings at once", box: [-609, -309, 661, 1194] },
    { value: "|f", name: "反撮 fan cuo", hint: "Pluck two strings at once, reversed", box: [-630, -169, 634, 1482] }
]

var OPEN = { value: "s", name: "散 san", hint: "Open string", box: [-786, 551, -101, 776] }
var STAY = { value: "jiu", name: "就 jiu", hint: "Stay at the same position", box: [-577, 563, -227, 827] }

var FINGERS = [
    { value: "da", name: "大 da", hint: "Left thumb", box: [-660, 551, -437, 805] },
    { value: "sh", name: "食 shi", hint: "Left index finger", box: [-642, 551, -406, 796] },
    { value: "zh", name: "中 zhong", hint: "Left middle finger", box: [-699, 550, -431, 800] },
    { value: "mi", name: "名 ming", hint: "Left ring finger", box: [-732, 543, -437, 811] }
]

var TONES = [
    { value: "fa", name: "泛 fan", hint: "Harmonic", box: [-615, 830, -243, 1060] },
    { value: "ch", name: "绰 chuo", hint: "Slide up into the note", box: [-484, 853, -326, 1040] },
    { value: "zhu", name: "注 zhu", hint: "Slide down into the note", box: [-1072, -279, -799, 627] }
]

var SLIDES = [
    { value: "s", name: "上 shang", hint: "Then slide up", box: [199, 541, 697, 883] },
    { value: "x", name: "下 xia", hint: "Then slide down", box: [212, 542, 707, 898] }
]

// Characters that stand on their own
var SINGLES = [
    { value: "yin", name: "吟 yin", hint: "Narrow vibrato", box: [198, -194, 689, 424] },
    { value: "nao", name: "猱 nao", hint: "Wide vibrato", box: [202, -190, 688, 491] },
    { value: "zhu", name: "撞 zhuang", hint: "Quick slide up and back", box: [197, -203, 709, 441] },
    { value: "dou", name: "逗 dou", hint: "Quick slide up and back as the note is plucked", box: [204, -190, 682, 422] },
    { value: "jin", name: "进 jin", hint: "Slide up to the next position", box: [170, -210, 716, 446] },
    { value: "tui", name: "退 tui", hint: "Slide down to the next position", box: [181, -221, 690, 447] },
    { value: "fu", name: "复 fu", hint: "Return to the previous position", box: [197, -188, 723, 435] },
    { value: "tan", name: "淌 tang", hint: "Slow slide down", box: [205, -188, 724, 441] },
    { value: "tuo", name: "拖 tuo", hint: "Drag the finger along the string", box: [220, -202, 694, 451] },
    { value: "dai", name: "带起 dai qi", hint: "Pluck the open string with the left ring finger as it lifts", box: [152, -295, 739, 626] },
    { value: "qia", name: "掐起 qia qi", hint: "Pluck with the left thumb while another finger holds", box: [133, -295, 741, 499] },
    { value: "fan", name: "泛起 fan qi", hint: "Harmonics begin", box: [210, -203, 696, 443] },
    { value: "fanz", name: "泛止 fan zhi", hint: "Harmonics end", box: [209, -197, 717, 440] },
    { value: "li", name: "历 li", hint: "Brush quickly across neighbouring strings", box: [39, -266, 735, 642] },
    { value: "sr1", name: "散如一 san ru yi", hint: "Sound the open string together with the stopped one", box: [208, -374, 695, 716] },
    { value: "tc3s", name: "掐撮三声 qia cuo san sheng", hint: "Pinch and left-hand pluck, three sounds", box: [43, -309, 1364, 1188] }
]

function find(list, value) {
    for (var i = 0; i < list.length; i++)
        if (list[i].value === value)
            return list[i]
    return null
}

// ---- Reading and writing a character ---------------------------------------

function emptyPart() {
    return {
        single: "",                 // one of SINGLES, or "" for a string and/or stroke
        string: "", stroke: "",
        inner: ["", ""],            // string numbers inside 历 and 散如一
        place: "", finger: "",      // place: open string or stay
        hui: "", tenth: "",         // position 7.6 is hui 7, tenth 6
        tone: "",
        slide: "", slideHui: "", slideTenth: ""
    }
}

function parsePart(text) {
    var part = emptyPart()
    var head = /^\\([1-7])?(mt|mg|gi|[gtmbiudz])?(?=[\/^-]|$)/.exec(text)
    if (head && (head[1] || (head[2] && head[2].length === 1))) {
        part.string = head[1] || ""
        part.stroke = head[2] || ""
    } else {
        head = /^\\(tc3s|fanz|fan|sr1|yin|nao|zhu|dou|jin|tui|fu|tan|tuo|dai|qia|tao|li)(?=[\/^-]|$)/.exec(text)
        if (!head)
            return null
        part.single = head[1] === "tao" ? "qia" : head[1]   // two spellings of one character
    }

    var rest = text.substring(head[0].length)
    var token = /^(?:\/(jiu|wai|zhu|ch|da|fa|mi|sh|zh|1[0-3]|[1-9]|b|s)|\^(1[0-3]|[1-9])|-z(1[0-3]|[1-9])|-([1-9bwsx]))/
    var upper = "", lower = ""
    while (rest) {
        var m = token.exec(rest)
        if (!m)
            return null
        rest = rest.substring(m[0].length)
        if (m[1]) {
            if (m[1] === "s" || m[1] === "jiu") part.place = m[1]
            else if (find(FINGERS, m[1])) part.finger = m[1]
            else if (find(TONES, m[1])) part.tone = m[1]
            else if (m[1] === "wai") upper = "wai"
            else lower = m[1]
        } else if (m[2]) {
            upper = m[2]
        } else if (m[3]) {
            if (part.slide) part.slideHui = m[3]
            else part.inner[0] = m[3]
        } else if (m[4] === "s" || m[4] === "x") {
            part.slide = m[4]
        } else if (part.slide) {
            if (m[4] === "w") part.slideHui = "w"
            else part.slideTenth = m[4]
        } else {
            part.inner[1] = m[4]
        }
    }
    // A single number may be written in either place; it is the hui
    if (!upper && lower !== "b") {
        upper = lower
        lower = ""
    }
    part.hui = upper
    part.tenth = lower
    return part
}

function writePart(part) {
    var s = "\\" + (part.single || part.string + part.stroke)
    if (part.inner[0]) s += "-z" + part.inner[0]
    if (part.inner[1]) s += "-" + part.inner[1]
    if (part.place) s += "/" + part.place
    if (part.finger) s += "/" + part.finger
    if (part.hui) s += part.hui === "wai" ? "/wai" : "^" + part.hui
    if (part.tenth) s += "/" + part.tenth
    if (part.tone) s += "/" + part.tone
    if (part.slide) {
        s += "-" + part.slide
        if (part.slideHui) s += part.slideHui === "w" ? "-w" : "-z" + part.slideHui
        if (part.slideTenth) s += "-" + part.slideTenth
    }
    return s
}

function isEmpty(part) {
    return !part.single && !part.string && !part.stroke
}

// A mark is one character, or two joined by a pinch: parts[0] is drawn on the left
// and parts[1] on the right. Either may still be empty. Returns null for anything
// the fonts cannot draw as jianzipu.
function parse(text) {
    if (text === "\\|f")            // how the fonts spell 反撮 on its own
        text = "|f"
    var at = text.search(/\|[|f]/)
    if (at < 0) {
        var only = parsePart(text)
        return only && { parts: [only], pinch: "" }
    }
    var halves = [text.substring(0, at), text.substring(at + 2)].map(function(half) {
        return half ? parsePart(half) : emptyPart()
    })
    return halves[0] && halves[1] ? { parts: halves, pinch: text.substr(at, 2) } : null
}

function write(mark) {
    var text = mark.parts.map(function(part) { return isEmpty(part) ? "" : writePart(part) }).join(mark.pinch)
    return text === "|f" ? "\\|f" : text
}

function isPinch(text) {
    var mark = parse(text)
    return mark !== null && mark.pinch !== ""
}

// The part that the popup changes: with a pinch, half 0 is the left string and 1 the right one
function partOf(mark, half) {
    return mark.parts[Math.min(half || 0, mark.parts.length - 1)]
}

// ---- Changing a character ---------------------------------------------------

// Returns the new spelling after choosing `value` for `field`. Choosing what is
// already chosen takes it away again.
function choose(text, field, value, half) {
    var mark = parse(text)
    var part = partOf(mark, half)

    function toggle(key) {
        part[key] = part[key] === value ? "" : value
    }

    switch (field) {
    case "string":
        part.string = value
        break
    case "stroke":
        toggle("stroke")
        if (!part.string && !part.stroke)
            part.stroke = value
        break
    case "single":
        mark.parts[mark.parts.indexOf(part)] = emptyPart()
        partOf(mark, half).single = value
        break
    case "inner0":
    case "inner1":
        var n = field === "inner0" ? 0 : 1
        part.inner[n] = part.inner[n] === value ? "" : value
        break
    case "place":
        toggle("place")
        part.finger = part.hui = part.tenth = ""
        break
    case "finger":
        toggle("finger")
        part.place = ""
        break
    case "hui":
        toggle("hui")
        part.place = ""
        if (!part.hui || part.hui === "wai")
            part.tenth = ""
        break
    case "tenth":
    case "tone":
        toggle(field)
        break
    case "slide":
        toggle("slide")
        if (!part.slide)
            part.slideHui = part.slideTenth = ""
        break
    case "slideHui":
        toggle("slideHui")
        if (!part.slideHui || part.slideHui === "w")
            part.slideTenth = ""
        break
    case "slideTenth":
        toggle("slideTenth")
        break
    case "pinch":
        if (mark.pinch === value) {
            var left = mark.parts.filter(function(p) { return !isEmpty(p) })
            if (left.length)
                mark = { parts: [left[0]], pinch: "" }
        } else {
            if (!mark.pinch) {
                var other = emptyPart()
                var s = Number(part.string)
                other.string = String(s <= 2 ? s + 5 : s >= 6 ? s - 5 : 7)  // an octave where there is one
                mark.parts.push(other)
            }
            mark.pinch = value
        }
        break
    }
    return write(mark)
}

// Which half and page the popup goes to when a choice turned `before` into `after`
function next(before, after, half, page) {
    var had = parse(before).parts, parts = parse(after).parts
    if (parts.length > had.length)          // the right string was filled in for the user: offer to change it
        return { half: 1, page: 0 }
    if (parts.length < had.length)
        return { half: 0, page: pageNamed(after, 0, "Combined") }
    if (parts.length === 2 && isEmpty(had[half]) && isEmpty(parts[1 - half]))
        return { half: 1 - half, page: 0 }
    return { half: half, page: Math.min(page, pages(after, half).length - 1) }
}

// ---- What the popup shows ---------------------------------------------------

// Numerals can be a string, a hui or a tenth. `unit` tells them apart: 七 is string 7, 七徽 hui 7
function item(field, value, current, glyph, box, name, hint, unit) {
    return { field: field, value: value, checked: current === value, glyph: glyph, box: box, name: name, hint: hint || "", unit: unit || "" }
}

// One kind of choice, in one row or two
function page(title, items, columns) {
    return { title: title, items: items, columns: columns || items.length }
}

function items(field, list, current, spell) {
    return list.map(function(e) {
        return item(field, e.value, current, spell(e.value), e.box || FIGURE_BOX, e.name, e.hint)
    })
}

function numbers(field, to, current, prefix, box, name, unit) {
    var list = []
    for (var i = 1; i <= to; i++)
        list.push(item(field, String(i), current, prefix + i, box, name(NUMERALS[i], i), "", unit))
    return list
}

function stringPage(title, field, current, prefix, box) {
    return page(title, numbers(field, 7, current, prefix, box, function(c, i) { return c + " · " + title + " " + i }))
}

// All hui on one page. Once one is chosen, its tenths follow
function huiPages(field, hui, tenth, spelling) {
    var pages = [page(spelling.title, numbers(field, 13, hui, spelling.hui, spelling.huiBox, function(c, i) {
        return c + "徽 · " + spelling.name + " " + i
    }, "徽").concat([spelling.outside]), 7)]
    if (Number(hui))
        pages.push(page(spelling.tenthTitle, numbers(spelling.tenthField, 9, tenth, spelling.tenth, spelling.tenthBox, function(c, i) {
            return c + "分 · " + i + "/10 past the hui"
        }, "分").concat([spelling.half]), 5))
    return pages
}

function positionPages(part) {
    return huiPages("hui", part.hui, part.tenth, {
        title: "Hui", name: "Hui", hui: "^", huiBox: [-397, 717, -148, 865],
        outside: item("hui", "wai", part.hui, "/wai", [-349, 560, -191, 797], "外 wai", "Beyond hui 13"),
        tenthTitle: "Tenths past the hui", tenthField: "tenth", tenth: "/", tenthBox: [-397, 556, -148, 714],
        half: item("tenth", "b", part.tenth, "/b", [-384, 556, -149, 708], "半 ban", "Halfway to the next hui")
    })
}

function slidePages(part) {
    if (!part.slide)
        return []
    return huiPages("slideHui", part.slideHui, part.slideTenth, {
        title: "Slide to hui", name: "Slide to hui", hui: "-z", huiBox: [-690, 0, -210, 400],
        outside: item("slideHui", "w", part.slideHui, "-w", [-496, -139, -227, 404], "外 wai", "Slide beyond hui 13"),
        tenthTitle: "Slide to tenths past the hui", tenthField: "slideTenth", tenth: "-", tenthBox: [-690, -290, -210, 90],
        half: item("slideTenth", "b", part.slideTenth, "-b", [-677, -290, -214, 98], "半 ban", "Halfway to the next hui")
    })
}

function handPage(part) {
    var spell = function(v) { return "/" + v }
    return page("Left hand", items("place", [OPEN], part.place, spell)
        .concat(items("finger", FINGERS, part.finger, spell))
        .concat(items("place", [STAY], part.place, spell)))
}

function signPage(part) {
    return page("Signs", items("single", SINGLES, part.single, function(v) { return "\\" + v }), 8)
}

// Pages of buttons for the character `text`, most useful first
function pages(text, half) {
    var mark = parse(text)
    if (!mark)
        return []
    var part = partOf(mark, half)
    var middle = [-695, -8, -207, 389]

    if (part.single === "li") {
        return [stringPage("First string", "inner0", part.inner[0], "-z", middle),
                stringPage("Last string", "inner1", part.inner[1], "-", [-695, -300, -210, 99]),
                handPage(part)].concat(positionPages(part), [signPage(part)])
    }
    if (part.single === "sr1")
        return [stringPage("String", "inner0", part.inner[0], "-z", middle), signPage(part)]
    if (part.single)
        return [signPage(part)]

    var strings = stringPage("String", "string", part.string, "\\", [140, -120, 772, 494])
    var pinches = items("pinch", PINCHES, mark.pinch, function(v) { return v })
    if (isEmpty(part))          // half of a pinch that has no string yet
        return [strings, page("Pinch", pinches)]

    var spell = function(v) { return "\\" + part.string + v }
    var strokes = page("Right hand", items("stroke", STROKES, part.stroke, spell))
    var hand = [handPage(part)].concat(positionPages(part),
        [page("Tone and slide", items("tone", TONES, part.tone, function(v) { return "/" + v })
            .concat(items("slide", SLIDES, part.slide, function(v) { return "-" + v })))],
        slidePages(part))
    if (!part.string)
        return [strings, strokes].concat(hand)

    var combined = page("Combined", items("stroke", DOUBLE_STROKES, part.stroke, spell).concat(pinches))
    if (mark.pinch)
        return [strings, strokes, combined].concat(hand)
    return [strokes, combined].concat(hand, [strings])
}

// The page with this title, or the first one
function pageNamed(text, half, title) {
    var titles = pages(text, half).map(function(p) { return p.title })
    return Math.max(0, titles.indexOf(title))
}

// The page to open on: the first kind of choice, where its current value is
function firstPage(text, half) {
    var list = pages(text, half)
    for (var i = 0; i < list.length; i++)
        for (var j = 0; j < list[i].items.length; j++)
            if (list[i].items[j].checked && list[i].items[j].field === list[0].items[0].field)
                return i
    return 0
}

// ---- Lyrics lines -----------------------------------------------------------

// The lyrics line for a character that was just added. `here` holds the lines its note
// already uses, `words` those with sung words, `marks` those with other jianzipu.
function lineFor(here, words, marks) {
    var first = marks.length ? Math.min.apply(null, marks) : words.length ? Math.max.apply(null, words) + 1 : 0
    var line = first
    while (here.indexOf(line) >= 0 || (line !== first && words.indexOf(line) >= 0))
        line++
    return line
}

// ---- What the palette holds -------------------------------------------------

function paletteCells() {
    var common = [], more = []

    function add(list, text, name) {
        list.push({ text: text, name: name })
    }
    function addSingles(values) {
        values.forEach(function(v) {
            var s = find(SINGLES, v)
            add(common, "\\" + v, s.name + ": " + s.hint)
        })
    }

    for (var i = 1; i <= 7; i++)
        add(common, "\\" + i, NUMERALS[i] + ": String " + i)
    STROKES.forEach(function(s) { add(common, "\\" + s.value, s.name + ": " + s.hint) })
    addSingles(["li"])
    PINCHES.forEach(function(p) { add(common, write({ parts: [emptyPart(), emptyPart()], pinch: p.value }), p.name + ": " + p.hint) })
    addSingles(["tc3s", "sr1", "fan", "fanz"])
    addSingles(["yin", "nao", "zhu", "dou", "jin", "tui", "fu", "tan", "tuo", "dai", "qia"])

    STROKES.concat(DOUBLE_STROKES).forEach(function(s) {
        for (var i = 1; i <= 7; i++)
            add(more, "\\" + i + s.value, s.name + ", string " + i + ": " + s.hint)
    })
    return { common: common, more: more }
}
