// SPDX-License-Identifier: GPL-3.0-only
// What a character means on the instrument: which string, where along it, and which sound that gives

// How far the hui are from the bridge, as a part of the string
export const HUI = [1 / 8, 1 / 6, 1 / 5, 1 / 4, 1 / 3, 2 / 5, 1 / 2, 3 / 5, 2 / 3, 3 / 4, 4 / 5, 5 / 6, 7 / 8]
const OUTSIDE = .905            // 外, between hui 13 and the end of the string

// Standard tuning, C D F G A c d
export const OPEN = [65.41, 73.42, 87.31, 98, 110, 130.81, 146.83]

// Light touch at a hui: how many times faster the string moves than when it is open
const HARMONIC = [8, 6, 5, 4, 3, 5, 2, 5, 3, 4, 5, 6, 8]

function between(hui, tenth) {
    const n = Number(hui)
    const from = HUI[n - 1], to = HUI[n] ?? 1
    return from + (to - from) * (tenth === "b" ? .5 : Number(tenth || 0) / 10)
}

export function place(hui, tenth) {
    if (!hui)
        return null
    return hui === "wai" || hui === "w" ? OUTSIDE : between(hui, tenth)
}

// One plucked string for a part of a character: { string: 0..6, at: null for open, hz, harmonic, from, to }
export function sound(part) {
    const string = Number(part.string || part.inner[0]) - 1
    if (string < 0)
        return null
    const at = part.place === "s" ? null : place(part.hui, part.tenth)
    const open = OPEN[string]
    if (part.tone === "fa" && Number(part.hui))
        return { string, at, hz: open * HARMONIC[part.hui - 1], harmonic: true }
    const note = { string, at, hz: at ? open / at : open }
    if (at && part.tone === "ch") note.from = Math.min(.97, at * 1.12)       // 绰 comes from below
    if (at && part.tone === "zhu") note.from = at / 1.12                     // 注 from above
    if (at && part.slide)
        note.to = place(part.slideHui, part.slideTenth) ?? (part.slide === "s" ? at / 1.125 : Math.min(.97, at * 1.125))
    return note
}

const again = (string, times, pause) => Array.from({ length: times }, (_, i) => [string, i * pause])

// Which strings 拂, 蠲, 长锁 and 急锁 pluck, and when. 拂 without its last string goes over three
const SERIES = {
    f({ string, until }) {
        const from = Number(string), to = Number(until) || Math.min(7, from + 2), step = to < from ? -1 : 1
        return Array.from({ length: Math.abs(to - from) + 1 }, (_, i) => [from + i * step, i * .11])
    },
    j: ({ string, inner }) => inner[1] ? [[string, 0], [inner[1], .13]] : again(string, 2, .13),
    csuo: ({ string }) => again(string, 7, .22),
    jsuo: ({ string }) => again(string, 3, .13)
}

// The strings a whole character plucks, one after the other for 历 and 拂, and at once for 撮
export function sounds(mark) {
    const [first] = mark.parts
    if (first.single === "li") {
        const from = Number(first.inner[0]), to = Number(first.inner[1])
        if (!from)
            return []
        const found = []
        for (let s = from; ; s += Math.sign(to - from)) {
            const note = sound({ ...first, string: String(s) })
            found.push({ ...note, after: found.length * .11 })
            if (!to || s === to)
                return found
        }
    }
    const series = !mark.pinch && first.string && SERIES[first.stroke]
    if (series)
        return series(first).map(([string, after]) => ({ ...sound({ ...first, string: String(string) }), after }))
    const strokes = { mt: 2, mg: 2, gi: 2 }[first.stroke]
    const found = mark.parts.map(sound).filter(Boolean)
    return strokes ? found.concat(found.map(note => ({ ...note, after: .24 }))) : found
}

// The strings in the picture of the guqin, in its own units: nut of the head at the right, string 1 at the top
const BRIDGE = .78, LENGTH = 11.14

export function point(string, at) {
    const near = .575 - string * 1.15 / 6, far = .195 - string * .39 / 6
    return { x: 12 - (BRIDGE + LENGTH * at), y: -(near + (far - near) * at) }
}
