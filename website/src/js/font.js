// SPDX-License-Identifier: GPL-3.0-only
import { parse } from "./plugin.js"
import { strokes, whenSeen, write } from "./write.js"

const $ = selector => document.querySelector(selector)
const NS = "http://www.w3.org/2000/svg"
const load = name => fetch(`/data/${name}.json`).then(response => response.json())

// ---- The practice squares at the top -------------------------------------------

load("writing").then(characters => document.querySelectorAll("[data-write]").forEach((button, i) => {
    const { box, strokes: data } = characters[button.dataset.write]
    const hand = button.querySelector(".hand")
    const size = Math.min(1, 1240 / (box[3] - box[1]))
    hand.setAttribute("transform", `scale(${size}) translate(${-(box[0] + box[2]) / 2} ${-(box[1] + box[3]) / 2})`)
    const lines = strokes(hand, data)
    write(lines, { delay: 250 + i * 450, speed: 2, pause: 55 })
    button.addEventListener("click", () => write(lines, { speed: 2, pause: 55 }))
}))

// ---- Typing ----------------------------------------------------------------------

const spelling = $("#spelling"), typed = $("#typed"), size = $("#size"), unknown = $("#unknown")

function type() {
    const text = spelling.value.trim()
    typed.textContent = text
    unknown.textContent = text && text.split(/\s+/).some(word => !parse(word)) ? unknown.dataset.text : ""
}
const scale = () => typed.style.setProperty("--size", `${size.value}px`)
spelling.addEventListener("input", type)
size.addEventListener("input", scale)
document.querySelectorAll("[data-spelling]").forEach(button => button.addEventListener("click", () => {
    spelling.value = button.dataset.spelling
    size.value = spelling.value.length > 40 ? 110 : 340
    type()
    scale()
}))
type()
scale()

// ---- One letter in many widths -----------------------------------------------------

whenSeen($(".stretch"), async () => {
    const { height, frames } = await load("stretch"), range = $("#width")
    const last = frames[frames.length - 1]
    const path = (d, className) => `<path class="${className}" d="${d}"/>`
    const draw = (frame, by = 1) => {
        const left = 450 - frame.w / 2
        return `<g transform="translate(${left} 0)"><rect class="room" x="0" y="${-height}" width="${frame.w}" height="${height}"/><g transform="scale(${by} 1)">${
            (by === 1 ? frame : last).strokes.map(stroke => path(stroke.d, "brush")).join("")}</g>${by === 1 ? frame.strokes.map(stroke => path(stroke.l, "middle")).join("") : ""}</g>`
    }
    const show = () => {
        const frame = frames[range.value]
        $("#ours").innerHTML = draw(frame)
        $("#plain").innerHTML = draw(frame, frame.w / last.w)
    }
    range.addEventListener("input", show)
    show()
}, "600px 0px")

// ---- The letters that were taken apart ------------------------------------------------

whenSeen($("#letters"), async () => {
    const letters = await load("letters"), sheet = $("#letters")
    for (const [letter, data] of Object.entries(letters)) {
        const button = document.createElement("button"), svg = document.createElementNS(NS, "svg")
        button.type = "button"
        button.setAttribute("aria-label", sheet.dataset.label.replace("#", letter))
        svg.setAttribute("viewBox", "-26 -841 1080 1080")
        svg.setAttribute("aria-hidden", "true")
        const lines = strokes(svg, data)
        const again = () => write(lines, { speed: 1.9, pause: 60 })
        button.append(svg)
        button.addEventListener("pointerenter", event => event.pointerType === "mouse" && again())
        button.addEventListener("click", again)
        sheet.append(button)
    }
}, "600px 0px")

// ---- The five drawings of a pinch --------------------------------------------------------

const pinch = $("#pinch"), apart = $("#apart"), items = document.querySelectorAll(".built li")
const pull = on => {
    pinch.classList.toggle("apart", on)
    apart.setAttribute("aria-pressed", on)
}
apart.addEventListener("click", () => pull(!pinch.classList.contains("apart")))
items.forEach(item => {
    const mark = on => pinch.querySelectorAll(".part").forEach((part, i) => part.classList.toggle("dim", on && i !== Number(item.dataset.part)))
    item.addEventListener("pointerenter", () => mark(true))
    item.addEventListener("pointerleave", () => mark(false))
})
whenSeen(pinch, () => pull(true), "0px 0px -45% 0px")
