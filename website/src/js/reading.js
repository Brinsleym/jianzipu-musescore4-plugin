// SPDX-License-Identifier: GPL-3.0-only
// Reads a character out in words
import { pages, parse, write } from "./plugin.js"

const HAN = ["", "一", "二", "三", "四", "五", "六", "七", "八", "九", "十", "十一", "十二", "十三"]

const EN = {
    fingers: { da: "thumb", sh: "index finger", zh: "middle finger", mi: "ring finger", gui: "ring finger (bent)" },
    strokes: {
        g: "inward with the right middle finger", t: "outward with the right index finger", m: "inward with the right index finger",
        i: "outward with the right middle finger", b: "inward with the right thumb", u: "outward with the right thumb",
        d: "inward with the right ring finger", z: "outward with the right ring finger",
        mt: "inward and then outward with the right index finger", gi: "inward and then outward with the right middle finger",
        mg: "inward with the right index finger and then with the middle finger", dz: "inward and then outward with the right ring finger",
        j: "inward twice, quickly, with the right index finger and then the middle finger",
        csuo: "in a long chain of sounds, often seven", jsuo: "three times, quickly"
    },
    tones: { fa: "It sounds as a harmonic.", ch: "The left hand slides up into the note.", zhu: "The left hand slides down into the note." },
    marks: { start: "A passage to repeat begins here.", stop: "A phrase ends here.", end: "Go back to the 「 mark and play the passage again." },
    position(hui, tenth) {
        if (hui === "wai" || hui === "w") return "beyond hui 13"
        if (tenth === "b") return Number(hui) < 13 ? `halfway between hui ${hui} and ${Number(hui) + 1}` : "halfway beyond hui 13"
        return `at hui ${hui}${tenth ? ` and ${tenth} tenth${tenth === "1" ? "" : "s"}` : ""}`
    },
    // Where the left hand is, as in "the left thumb at hui 7"
    hand(part) {
        const where = part.hui && this.position(part.hui, part.tenth)
        return part.finger ? `the left ${this.fingers[part.finger]}${where ? ` ${where}` : ""}` : where ? `the left hand ${where}` : ""
    },
    extras(part) {
        const slide = part.slide && `Then slide ${part.slide === "s" ? "up" : "down"}${
            part.slideHui ? ` ${this.position(part.slideHui, part.slideTenth).replace(/^at/, "to")}` : ""}.`
        return [this.tones[part.tone], slide].filter(Boolean)
    },
    part(part) {
        const hand = this.hand(part), string = part.string ? `string ${part.string}` : "", other = part.inner[1]
        const open = part.place === "s" ? ", leaving them open" : part.place === "jiu" ? ", with the left hand where it was" : ""
        if (part.stroke === "f") {
            const run = part.until ? `strings ${part.string} to ${part.until}` : `several strings in a row${string ? `, starting with ${string}` : ""}`
            return [`Sweep the right index finger inward across ${run}${hand ? `, with ${hand}` : open}.`, ...this.extras(part)].join(" ")
        }
        if (part.stroke === "j" && other)
            return [`Pluck strings ${part.string} and ${other} inward, quickly one after the other, with the right index finger and then the middle finger${
                hand ? `, with ${hand}` : open}.`, ...this.extras(part)].join(" ")
        const stroke = this.strokes[part.stroke]
        const said = hand && string && stroke ? `Stop ${string} with ${hand}, and pluck it ${stroke}`
            : `${stroke ? `Pluck ${string ? `${string} ` : ""}${stroke}` : `Play ${string}`}${hand ? `, with ${hand}` : ""}`
        const place = { s: ", leaving it open", jiu: ", with the left hand where it was" }[part.place] || ""
        return [`${said}${place}.`, ...this.extras(part)].join(" ")
    },
    pinch(parts) {
        const named = parts.filter(part => part.string)
        const left = named.map(part => {
            const hand = this.hand(part)
            const how = hand ? `stopped by ${hand}` : { s: "open", jiu: "stopped where the left hand was" }[part.place]
            return how && `string ${part.string} ${how}`
        }).filter(Boolean)
        return [`Pluck ${named.length === 2 ? `strings ${named[0].string} and ${named[1].string}` : "two strings"} together${left.length ? `, with ${left.join(" and ")}` : ""}.`,
            ...named.flatMap(part => this.extras(part))].join(" ")
    },
    li(part) {
        const [from, to] = part.inner, hand = this.hand(part)
        return [`Brush quickly across ${from && to ? `strings ${from} to ${to}` : "neighbouring strings"}${hand ? `, with ${hand}` : part.place === "s" ? ", leaving them open" : ""}.`,
            ...this.extras(part)].join(" ")
    },
    slide(part) {       // 上 or 下 on its own
        const where = part.slideHui ? ` ${this.position(part.slideHui, part.slideTenth).replace(/^at/, "to")}` : ""
        return `Slide ${part.single === "s" ? "up" : "down"}${where}${part.tone ? ", gently as in 绰" : ""}.`
    },
    single: (hint, hand) => `${hint}.${hand ? ` It is ${hand}.` : ""}`
}

