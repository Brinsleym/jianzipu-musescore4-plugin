// SPDX-License-Identifier: GPL-3.0-only
// Plays the first eight bars of 酒狂. The characters say which string and where, the rhythm is the
// one of the notes above them: 6/8, a dotted quarter note = 65
import { sound } from "./guqin.js"
import { parse } from "./plugin.js"

const EIGHTH = 60 / 65 / 3
const SIX = [1, 1, 1, 1, 1, 1], THREE = [1, 2, 3]

const a = "\\3g/s \\6t/da^9 \\zhua \\3g/s \\6t/da^7/9 \\zhua", b = "\\3g/s \\6m/da^7 \\6/da^7||\\3/s"
const c = "\\3g/s \\6t/da^7 \\zhua \\3g/s \\6t/da^6/4 \\zhua", d = "\\3g/s \\6m/da^5/6 \\6/da^5/6||\\3/s"
const e = "\\3g/s \\6t/da^5/6 \\zhua \\3g/s \\6t/da^6/4 \\zhua", f = b
const g = "\\3g/s \\6t/da^7 \\zhua \\3g/s \\6t/da^7/9 \\zhua", h = "\\3g/s \\6m/mi^10 \\6/mi^10||\\3/s"

// Where the characters stand in the picture of the score, in points of the printed page
const LINES = [
    { y: 250, x: [95.6, 118.6, 143.7, 160, 183, 208, 231.4, 254.4, 279.6, 319.6, 342.6, 367.7, 384, 407, 432, 455.4, 478.4, 503.6] },
    { y: 380, x: [72.6, 95.6, 122.9, 141.5, 164.5, 191.9, 217.6, 240.6, 268.7, 312.3, 335.3, 362.7, 381.3, 404.3, 431.7, 457.3, 480.3, 508.5] }
]

const CHARACTERS = [[a, b, c, d], [e, f, g, h]].flatMap((bars, line) => {
    let i = 0
    return bars.flatMap((bar, n) => bar.split(" ").map((text, k) => {
        const x = LINES[line].x[i++]
        // 爪起 plucks the open string that the hand is leaving, which is always string 6 here
        const notes = text === "\\zhua" ? [{ string: 5, at: null, hz: 130.81 }] : parse(text).parts.map(sound)
        const width = text === "\\zhua" ? 11.7 : text.includes("||") ? 24 : 20.5
        return { text, line, x, y: LINES[line].y, width, notes, length: (n % 2 ? THREE : SIX)[k], beat: n % 2 ? k !== 1 : k % 3 === 0, soft: text === "\\zhua" }
    }))
})

const ORDER = [...CHARACTERS.slice(0, 18), ...CHARACTERS]      // the first line has repeat signs

export class Player {
    // `strips` are the parts of the picture: { element, line, from, to, top, bottom } in points
    constructor(strips, strings) {
        this.strings = strings
        this.marks = CHARACTERS.map(character => {
            const strip = strips.find(s => s.line === character.line && character.x >= s.from && character.x < s.to)
            const mark = document.createElement("i")
            const wide = strip.to - strip.from, high = strip.bottom - strip.top
            mark.style.cssText = `left:${(character.x - .6 - strip.from) / wide * 100}%;width:${(character.width + 1.2) / wide * 100}%;` +
                `top:${(character.y - 21 - strip.top) / high * 100}%;height:${28 / high * 100}%`
            strip.element.append(mark)
            return mark
        })
        this.timers = []
    }

    play(guqin, done) {
        this.stop()
        this.guqin = guqin
        const start = guqin.context.currentTime + .15
        let at = 0
        // Notes are handed to the sound card a second ahead, so a busy page does not disturb them
        const later = (seconds, action) => this.timers.push(setTimeout(action, Math.max(0, seconds * 1000)))
        for (const character of ORDER) {
            const when = at
            later(when - 1, () => character.notes.forEach((note, i) =>
                guqin.pluck(note, start + when + i * .012, character.soft ? .26 : character.beat ? .5 : .4)))
            later(.15 + when, () => {
                this.mark(character)
                this.strings.show(character.notes)
                character.notes.forEach(note => this.strings.pluck(note))
            })
            at += character.length * EIGHTH
        }
        later(at + 1.6, () => { this.mark(null); this.strings.clear(); done() })
    }

    mark(character) {
        const at = CHARACTERS.indexOf(character)
        this.marks.forEach((mark, i) => mark.classList.toggle("on", i === at))
    }

    stop() {
        this.timers.forEach(clearTimeout)
        this.timers = []
        this.guqin?.stop()
        this.mark(null)
        this.strings.clear()
    }
}
