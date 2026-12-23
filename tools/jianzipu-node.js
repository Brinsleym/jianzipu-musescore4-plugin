// SPDX-License-Identifier: GPL-3.0-only
// Loads the plugin's jianzipu.js outside QML
const fs = require("fs"), path = require("path"), vm = require("vm")
const src = fs.readFileSync(path.join(__dirname, "..", "plugin", "Guqin", "jianzipu.js"), "utf8").replace(".pragma library", "")
const ctx = vm.createContext({})
vm.runInContext(src, ctx)
module.exports = ctx
