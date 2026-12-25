// SPDX-License-Identifier: GPL-3.0-only
// Characters that write themselves. Each stroke is a wide line drawn along the middle of the brush
// stroke and cut to its outline, so growing the line looks like the brush moving.

const NS = "http://www.w3.org/2000/svg"
export const still = matchMedia("(prefers-reduced-motion: reduce)")

let count = 0

function add(parent, name, attributes) {
    const element = document.createElementNS(NS, name)
    for (const key in attributes)
        element.setAttribute(key, attributes[key])
    return parent.appendChild(element)
}

// Puts the strokes into `parent` (an SVG element) and returns the lines to animate
export function strokes(parent, data) {
    return data.map(stroke => {
        const id = `stroke-${++count}`
        add(add(parent, "clipPath", { id }), "path", { d: stroke.d })
        const line = add(parent, "path", {
            d: stroke.l, "clip-path": `url(#${id})`, class: "stroke", "stroke-width": stroke.w, "data-part": stroke.p ?? 0
        })
        line.size = line.getTotalLength()
        return line
    })
}

// Writes the lines one after another. `speed` is in units of the font per millisecond
export function write(lines, { speed = 1.5, pause = 70, delay = 0 } = {}) {
    let at = delay
    const running = lines.map(line => {
        line.getAnimations().forEach(old => old.cancel())
        if (still.matches)
            return Promise.resolve()
        const length = line.size + 40, duration = 90 + length / speed
        // The gap is longer than the line, or a dot would show where the next dash starts
        line.style.strokeDasharray = `${length} ${length * 2}`
        const animation = line.animate([{ strokeDashoffset: length + 1 }, { strokeDashoffset: 0 }],
            { duration, delay: at, easing: "cubic-bezier(.45,.05,.4,1)", fill: "backwards" })
        at += duration + pause
        return animation.finished
    })
    return Promise.all(running).then(() => true, () => false)      // false: written again before it was finished
}

// Calls `action` the first time an element comes into view
export function whenSeen(element, action, margin = "0px 0px -20% 0px") {
    const watcher = new IntersectionObserver(entries => {
        if (entries.some(entry => entry.isIntersecting)) {
            watcher.disconnect()
            action()
        }
    }, { rootMargin: margin })
    watcher.observe(element)
}
