.pragma library
// SPDX-License-Identifier: GPL-3.0-only

// How a jianzipu character is spelled for the guqin font, and what the popup
// offers for it. The font turns these spellings into one drawn character, so
// they are only ever stored in the score, never shown to the user.

var FONT = "Jianzipu Kai"
var OLD_FONTS = ["ShanZiJianZiPu", "Noto Qin Jianzipu"]     // up to version 1.1

// Set by the first helper that starts, so opening a second score does not
// start a second one.
var helperRunning = false

var NUMERALS = ["", "一", "二", "三", "四", "五", "六", "七", "八", "九", "十", "十一", "十二", "十三"]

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

// Several sounds in one character. `alone`: no 绰 or 注, and not in a pinch
var SERIES = [
    { value: "f", name: "拂 fu", hint: "Index finger, inward across several strings in a row" },
    { value: "j", name: "蠲 juan", hint: "抹 then 勾, quickly on the same string" },
    { value: "csuo", name: "长锁 chang suo", hint: "A long chain of sounds on one string, often seven", alone: true },
    { value: "jsuo", name: "急锁 ji suo", hint: "锁 played fast, three sounds on one string", alone: true }
]

// The font only has these together with a string number
var DOUBLE_STROKES = [
    { value: "mt", name: "抹挑 mo tiao", hint: "Index finger, inward then outward" },
    { value: "mg", name: "抹勾 mo gou", hint: "Index finger inward, then middle finger inward" },
    { value: "gi", name: "勾剔 gou ti", hint: "Middle finger, inward then outward" },
    { value: "dz", name: "打摘 da zhai", hint: "Ring finger, inward then outward" }
]

var PINCHES = [
    { value: "||", name: "撮 cuo", hint: "Pluck two strings at once" },
    { value: "|f", name: "反撮 fan cuo", hint: "Pluck two strings at once, reversed" }
]

var OPEN = { value: "s", name: "散 san", hint: "Open string" }
var STAY = { value: "jiu", name: "就 jiu", hint: "Stay at the same position" }

var FINGERS = [
    { value: "da", name: "大 da", hint: "Left thumb" },
    { value: "sh", name: "食 shi", hint: "Left index finger" },
    { value: "zh", name: "中 zhong", hint: "Left middle finger" },
    { value: "mi", name: "名 ming", hint: "Left ring finger" },
    { value: "gui", name: "跪 gui", hint: "Left ring finger, bent, pressing with the back of its last joint" }
]

var TONES = [
    { value: "fa", name: "泛 fan", hint: "Harmonic" },
    { value: "ch", name: "绰 chuo", hint: "Slide up into the note" },
    { value: "zhu", name: "注 zhu", hint: "Slide down into the note" }
]

var SLIDES = [
    { value: "s", name: "上 shang", hint: "Then slide up" },
    { value: "x", name: "下 xia", hint: "Then slide down" }
]

// Characters that stand on their own
var SINGLES = [
    { value: "yin", name: "吟 yin", hint: "Narrow vibrato" },
    { value: "nao", name: "猱 nao", hint: "Wide vibrato" },
    { value: "zhu", name: "撞 zhuang", hint: "Quick slide up and back" },
    { value: "dou", name: "逗 dou", hint: "Quick slide up and back as the note is plucked" },
    { value: "jin", name: "进 jin", hint: "Slide up to the next position" },
    { value: "tui", name: "退 tui", hint: "Slide down to the next position" },
    { value: "s", name: "上 shang", hint: "Slide up, under the note that it reaches" },
    { value: "x", name: "下 xia", hint: "Slide down, under the note that it reaches" },
    { value: "fu", name: "复 fu", hint: "Return to the previous position" },
    { value: "tan", name: "淌 tang", hint: "Slow slide down" },
    { value: "tuo", name: "拖 tuo", hint: "Drag the finger along the string" },
    { value: "dai", name: "带起 dai qi", hint: "Pluck the open string with the left ring finger as it lifts" },
    { value: "qia", name: "掐起 qia qi", hint: "Pluck with the left thumb while another finger holds" },
    { value: "zhua", name: "爪起 zhua qi", hint: "Pluck the open string with the left thumb as it lifts" },
    { value: "fan", name: "泛起 fan qi", hint: "Harmonics begin" },
    { value: "fanz", name: "泛止 fan zhi", hint: "Harmonics end" },
    { value: "li", name: "历 li", hint: "Brush quickly across neighbouring strings" },
    { value: "sr1", name: "散如一 san ru yi", hint: "Sound the open string together with the stopped one" },
    { value: "tc3s", name: "掐撮三声 qia cuo san sheng", hint: "Pinch and left-hand pluck, three sounds" },
    { value: "zhi", name: "至 zhi", hint: "Up to this string, after 拂" }
]