const ZH = {
    fingers: { da: "大指", sh: "食指", zh: "中指", mi: "名指", gui: "跪指" },
    strokes: {
        g: "右手中指向内弹", t: "右手食指向外弹", m: "右手食指向内弹", i: "右手中指向外弹", b: "右手大指向内弹", u: "右手大指向外弹",
        d: "右手名指向内弹", z: "右手名指向外弹", mt: "右手食指先向内再向外弹", gi: "右手中指先向内再向外弹", mg: "右手食指向内，接着中指向内弹",
        dz: "右手名指先向内再向外弹"
    },
    series: { j: "先抹后勾，快速连弹两声", csuo: "连着弹好几声，常见的是七声", jsuo: "快速连弹三声" },
    tones: { fa: "用泛音", ch: "左手从下方滑上来，到位得声", zhu: "左手从上方滑下来，到位得声" },
    marks: { start: "反复从这里开始", stop: "一句到这里结束", end: "回到“「”再弹一遍" },
    position(hui, tenth) {
        if (hui === "wai" || hui === "w") return "十三徽以外"
        return `${HAN[hui]}徽${tenth === "b" ? "半" : tenth ? `${HAN[tenth]}分` : ""}`
    },
    left(part) {
        if (part.place === "s") return "散音，左手不按"
        if (part.place === "jiu") return "左手留在原位"
        const where = part.hui && this.position(part.hui, part.tenth)
        return part.finger || where ? `左手${part.finger ? this.fingers[part.finger] : ""}按${where ? `在${where}` : "弦"}` : ""
    },
    extras(part) {
        return [this.tones[part.tone], part.slide && `弹响以后往${part.slide === "s" ? "上" : "下"}走${part.slideHui ? `到${this.position(part.slideHui, part.slideTenth)}` : ""}`].filter(Boolean)
    },
    part(part) {
        const pluck = part.stroke === "f" ? `右手食指向内，${part.until ? `从${HAN[part.string]}弦拂到${HAN[part.until]}弦` : `${part.string ? `从${HAN[part.string]}弦起` : ""}连着拂过几根弦`}`
            : this.series[part.stroke] ? `${part.string ? `在${HAN[part.string]}弦${part.inner[1] ? `和${HAN[part.inner[1]]}弦` : ""}上` : ""}${this.series[part.stroke]}`
            : part.stroke ? `${this.strokes[part.stroke]}${part.string ? `${HAN[part.string]}弦` : ""}` : part.string ? `弹${HAN[part.string]}弦` : ""
        const order = part.place === "s" ? [pluck, this.left(part)] : [this.left(part), pluck]
        return `${[...order, ...this.extras(part)].filter(Boolean).join("，")}。`
    },
    pinch(parts) {
        const named = parts.filter(part => part.string)
        const left = named.map(part => this.left(part) && `${HAN[part.string]}弦${this.left(part)}`).filter(Boolean)
        return `${[named.length === 2 ? `${HAN[named[0].string]}弦和${HAN[named[1].string]}弦一起弹` : "两根弦一起弹", ...left,
            ...named.flatMap(part => this.extras(part))].join("，")}。`
    },
    li(part) {
        const [from, to] = part.inner, hand = this.left(part)
        return `${[from && to ? `从${HAN[from]}弦快速连着弹到${HAN[to]}弦` : "快速连着弹过相邻的几根弦", hand, ...this.extras(part)].filter(Boolean).join("，")}。`
    },
    slide(part) {
        return `${part.tone ? "带绰，" : ""}往${part.single === "s" ? "上" : "下"}走${part.slideHui ? `到${this.position(part.slideHui, part.slideTenth)}` : ""}。`
    },
    single(hint, hand, part) {
        return `${hint}。${hand ? `${this.left(part)}。` : ""}`
    }
}

// `meanings` translates the plugin's short English hints
export function read(text, lang, meanings = {}) {
    const mark = parse(text), words = lang === "zh" ? ZH : EN
    const [first] = mark.parts
    const said = []
    if (mark.pinch)
        said.push(words.pinch(mark.parts))
    else if (first.single === "li")
        said.push(words.li(first))
    else if (first.single === "zhi" && first.inner[1])
        said.push(lang === "zh" ? `拂到${HAN[first.inner[1]]}弦为止。` : `Up to string ${first.inner[1]}, after 拂.`)
    else if (first.single === "s" || first.single === "x")
        said.push(words.slide(first))
    else if (first.single) {
        const sign = pages(write({ ...mark, start: false, stop: false, end: false }), 0).flatMap(page => page.items).find(item => item.field === "single" && item.checked)
        const hand = EN.hand(first)
        said.push(words.single(meanings[sign.hint] || sign.hint, hand, first))
    } else if (first.string || first.stroke)
        said.push(words.part(first))
    for (const name of ["start", "stop", "end"])
        if (mark[name])
            said.push(lang === "zh" ? `${words.marks[name]}。` : words.marks[name])
    return said.filter(Boolean).join(lang === "zh" ? "" : " ")
}
