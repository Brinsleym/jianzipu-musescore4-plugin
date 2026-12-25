// SPDX-License-Identifier: GPL-3.0-only
import { paletteCells } from "./plugin.js"
import { Popup } from "./popup.js"
import { read } from "./reading.js"
import { still, strokes, write } from "./write.js"

const lang = document.documentElement.lang.startsWith("zh") ? "zh" : "en"
const words = JSON.parse(document.getElementById("words").textContent)
const $ = selector => document.querySelector(selector)

// ---- The character and its popup ----------------------------------------------

const square = $("#square"), live = square.querySelector(".live"), hand = square.querySelector(".hand")
const reading = $("#reading"), code = square.dataset.code
const lines = strokes(hand, words.writing)

const explain = text => reading.textContent = read(text, lang, words.meanings)

function ink(text) {
    lines.forEach(line => line.getAnimations().forEach(animation => animation.cancel()))
    hand.style.display = "none"
    live.style.display = "block"
    live.textContent = text
    fit()
    if (!still.matches)
        live.animate([{ clipPath: "inset(-5% 100% -5% -5%)" }, { clipPath: "inset(-5% -5% -5% -5%)" }], { duration: 420, easing: "cubic-bezier(.3,.1,.3,1)" })
}

// Slides and marks stand beside the character, so make room for them
function fit() {
    live.removeAttribute("transform")
    const wide = live.getComputedTextLength(), size = Math.min(1, 1060 / Math.max(wide, 1))
    live.setAttribute("transform", `translate(${-size * wide / 2} ${300 * size}) scale(${size})`)
}

new Popup($("#popup"), code, text => {
    ink(text)
    explain(text)
})
explain(code)

live.style.display = "none"
hand.style.display = "block"
write(lines, { delay: 300, speed: 2, pause: 55 })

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