// Marks beside a character. The font draws each on its own, so they go with every character
var MARKS = [
    { value: "start", glyph: "[", name: "「 gou hao", hint: "A repeated passage begins" },
    { value: "stop", glyph: ".", name: "。 ju hao", hint: "A phrase ends" },
    { value: "end", glyph: "]", name: "从「再作 cong gou zai zuo", hint: "Repeat from the 「 mark" }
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
        inner: ["", ""],            // string numbers inside 历, 散如一 and 至; inner[1] is also the second string of 蠲
        until: "",                  // the string where 拂 ends
        place: "", finger: "",      // place: open string or stay
        hui: "", tenth: "",         // position 7.6 is hui 7, tenth 6
        tone: "",
        slide: "", slideHui: "", slideTenth: ""      // the two positions also belong to 上 or 下 on its own
    }
}

function parsePart(text) {
    var part = emptyPart()
    var head = /^\\([1-7])?(mt|mg|gi|dz|csuo|jsuo|[gtmbiudzfj])?(?=[\/^-]|$)/.exec(text)
    if (head && (head[1] || (head[2] && !find(DOUBLE_STROKES, head[2])))) {
        part.string = head[1] || ""
        part.stroke = head[2] || ""
    } else {
        head = /^\\(tc3s|fanz|fan|sr1|yin|nao|zhua|zhu|dou|jin|tui|fu|tan|tuo|dai|qia|tao|li|zhi|s|x)(?=[\/^-]|$)/.exec(text)
        if (!head)
            return null
        part.single = head[1] === "tao" ? "qia" : head[1]   // two spellings of one character
    }

    var rest = text.substring(head[0].length)
    var token = /^(?:\/(jiu|wai|gui|zhu|ch|da|fa|mi|sh|zh|1[0-3]|[1-9]|b|s)|\^(1[0-3]|[1-9])|-z(1[0-3]|[1-9])|-([1-9bwsx])|-zhi-([1-7]))/
    var sliding = isSlide(part), upper = "", lower = ""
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
        } else if (m[5]) {
            part.until = m[5]
        } else if (m[3]) {
            if (sliding || part.slide) part.slideHui = m[3]
            else part.inner[0] = m[3]
        } else if (m[4] === "s" || m[4] === "x") {
            part.slide = m[4]
        } else if (sliding || part.slide) {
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
    return isDrawn(part) ? part : null
}

// 上 or 下 on its own
function isSlide(part) {
    return part.single === "s" || part.single === "x"
}

// Whether the font draws the parts of a slide on its own, 拂, 蠲, 长锁, 急锁 and 至 together
function isDrawn(part) {
    var series = find(SERIES, part.stroke)
    if (part.until && !(part.stroke === "f" && part.string))
        return false
    if (isSlide(part))
        return !(part.place || part.finger || part.hui || part.tenth || part.slide) && (!part.tone || part.tone === "ch")
    if (part.single === "zhi")
        return !part.inner[0] && Number(part.inner[1] || 1) <= 7
            && !(part.place || part.finger || part.hui || part.tenth || part.tone || part.slide)
    if (!series)
        return true
    if (part.inner[0] || (part.inner[1] && !(part.stroke === "j" && part.string && Number(part.inner[1]) <= 7)))
        return false
    return !(series.alone && (part.tone === "ch" || part.tone === "zhu"))
}

