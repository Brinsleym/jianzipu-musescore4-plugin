// SPDX-License-Identifier: GPL-3.0-only
// MuseScore 4.7 cannot start a plugin by itself when a score opens: it looks the
// plugin up as action://... although plugins are registered as musescore://...
// This extension is registered as action://, so it is found, and starts the plugin.
function main() {
    cmd("action://extensions/v1/guqin/jianzipu-notation.qml?action=main")
}
