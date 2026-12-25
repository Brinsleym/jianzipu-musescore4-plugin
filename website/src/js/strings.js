// SPDX-License-Identifier: GPL-3.0-only
// The moving layer over the picture of the guqin: where the left hand is, and the strings that sound
import { point } from "./guqin.js"
import { still } from "./write.js"

const NS = "http://www.w3.org/2000/svg"
const NUT = 0                       // strings are plucked near the bridge, at the right

function add(parent, name, className) {
    const element = document.createElementNS(NS, name)
    element.setAttribute("class", className)
    return parent.appendChild(element)
}

export class Strings {
    constructor(svg) {
        this.svg = svg
        this.lines = Array.from({ length: 7 }, () => add(svg, "path", "string"))
        this.dots = [0, 1].map(() => {
            const dot = add(svg, "g", "finger")
            add(dot, "circle", "ring").setAttribute("r", .19)
            add(dot, "circle", "tip").setAttribute("r", .085)
            return dot
        })
        this.sounding = new Map()
        this.frame = 0
    }

    // Shows where a character is played, without a sound
    show(notes) {
        const held = notes.filter((note, i) => note.at && notes.findIndex(n => n.string === note.string) === i)
        this.dots.forEach((dot, i) => {
            const note = held[i]
            dot.classList.toggle("on", Boolean(note))
            if (note)
                this.move(dot, note.string, note.at)
        })
        const used = new Map(notes.map(note => [note.string, note.at]))
        this.lines.forEach((line, i) => {
            line.classList.toggle("on", used.has(i))
            if (!this.sounding.has(i) || used.has(i))
                this.draw(line, i, used.get(i) ?? null, 0)
        })
        const first = held[0] || notes[0]
        return first ? point(first.string, first.at || .5) : null
    }

    move(dot, string, at) {
        const { x, y } = point(string, at)
        dot.style.transform = `translate(${x}px, ${y}px)`
    }

    // The part of the string that sounds, from the finger to the bridge
    draw(line, string, at, swing) {
        const a = point(string, at ?? 1), b = point(string, NUT)
        line.setAttribute("d", `M${a.x} ${a.y}Q${(a.x + b.x) / 2} ${(a.y + b.y) / 2 + swing * 2} ${b.x} ${b.y}`)
    }

    pluck(note) {
        this.sounding.set(note.string, { note, since: performance.now() })
        if (!still.matches && !this.frame)
            this.frame = requestAnimationFrame(() => this.swing())
    }

    swing() {
        const now = performance.now()
        for (const [string, { note, since }] of this.sounding) {
            const t = (now - since) / 1000, size = .055 * Math.exp(-t * 1.9) * (note.at ? .7 : 1)
            const from = note.at ?? null
            this.draw(this.lines[string], string, note.to && t > .45 ? note.at + (note.to - note.at) * Math.min(1, (t - .45) / .3) : from, size * Math.sin(t * 95))
            this.lines[string].classList.add("sounds")
            if (note.to && t > .45) {
                const dot = this.dots.find(d => d.classList.contains("on"))
                if (dot) this.move(dot, string, note.at + (note.to - note.at) * Math.min(1, (t - .45) / .3))
            }
            if (size < .0015) {
                this.lines[string].classList.remove("sounds")
                this.draw(this.lines[string], string, from, 0)
                this.sounding.delete(string)
            }
        }
        this.frame = this.sounding.size ? requestAnimationFrame(() => this.swing()) : 0
    }

    clear() {
        this.sounding.clear()
        this.lines.forEach(line => line.classList.remove("sounds", "on"))
        this.dots.forEach(dot => dot.classList.remove("on"))
    }
}