// 长锁, 急锁, 蠲 on two strings and 拂 with its last string fill the whole character
function canPinch(part) {
    var series = find(SERIES, part.stroke)
    return part.single !== "zhi" && !isSlide(part) && !(series && (series.alone || part.inner[1] || part.until))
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
    if (part.until) s += "-zhi-" + part.until
    if (part.slide || isSlide(part)) {
        if (part.slide) s += "-" + part.slide
        if (part.slideHui) s += part.slideHui === "w" ? "-w" : "-z" + part.slideHui
        if (part.slideTenth) s += "-" + part.slideTenth
    }
    return s
}

function isEmpty(part) {
    return !part.single && !part.string && !part.stroke
}

// A mark is one character, or two joined by a pinch: parts[0] is drawn on the left
// and parts[1] on the right. Either may still be empty. The signs of MARKS stand around it,
// or alone. Returns null for anything the font cannot draw as jianzipu.
function parse(text) {
    var around = /^(\[?)(.*?)(\.?)(\]?)$/.exec(text)
    if (!around || !text)
        return null
    text = around[2]
    if (text === "\\|f")            // how the font spells 反撮 on its own
        text = "|f"
    var at = text.search(/\|[|f]/)
    var parts = (at < 0 ? [text] : [text.substring(0, at), text.substring(at + 2)]).map(function(part) {
        return part ? parsePart(part) : emptyPart()
    })
    return parts.indexOf(null) >= 0 || (at >= 0 && !parts.every(canPinch)) ? null : {
        parts: parts, pinch: at < 0 ? "" : text.substr(at, 2),
        start: around[1] !== "", stop: around[3] !== "", end: around[4] !== ""
    }
}

function write(mark) {
    var text = mark.parts.map(function(part) { return isEmpty(part) ? "" : writePart(part) }).join(mark.pinch)
    return (mark.start ? "[" : "") + (text === "|f" ? "\\|f" : text) + (mark.stop ? "." : "") + (mark.end ? "]" : "")
}

// Only signs of MARKS, without a character
function isBare(mark) {
    return !mark.pinch && isEmpty(mark.parts[0])
}

// MuseScore centres the whole text under the note. This is how far to move it to the right,
// in thousandths of the font size, so that the character itself is centred
function shift(text) {
    var mark = parse(text)
    if (!mark || isBare(mark))
        return 0
    var left = !mark.start ? 0 : mark.pinch && mark.parts[0].slide ? 720 : 390      // a slide stands there
    return ((mark.stop ? 325 : 0) + (mark.end ? 435 : 0) - left) / 2
}

// One text for two on the same note, if one of them only has signs of MARKS. Otherwise null
function join(first, second) {
    var a = parse(first), b = parse(second)
    if (!a || !b || !(isBare(a) || isBare(b)))
        return null
    var mark = isBare(a) ? b : a, other = mark === a ? b : a
    MARKS.forEach(function(m) { mark[m.value] = mark[m.value] || other[m.value] })
    return write(mark)
}

function isPinch(text) {
    var mark = parse(text)
    return mark !== null && mark.pinch !== ""
}

// The part that the popup changes: with a pinch, half 0 is the left string and 1 the right one
function partOf(mark, half) {
    return mark.parts[Math.min(half || 0, mark.parts.length - 1)]
}

