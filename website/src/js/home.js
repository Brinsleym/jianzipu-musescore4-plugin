// SPDX-License-Identifier: GPL-3.0-only
import { sounds } from "./guqin.js"
import { parse, paletteCells } from "./plugin.js"
import { Popup } from "./popup.js"
import { read } from "./reading.js"
import { Player } from "./score.js"
import { Guqin } from "./sound.js"
import { Strings } from "./strings.js"
import { still, strokes, write } from "./write.js"

const lang = document.documentElement.lang.startsWith("zh") ? "zh" : "en"
const words = JSON.parse(document.getElementById("words").textContent)
const $ = selector => document.querySelector(selector)

let guqin
const instrument = () => {
    guqin ??= new Guqin()
    guqin.context.resume()
    return guqin
}

// ---- The character, its popup and its place on the guqin ---------------------

const square = $("#square"), live = square.querySelector(".live"), hand = square.querySelector(".hand")
const reading = $("#reading"), listen = $("#listen"), view = $("#guqin")
const strings = new Strings(view.querySelector("svg"))
let code = square.dataset.code
const lines = strokes(hand, words.writing)

function follow(spot) {         // on a narrow screen the picture is wider than the page and moves to the hand
    const extra = view.scrollWidth - view.clientWidth
    if (spot && extra > 0)
        view.scrollTo({ left: view.scrollWidth * (spot.x + .797) / 13.594 - view.clientWidth / 2, behavior: still.matches ? "auto" : "smooth" })
}

function present() {
    const notes = sounds(parse(code))
    reading.textContent = read(code, lang, words.meanings)
    listen.disabled = !notes.length
    follow(strings.show(notes))
}

function ink(text) {
    lines.forEach(line => line.getAnimations().forEach(animation => animation.cancel()))
    hand.style.display = "none"
    live.style.display = "block"
    live.textContent = text
    fit(text)
    if (!still.matches)
        live.animate([{ clipPath: "inset(-5% 100% -5% -5%)" }, { clipPath: "inset(-5% -5% -5% -5%)" }], { duration: 420, easing: "cubic-bezier(.3,.1,.3,1)" })
}

// Slides and marks stand beside the character, so make room for them
function fit() {
    live.removeAttribute("transform")
    const box = live.getBBox(), wide = live.getComputedTextLength()
    const size = Math.min(1, 1060 / Math.max(wide, 1))
    live.setAttribute("transform", `translate(${-size * wide / 2} ${300 * size}) scale(${size})`)
    return box
}

function sing(text) {
    const notes = sounds(parse(text)), sound = instrument()
    notes.forEach((note, i) => {
        sound.pluck(note, sound.context.currentTime + .03 + (note.after || i * .012), .5)
        setTimeout(() => strings.pluck(note), 30 + (note.after || 0) * 1000)
    })
}

const popup = new Popup($("#popup"), code, text => {
    code = text
    ink(code)
    present()
})
present()
listen.addEventListener("click", () => sing(code))

live.style.display = "none"
hand.style.display = "block"
write(lines, { delay: 300, speed: 2, pause: 55 })

document.querySelectorAll("[data-try]").forEach(button => button.addEventListener("click", () => {
    code = button.dataset.try
    popup.set(code)
    ink(code)
    present()
    if (sounds(parse(code)).length)
        sing(code)
}))

// ---- 酒狂 ---------------------------------------------------------------------

const player = new Player([...document.querySelectorAll(".strip")].map(element => ({
    element, line: Number(element.dataset.line), from: Number(element.dataset.from), to: Number(element.dataset.to),
    top: Number(element.dataset.top), bottom: Number(element.dataset.bottom)
})), new Strings($("#playing svg")))
const play = $("#play"), stage = $("#playing")
stage.scrollLeft = stage.scrollWidth * .43 - stage.clientWidth / 2        // the part of the guqin that the piece uses

function playing(on) {
    play.setAttribute("aria-pressed", on)
    play.querySelector("span").textContent = on ? play.dataset.stop : play.dataset.play
}
play.addEventListener("click", () => {
    if (play.getAttribute("aria-pressed") === "true") {
        player.stop()
        playing(false)
    } else {
        playing(true)
        player.play(instrument(), () => playing(false))
    }
})

// ---- The palette --------------------------------------------------------------

const { common, more } = paletteCells(), sheet = $("#cells"), shown = $("#cell")

function pick(cell, button) {
    const [name, hint = ""] = cell.name.split(/: (.*)/)
    const [sign, string] = name.split(", string ")
    shown.querySelector(".big").textContent = cell.text
    shown.querySelector("h3").textContent = lang === "zh"
        ? sign.replace(/ .*/, "") + (string ? ` · ${words.string.replace("#", "一二三四五六七"[string - 1])}` : "")
        : string ? `${sign}, ${words.string.replace("#", string)}` : sign
    const number = /^String (\d)$/.exec(hint)
    shown.querySelector(".means").textContent = `${number ? words.string.replace("#", lang === "zh" ? "一二三四五六七"[number[1] - 1] : number[1]) : words.meanings[hint] || hint}${words.stop}`
    sheet.querySelector("[aria-pressed=true]")?.setAttribute("aria-pressed", "false")
    button.setAttribute("aria-pressed", "true")
}

function cells(list, hidden) {
    return list.map(cell => {
        const button = document.createElement("button")
        button.type = "button"
        button.textContent = cell.text
        button.hidden = hidden
        button.setAttribute("aria-label", cell.name)
        button.setAttribute("aria-pressed", "false")
        button.addEventListener("click", () => pick(cell, button))
        button.addEventListener("pointerenter", event => event.pointerType === "mouse" && pick(cell, button))
        button.addEventListener("focus", () => pick(cell, button))
        return button
    })
}

const first = cells(common, false), rest = cells(more, true)
sheet.append(...first, ...rest)
const large = common.findIndex(cell => cell.name.startsWith("反撮"))
pick(common[large], first[large])
const all = $("#more")
all.addEventListener("click", () => {
    const open = all.getAttribute("aria-expanded") !== "true"
    all.setAttribute("aria-expanded", open)
    all.textContent = open ? all.dataset.less : all.dataset.more
    rest.forEach(button => button.hidden = !open)
})
