// SPDX-License-Identifier: GPL-3.0-only
// node tools/build-palette.js  -> writes "plugin/Guqin/Jianzipu notation.mpal"
// With --check it writes nothing and fails if that file is out of date.
const fs = require("fs"), path = require("path"), zlib = require("zlib")
const J = require("./jianzipu-node.js")

const xml = s => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/"/g, "&quot;")

// These two are taller than a cell
const TALL = ["\\|f", "\\tc3s"]

const cell = (c, attributes) => `
    <Cell name="${xml(c.name)}"${attributes}>${TALL.includes(c.text) ? "\n      <mag>0.7</mag>" : ""}
      <StaffText>
        <placement>below</placement>
        <family>${J.FONTS[0]}</family>
        <size>18</size>
        <align>center,top</align>
        <position>center</position>
        <text>${xml(c.text)}</text>
        </StaffText>
      </Cell>`

const { common, more } = J.paletteCells()
const palette = `<?xml version="1.0" encoding="UTF-8"?>
<museScore version="4.70">
  <Palette name="Jianzipu notation">
    <type>Custom</type>
    <gridWidth>38</gridWidth>
    <gridHeight>42</gridHeight>
    <mag>1</mag>
    <grid>1</grid>${common.map(c => cell(c, ' custom="1"')).join("")}${more.map(c => cell(c, ' custom="1" visible="0"')).join("")}
    </Palette>
  </museScore>
`
const container = `<?xml version="1.0" encoding="UTF-8"?>
<container>
  <rootfiles>
    <rootfile full-path="palette.xml"/>
    </rootfiles>
  </container>
`

// Minimal zip: deflated entries, then the central directory
function zip(entries) {
    const files = [], directory = []
    let offset = 0
    for (const [name, text] of entries) {
        const data = Buffer.from(text), packed = zlib.deflateRawSync(data)
        const common = Buffer.alloc(26)
        common.writeUInt16LE(20, 0)                     // version needed
        common.writeUInt16LE(8, 4)                      // deflate
        common.writeUInt16LE(0x21, 8)                   // date: 1980-01-01
        common.writeUInt32LE(zlib.crc32(data), 10)
        common.writeUInt32LE(packed.length, 14)
        common.writeUInt32LE(data.length, 18)
        common.writeUInt16LE(Buffer.byteLength(name), 22)
        const local = Buffer.concat([Buffer.from("PK\x03\x04"), common, Buffer.from(name), packed])
        const tail = Buffer.alloc(14)
        tail.writeUInt32LE(offset, 10)
        directory.push(Buffer.concat([Buffer.from("PK\x01\x02"), Buffer.from([20, 0]), common, tail, Buffer.from(name)]))
        files.push(local)
        offset += local.length
    }
    const central = Buffer.concat(directory), end = Buffer.alloc(18)
    end.writeUInt16LE(entries.length, 4)
    end.writeUInt16LE(entries.length, 6)
    end.writeUInt32LE(central.length, 8)
    end.writeUInt32LE(offset, 12)
    return Buffer.concat([...files, central, Buffer.from("PK\x05\x06"), end])
}

const target = path.join(__dirname, "..", "plugin", "Guqin", "Jianzipu notation.mpal")
const entries = [["META-INF/container.xml", container], ["palette.xml", palette]]
if (process.argv.includes("--check")) {
    // Compare the contents: compressed bytes differ between zlib versions
    const file = fs.readFileSync(target)
    let at = 0
    for (const [name, text] of entries) {
        const start = at + 30 + file.readUInt16LE(at + 26), end = start + file.readUInt32LE(at + 18)
        if (zlib.inflateRawSync(file.subarray(start, end)).toString() !== text) {
            console.error(name + " in the palette is out of date: run node tools/build-palette.js")
            process.exit(1)
        }
        at = end
    }
    console.log("ok: the palette file is up to date")
} else {
    fs.writeFileSync(target, zip(entries))
}