// The text of a mark as the font spells it: one character per line. Older fonts also knew
// other spellings. Returns null if a line is not jianzipu
function respell(lines) {
    var marks = lines.map(parse)
    return marks.indexOf(null) < 0 ? marks.map(write).join("\n") : null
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
    case "start":
    case "stop":
    case "end":
        mark[field] = !mark[field]
        if (isBare(mark) && !(mark.start || mark.stop || mark.end))
            mark[field] = true          // never empty
        break
    case "string":
        part.string = value
        break
    case "stroke":
        toggle("stroke")
        if (!part.string && !part.stroke)
            part.stroke = value
        part.until = ""
        part.inner = ["", ""]
        if ((find(SERIES, part.stroke) || {}).alone && part.tone !== "fa")
            part.tone = ""
        break
    case "single":
        var fresh = emptyPart()
        fresh.single = value
        if (isSlide(part) && isSlide(fresh)) {       // only the direction changes
            fresh.tone = part.tone
            fresh.slideHui = part.slideHui
            fresh.slideTenth = part.slideTenth
        }
        mark.parts[mark.parts.indexOf(part)] = fresh
        break
    case "inner0":
    case "inner1":
        var n = field === "inner0" ? 0 : 1
        part.inner[n] = part.inner[n] === value ? "" : value
        break
    case "until":
        toggle("until")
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
            if (left.length) {
                mark.parts = [left[0]]
                mark.pinch = ""
            }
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
    if (isBare(parse(before)))              // a sign got its character
        return { half: 0, page: isBare(parse(after)) ? page : 0 }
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
function item(field, value, current, glyph, name, hint, unit) {
    return { field: field, value: value, checked: current === value, glyph: glyph, name: name, hint: hint || "", unit: unit || "" }
}

// One kind of choice, in one row or more
function page(title, items, columns) {
    return { title: title, items: items, columns: columns || items.length }
}

function items(field, list, current, spell) {
    return list.map(function(e) {
        return item(field, e.value, current, spell(e.value), e.name, e.hint)
    })
}

function numbers(field, to, current, prefix, name, unit) {
    var list = []
    for (var i = 1; i <= to; i++)
        list.push(item(field, String(i), current, prefix + i, name(NUMERALS[i], i), "", unit))
    return list
}

function stringPage(title, field, current, prefix) {
    return page(title, numbers(field, 7, current, prefix, function(c, i) { return c + " · " + title + " " + i }))
}

// All hui on one page. Once one is chosen, its tenths follow
function huiPages(field, hui, tenth, spelling) {
    var pages = [page(spelling.title, numbers(field, 13, hui, spelling.hui, function(c, i) {
        return c + "徽 · " + spelling.name + " " + i
    }, "徽").concat([spelling.outside]), 7)]
    if (Number(hui))
        pages.push(page(spelling.tenthTitle, numbers(spelling.tenthField, 9, tenth, spelling.tenth, function(c, i) {
            return c + "分 · " + i + "/10 past the hui"
        }, "分").concat([spelling.half]), 5))
    return pages
}

function positionPages(part) {
    return huiPages("hui", part.hui, part.tenth, {
        title: "Hui", name: "Hui", hui: "^",
        outside: item("hui", "wai", part.hui, "/wai", "外 wai", "Beyond hui 13"),
        tenthTitle: "Tenths past the hui", tenthField: "tenth", tenth: "/",
        half: item("tenth", "b", part.tenth, "/b", "半 ban", "Halfway to the next hui")
    })
}

function slidePages(part) {
    if (!part.slide && !isSlide(part))
        return []
    return huiPages("slideHui", part.slideHui, part.slideTenth, {
        title: "Slide to hui", name: "Slide to hui", hui: "-z",
        outside: item("slideHui", "w", part.slideHui, "-w", "外 wai", "Slide beyond hui 13"),
        tenthTitle: "Slide to tenths past the hui", tenthField: "slideTenth", tenth: "-",
        half: item("slideTenth", "b", part.slideTenth, "-b", "半 ban", "Halfway to the next hui")
    })
}

function handPage(part) {
    var spell = function(v) { return "/" + v }
    return page("Left hand", items("place", [OPEN], part.place, spell)
        .concat(items("finger", FINGERS, part.finger, spell))
        .concat(items("place", [STAY], part.place, spell)))
}

function signPage(part) {
    return page("Signs", items("single", SINGLES, part.single, function(v) { return "\\" + v }), 7)
}

// The same for both strings of a pinch
function marksPage(mark) {
    return page("Repeat and phrase", MARKS.map(function(m) {
        return item(m.value, m.value, mark[m.value] ? m.value : "", m.glyph, m.name, m.hint)
    }))
}

// Pages of buttons for the character `text`, most useful first
function pages(text, half) {
    var mark = parse(text)
    if (!mark)
        return []
    var part = partOf(mark, half)
    if (isBare(mark))
        return [marksPage(mark), stringPage("String", "string", "", "\\"), signPage(part)]
    return characterPages(mark, part).concat([marksPage(mark)])
}

function characterPages(mark, part) {
    if (part.single === "li") {
        return [stringPage("First string", "inner0", part.inner[0], "-z"),
                stringPage("Last string", "inner1", part.inner[1], "-"),
                handPage(part)].concat(positionPages(part), [signPage(part)])
    }
    if (part.single === "sr1")
        return [stringPage("String", "inner0", part.inner[0], "-z"), signPage(part)]
    if (part.single === "zhi")
        return [stringPage("Last string", "inner1", part.inner[1], "-zhi-"), signPage(part)]
    if (isSlide(part)) {
        return [page("Slide", items("single", SINGLES.filter(function(s) { return isSlide({ single: s.value }) }), part.single, function(v) { return "\\" + v })
            .concat(items("tone", [TONES[1]], part.tone, function(v) { return "/" + v })))].concat(slidePages(part), [signPage(part)])
    }
    if (part.single === "qia")      // the finger that holds, and where
        return [signPage(part), page("Left hand", items("finger", FINGERS, part.finger, function(v) { return "/" + v }))]
            .concat(positionPages(part))
    if (part.single)
        return [signPage(part)]

    var strings = stringPage("String", "string", part.string, "\\")
    var pinches = items("pinch", PINCHES, mark.pinch, function(v) { return v })
    if (isEmpty(part))          // half of a pinch that has no string yet
        return [strings, page("Pinch", pinches)]

    var spell = function(v) { return "\\" + part.string + v }
    var series = find(SERIES, part.stroke) || {}
    var strokes = [page("Right hand", items("stroke", STROKES.concat(SERIES.filter(function(s) {
        return !(mark.pinch && s.alone)
    })), part.stroke, spell), 8)]
    if (part.string && !mark.pinch && part.stroke === "f")
        strokes.push(stringPage("Last string", "until", part.until, "-zhi-"))
    if (part.string && !mark.pinch && part.stroke === "j")
        strokes.push(stringPage("Second string", "inner1", part.inner[1], "-"))
    var hand = [handPage(part)].concat(positionPages(part),
        [page("Tone and slide", items("tone", series.alone ? TONES.slice(0, 1) : TONES, part.tone, function(v) { return "/" + v })
            .concat(items("slide", SLIDES, part.slide, function(v) { return "-" + v })))],
        slidePages(part))
    if (!part.string)
        return [strings].concat(strokes, hand)

    var combined = page("Combined", items("stroke", DOUBLE_STROKES, part.stroke, spell).concat(canPinch(part) ? pinches : []))
    if (mark.pinch)
        return [strings].concat(strokes, [combined], hand)
    return strokes.concat([combined], hand, [strings])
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
    SERIES.forEach(function(s) { add(common, "\\" + s.value, s.name + ": " + s.hint) })
    addSingles(["zhi", "li"])
    PINCHES.forEach(function(p) { add(common, write({ parts: [emptyPart(), emptyPart()], pinch: p.value }), p.name + ": " + p.hint) })
    addSingles(["tc3s", "sr1", "fan", "fanz"])
    addSingles(["yin", "nao", "zhu", "dou", "jin", "tui", "s", "x", "fu", "tan", "tuo", "dai", "qia", "zhua"])
    MARKS.forEach(function(m) { add(common, m.glyph, m.name + ": " + m.hint) })

    STROKES.concat(DOUBLE_STROKES, SERIES).forEach(function(s) {
        for (var i = 1; i <= 7; i++)
            add(more, "\\" + i + s.value, s.name + ", string " + i + ": " + s.hint)
    })
    return { common: common, more: more }
}
