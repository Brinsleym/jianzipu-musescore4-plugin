// SPDX-License-Identifier: GPL-3.0-only
// A guqin for the browser: plucked strings after Karplus and Strong, in a small wooden room.
// Nothing is recorded, every note is worked out from its pitch.

// How much the string smooths each time round, so that a tone of 2000 Hz fades away in `ring` seconds
function smoothing(rate, hz, ring) {
    const wanted = 10 ** (-3 / hz / ring), turn = Math.cos(2 * Math.PI * 2000 / rate)
    let low = 0, high = .8
    for (let i = 0; i < 24; i++) {
        const d = (low + high) / 2
        if ((1 - d) / Math.sqrt(1 - 2 * d * turn + d * d) > wanted) low = d
        else high = d
    }
    return low
}

// One plucked string. `ring` is how many seconds it takes to fade away, `shine` the same for its high
// tones, `soft` how soft the finger is and `pluck` where along the string it is
export function string(rate, hz, { ring = 6, shine = 1.2, seconds = 5, soft = .5, pluck = .11, seed = 1 } = {}) {
    const out = new Float32Array(Math.round(rate * seconds))
    const period = rate / hz

    // A soft noise, always the same for the same seed
    let state = seed * 7919 + 17
    const random = () => (state = state * 16807 % 2147483647) / 1073741823.5 - 1
    const burst = new Float32Array(Math.ceil(period) + 2)
    let low = 0, sum = 0
    for (let i = 0; i < burst.length; i++) {
        low += (random() - low) * (1 - soft * .85)
        burst[i] = low
        sum += low
    }
    for (let i = 0; i < burst.length; i++)
        burst[i] -= sum / burst.length
    // Where the string is plucked, some overtones are missing
    const comb = Math.max(1, Math.round(period * pluck))

    // The string: a loop as long as one period, that loses a little more of the high tones each time
    const damp = smoothing(rate, hz, shine)
    const lag = damp / (1 - damp)
    const whole = Math.max(1, Math.floor(period - lag - .3)), rest = period - lag - whole
    const tune = (1 - rest) / (1 + rest)
    const loss = 10 ** (-3 * period / rate / ring)
    const line = new Float32Array(whole)
    let at = 0, smooth = 0, before = 0, passed = 0
    for (let i = 0; i < out.length; i++) {
        const fresh = (i < burst.length ? burst[i] : 0) - (i >= comb && i - comb < burst.length ? burst[i - comb] : 0)
        const old = line[at]
        smooth = (1 - damp) * old + damp * smooth
        passed = tune * smooth + before - tune * passed
        before = smooth
        const now = fresh + passed * loss
        line[at] = now
        at = at + 1 === whole ? 0 : at + 1
        out[i] = now
    }

    let peak = 0
    for (const v of out) peak = Math.max(peak, Math.abs(v))
    const fade = Math.min(out.length, Math.round(rate * .25))
    for (let i = 0; i < out.length; i++)
        out[i] *= .9 / peak * Math.min(1, i / 40) * Math.min(1, (out.length - i) / fade)
    return out
}

function room(context) {
    const rate = context.sampleRate, buffer = context.createBuffer(2, rate * 1.5, rate)
    for (let side = 0; side < 2; side++) {
        const data = buffer.getChannelData(side)
        let state = 4021 + side * 977, low = 0
        for (let i = 0; i < data.length; i++) {
            state = state * 16807 % 2147483647
            low += (state / 1073741823.5 - 1 - low) * .35
            data[i] = low * Math.exp(-i / rate * 5.2)
        }
    }
    return buffer
}

export class Guqin {
    constructor(context = new (window.AudioContext || window.webkitAudioContext)()) {
        this.context = context
        this.kept = new Map()
        this.playing = new Set()
        const body = [["highpass", 45, .7, 0], ["peaking", 170, 1.1, 5], ["peaking", 420, 1.4, 3], ["peaking", 1300, .9, -3], ["highshelf", 3200, .7, -9]]
            .map(([type, frequency, Q, gain]) => {
                const filter = context.createBiquadFilter()
                filter.type = type
                filter.frequency.value = frequency
                filter.Q.value = Q
                filter.gain.value = gain
                return filter
            })
        const wood = context.createConvolver(), wet = context.createGain(), dry = context.createGain(), out = context.createDynamicsCompressor()
        wood.buffer = room(context)
        wet.gain.value = .32
        dry.gain.value = 1.1
        body.forEach((filter, i) => body[i + 1] && filter.connect(body[i + 1]))
        this.input = body[0]
        const last = body[body.length - 1]
        last.connect(dry).connect(out)
        last.connect(wood).connect(wet).connect(out)
        out.connect(context.destination)
    }

    buffer(note) {
        const key = `${note.hz.toFixed(2)} ${note.harmonic} ${note.at === null}`
        if (!this.kept.has(key)) {
            const open = note.at === null || note.at === undefined
            const data = string(this.context.sampleRate, note.hz, note.harmonic
                ? { ring: 5, shine: .9, seconds: 4, soft: .9, pluck: .3, seed: 3 }
                : { ring: open ? 9 : 5, shine: open ? 1.7 : 1, seconds: open ? 5 : 3.6, soft: open ? .7 : .8, pluck: open ? .12 : .16, seed: note.string + 2 })
            const buffer = this.context.createBuffer(1, data.length, this.context.sampleRate)
            buffer.copyToChannel(data, 0)
            this.kept.set(key, buffer)
        }
        return this.kept.get(key)
    }

    // `when` is a time of the audio context. A slide changes the pitch as the left hand moves
    pluck(note, when = this.context.currentTime, level = .5) {
        const source = this.context.createBufferSource(), gain = this.context.createGain()
        source.buffer = this.buffer(note)
        gain.gain.value = level * (note.harmonic ? .8 : 1)
        source.connect(gain).connect(this.input)
        const cents = at => 1200 * Math.log2(note.at / at)
        if (note.from) {
            source.detune.setValueAtTime(cents(note.from), when)
            source.detune.linearRampToValueAtTime(0, when + .16)
        }
        if (note.to) {
            source.detune.setValueAtTime(0, when + .45)
            source.detune.linearRampToValueAtTime(cents(note.to), when + .75)
        }
        source.start(when)
        const voice = { source, gain }
        this.playing.add(voice)
        source.onended = () => this.playing.delete(voice)
        return voice
    }

    stop() {
        const now = this.context.currentTime
        for (const { source, gain } of this.playing) {
            gain.gain.cancelScheduledValues(now)
            gain.gain.setTargetAtTime(0, now, .05)
            try { source.stop(now + .3) } catch { /* it has not started */ }
        }
        this.playing.clear()
    }
}
