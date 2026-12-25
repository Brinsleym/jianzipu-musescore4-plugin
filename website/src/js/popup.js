// SPDX-License-Identifier: GPL-3.0-only
// The plugin's popup in the browser. The choices, their order and what they do come from the plugin's
// own script (plugin.js); only the buttons are made here, after JianzipuPopup.qml.
import { BOXES, choose, firstPage, isBare, isPinch, next, pageNamed, pages, parse } from "./plugin.js"

const CHEVRON = { "-1": "M10 3.5 5.5 8l4.5 4.5", 1: "M6 3.5 10.5 8 6 12.5" }

function make(name, attributes = {}, ...children) {
    const element = document.createElement(name)
    for (const key in attributes)
        element.setAttribute(key, attributes[key])
    element.append(...children)
    return element
}

// A part of a character is drawn where it sits in the character, so centre and scale its ink
function glyph(text, width, height) {
    const box = BOXES[text]
    const size = Math.min(60, Math.floor(1000 * Math.min(width / (box[2] - box[0]), height / (box[3] - box[1]))))
    const x = width / 2 - (box[0] + box[2]) / 2 * size / 1000, y = height / 2 + (box[1] + box[3]) / 2 * size / 1000
    const span = make("span", { class: "glyph", "aria-hidden": "true" })
    span.innerHTML = `<svg viewBox="0 0 ${width} ${height}"><text x="${x}" y="${y}" font-size="${size}">${text.replace("&", "&amp;")}</text></svg>`
    return span
}

export class Popup {
    constructor(root, code, changed) {
        Object.assign(this, { root, code, changed, half: 0, at: firstPage(code, 0) })
        root.addEventListener("keydown", event => this.key(event))
        this.draw()
    }

    set(code) {
        this.code = code
        this.half = 0
        this.at = firstPage(code, 0)
        this.draw()
    }

    choose(field, value) {
        const before = this.code
        this.code = choose(before, field, value, this.half)
        const to = next(before, this.code, this.half, this.at)
        this.half = to.half
        this.at = to.page
        this.draw(`${field} ${value}`)
        this.changed(this.code, isBare(parse(before)))
    }

    turn(step, focus) {
        const count = pages(this.code, this.half).length
        this.at = (this.at + step + count) % count
        this.draw()
        if (focus !== undefined)
            [...this.root.querySelectorAll(".choices button")].at(focus)?.focus({ preventScroll: true })
    }

    key(event) {
        const step = { ArrowLeft: -1, ArrowUp: -1, ArrowRight: 1, ArrowDown: 1 }[event.key]
        const buttons = [...this.root.querySelectorAll(".choices button")]
        const at = buttons.indexOf(document.activeElement)
        if (!step || at < 0)
            return
        event.preventDefault()
        const columns = pages(this.code, this.half)[this.at].columns
        const upDown = event.key === "ArrowUp" || event.key === "ArrowDown"
        const to = at + (upDown && buttons.length > columns ? step * columns : step)
        if (buttons[to])
            buttons[to].focus({ preventScroll: true })
        else if (!(upDown && buttons.length > columns))
            this.turn(step, step < 0 ? -1 : 0)
    }

    arrow(step, label) {
        const button = make("button", { type: "button", class: "turn", "aria-label": label })
        button.innerHTML = `<svg viewBox="0 0 16 16" aria-hidden="true"><path d="${CHEVRON[step]}"/></svg>`
        button.addEventListener("click", () => {
            this.turn(step)
            this.root.querySelectorAll(".turn")[step < 0 ? 0 : 1].focus({ preventScroll: true })
        })
        return button
    }

    draw(kept) {
        const list = pages(this.code, this.half)
        this.at = Math.min(this.at, list.length - 1)
        const page = list[this.at]
        const focused = this.root.contains(document.activeElement)
        const parts = []
        if (isPinch(this.code)) {
            parts.push(make("div", { class: "halves" }, ...["Left string", "Right string"].map((name, half) => {
                const button = make("button", { type: "button", "aria-pressed": this.half === half }, name)
                button.addEventListener("click", () => {
                    const title = pages(this.code, this.half)[this.at].title
                    this.half = half
                    this.at = pageNamed(this.code, half, title)
                    this.draw()
                    this.root.querySelectorAll(".halves button")[half].focus({ preventScroll: true })
                })
                return button
            })))
        }
        parts.push(make("p", { class: "title", "aria-live": "polite" }, page.title))
        const unit = page.items[0].unit
        const choices = make("div", { class: `choices${unit ? " units" : ""}`, role: "group", "aria-label": page.title })
        choices.style.setProperty("--columns", page.columns)
        for (const item of page.items) {
            const label = `${item.name}${item.hint ? `. ${item.hint}` : ""}`
            const button = make("button", { type: "button", "aria-pressed": item.checked, "aria-label": label, title: label },
                glyph(item.glyph, unit ? 33 : 25, unit ? 20 : 26))
            if (item.unit)
                button.append(make("span", { class: "caption", "aria-hidden": "true" }, `${item.unit} ${item.value}`))
            button.dataset.choice = `${item.field} ${item.value}`
            button.addEventListener("click", () => this.choose(item.field, item.value))
            choices.append(button)
        }
        parts.push(make("div", { class: "row" }, this.arrow(-1, "Previous page"), choices, this.arrow(1, "Next page")))
        this.root.replaceChildren(...parts)
        if (kept && focused)
            (this.root.querySelector(`[data-choice="${CSS.escape(kept)}"]`) || this.root.querySelector(".choices button"))?.focus({ preventScroll: true })
    }
}
