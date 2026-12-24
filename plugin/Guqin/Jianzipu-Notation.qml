// SPDX-License-Identifier: GPL-3.0-only
import QtQuick
import MuseScore 3.0
import MuseScore.NotationScene
import "jianzipu.js" as Jianzipu

// Shows the jianzipu popup whenever a single jianzipu character is selected.
// Has no window of its own: it starts with the score and stays in the background.
MuseScore {
    id: root

    title: "Jianzipu Notation"
    description: "Popup for building guqin jianzipu characters (古琴减字谱). Use it with the “Jianzipu notation” palette."
    version: "1.2.0"
    categoryCode: "composing-arranging-tools"

    property Item view: null            // the score view
    property var press: null            // follows the left mouse button there
    property var popup: null
    property var offeredFor: null       // the mark the popup was last opened for
    property var typedIn: null          // the mark open in MuseScore's own text editor
    property var adjusted: []           // marks that were lined up, to leave undo and redo alone

    readonly property real staffSpace: 1.75 / 25.4 * 72     // in points: font sizes are meant for this one

    onRun: {
        if (!Jianzipu.helperRunning) {
            Jianzipu.helperRunning = true
            watcher.start()
        }
    }

    // ---- Finding things ------------------------------------------------------

    function findView(item) {
        if (item.isMainView === true && item.matrix !== undefined && item.publishMode === false && item.visible) {
            return item
        }
        for (var i = 0; i < item.children.length; i++) {
            var found = findView(item.children[i])
            if (found) {
                return found
            }
        }
        return null
    }

    function ensureView() {
        if (!view) {
            view = findView(ui.rootItem)
            press = view ? pressComponent.createObject(view) : null
        }
        return view !== null
    }

    // Marks are lyrics in the guqin font. Up to version 1.1 they had another font,
    // and up to version 1.0 they were staff texts
    function isMark(element) {
        return element.type === Element.LYRICS && element.fontFace === Jianzipu.FONT || isOldMark(element)
    }

    function isOldMark(element) {
        return (element.type === Element.LYRICS || element.type === Element.STAFF_TEXT)
            && Jianzipu.OLD_FONTS.indexOf(element.fontFace) >= 0
    }

    function selectedMark() {
        if (!curScore) {
            return null
        }
        var elements = curScore.selection.elements
        return elements.length === 1 && elements[0] && isMark(elements[0]) ? elements[0] : null
    }

    // One text may hold several characters, one per line; the last one is edited
    function lines(mark) {
        return mark.text.replace(/<br\s*\/?>/g, "\n").replace(/<[^>]*>/g, "").split(/\r?\n/)
    }

    function lastLine(mark) {
        return lines(mark).pop()
    }

    // Writes the last line and keeps its character under the note. MuseScore counts the offset
    // when it spaces the bar, so the signs beside the character get their room on the right side
    function setLastLine(mark, code) {
        var all = lines(mark)
        var moved = Jianzipu.shift(code) - Jianzipu.shift(all.pop())
        mark.text = all.concat(code).join("\n")
        if (moved) {
            var x = mark.offsetX + moved / 1000 * mark.fontSize / staffSpace
            mark.offsetX = Math.round(x * 1000) / 1000
        }
    }

    // ---- One line for all marks ----------------------------------------------
    // Lyrics sit on one line in each system, and bars widen when they need room

    function linesInStaff(staffIdx, except) {
        var lines = { words: [], marks: [] }
        var lyrics = curScore.lyrics
        for (var i = 0; i < lyrics.length; i++) {
            if (lyrics[i].staffIdx === staffIdx && !(except && lyrics[i].is(except))) {
                (isMark(lyrics[i]) ? lines.marks : lines.words).push(lyrics[i].verse)
            }
        }
        return lines
    }

    function lineFor(chordRest, lines, except) {
        var here = []
        for (var i = 0; i < chordRest.lyrics.length; i++) {
            if (!(except && chordRest.lyrics[i].is(except))) {
                here.push(chordRest.lyrics[i].verse)
            }
        }
        return Jianzipu.lineFor(here, lines.words, lines.marks)
    }

    // MuseScore takes everything before the first letter for a verse number and shifts the
    // lyrics by its width: \3g would not be centred
    function needsStyle() {
        return curScore.style.value("lyricsAlignVerseNumber") === true
    }

    // The distances are those of printed guqin scores: clear of the notes, and far enough
    // apart to see which character a slide belongs to
    function setStyle() {
        curScore.style.setValue("lyricsAlignVerseNumber", false)
        widen("lyricsMinTopDistance", 2.5)
        widen("lyricsMinDistance", 0.5)
    }

    function widen(distance, least) {
        if (!(Number(curScore.style.value(distance)) >= least)) {
            curScore.style.setValue(distance, least)
        }
    }

    // Called once for every mark that gets selected. Returns the mark to edit
    function prepare(mark) {
        if (adjusted.some(function(old) { return old.is(mark) })) {
            return mark                     // undone or redone: another change would end that
        }
        if (isOldMark(mark)) {
            return update(mark)
        }
        // New marks arrive in the first line, where words or another mark may be
        var chordRest = mark.parent, line = mark.verse
        if (line === 0 && chordRest.parent.type === Element.SEGMENT) {      // not on a grace note
            line = lineFor(chordRest, linesInStaff(mark.staffIdx, mark), mark)
        }
        var partner = line !== mark.verse ? partnerFor(mark, chordRest) : null
        if (partner) {
            return merge(partner, mark)
        }
        var result = mark
        if (line !== mark.verse || needsStyle()) {
            curScore.startCmd("Line up jianzipu")
            if (needsStyle()) {
                setStyle()
            }
            if (line !== mark.verse) {
                result = replace(mark, chordRest.parent, mark.track, line)
            }
            curScore.endCmd()
            adjusted.push(mark)
            curScore.selection.select(result)
        }
        return result
    }

    // The mark on the same note that a new 「, 。 or 从「再作 belongs to, or that waits for this character
    function partnerFor(mark, chordRest) {
        for (var i = 0; i < chordRest.lyrics.length; i++) {
            var other = chordRest.lyrics[i]
            if (!other.is(mark) && isMark(other) && !isOldMark(other)
                    && Jianzipu.join(lastLine(other), lastLine(mark)) !== null) {
                return other
            }
        }
        return null
    }

    function merge(partner, mark) {
        curScore.startCmd("Add to jianzipu")
        if (needsStyle()) {
            setStyle()
        }
        setLastLine(partner, Jianzipu.join(lastLine(partner), lastLine(mark)))
        removeElement(mark)
        curScore.endCmd()
        adjusted.push(mark, partner)
        curScore.selection.select(partner)
        return partner
    }

    // Puts lyrics with the same character on a line. Changing `verse` would reset the font
    function replace(mark, segment, track, line) {
        var lyric = newElement(Element.LYRICS)
        lyric.verse = line
        lyric.fontFace = Jianzipu.FONT
        lyric.fontSize = mark.fontSize
        lyric.text = Jianzipu.respell(lines(mark)) || mark.text
        lyric.color = mark.color
        lyric.visible = mark.visible

        var cursor = curScore.newCursor()
        cursor.track = track
        cursor.rewindToTick(segment.tick)
        cursor.add(lyric)
        if (Jianzipu.shift(lastLine(mark))) {
            lyric.offsetX = mark.offsetX
        }
        removeElement(mark)
        adjusted.push(mark, lyric)
        return lyric
    }

    // The track of the note or rest that a staff text belongs to
    function trackFor(text, segment) {
        var first = text.staffIdx * 4, found = -1
        for (var track = first; track < first + 4; track++) {
            var chordRest = segment.elementAt(track)
            if (chordRest && (chordRest.type === Element.CHORD || (chordRest.type === Element.REST && found < 0))) {
                found = track
                if (chordRest.type === Element.CHORD) {
                    break
                }
            }
        }
        return found
    }

    // Turns all marks of older versions into lyrics in the font of this one. Returns the one
    // made from `selected`
    function update(selected) {
        var result = selected, staves = {}

        adjusted.push(selected)
        curScore.startCmd("Update jianzipu")
        setStyle()
        curScore.lyrics.filter(isOldMark).forEach(function(lyric) {
            var text = Jianzipu.respell(lines(lyric))
            if (text !== null) {
                var size = lyric.fontSize
                lyric.fontFace = Jianzipu.FONT
                lyric.text = text
                lyric.fontSize = size      // redo would lose it
                adjusted.push(lyric)
            }
        })
        for (var segment = curScore.firstSegment(); segment; segment = segment.next) {
            var texts = []
            for (var i = 0; i < segment.annotations.length; i++) {
                var item = segment.annotations[i]
                if (item.type === Element.STAFF_TEXT && isOldMark(item) && Jianzipu.respell(lines(item)) !== null) {
                    texts.push(item)
                }
            }
            texts.forEach(function(text) {
                var track = trackFor(text, segment)
                if (track < 0) {
                    return
                }
                var lines = staves[text.staffIdx] || (staves[text.staffIdx] = linesInStaff(text.staffIdx))
                var line = lineFor(segment.elementAt(track), lines)
                lines.marks.push(line)
                var isSelected = text.is(selected)
                var lyric = replace(text, segment, track, line)
                if (isSelected) {
                    result = lyric
                }
            })
        }
        curScore.endCmd()

        curScore.selection.select(result)
        return result
    }

    // ---- The popup -----------------------------------------------------------

    // Where the selected mark is drawn, in the score view's coordinates
    function placeAnchor() {
        var locator = locatorComponent.createObject(root)
        locator.init()
        var rect = locator.itemRect
        anchor.x = rect.x
        anchor.y = rect.y
        anchor.width = rect.width
        anchor.height = rect.height
        var above = locator.placeAbove
        locator.destroy()
        return above
    }

    function followMark() {
        if (popup && selectedMark()) {
            placeAnchor()
            popup.repositionWindowIfNeed()
        }
    }

    function followMarkUnlessHovered() {
        // Like MuseScore's own popups, stay put while the mouse is on the buttons
        if (popup && !popup.containsMouse) {
            followMark()
        }
    }

    function openPopup(mark, half) {
        closePopup()

        var code = lastLine(mark)
        if (Jianzipu.pages(code).length === 0) {
            return
        }
        var panel = view.navigationPanel
        popup = popupComponent.createObject(anchor, {
            code: code,
            half: half,
            currentPage: Jianzipu.firstPage(code, half),
            placeAbove: placeAnchor(),
            scoreNavigationSection: panel ? panel.section : null,
            scoreNavigationOrder: panel ? panel.order + 1 : 0
        })
        popup.open()
    }

    function closePopup() {
        if (popup) {
            popup.close()
        }
    }

    function choose(field, value) {
        var mark = selectedMark()
        if (!mark || !popup) {
            return
        }
        var before = lastLine(mark)
        var code = Jianzipu.choose(before, field, value, popup.half)
        var next = Jianzipu.next(before, code, popup.half, popup.currentPage)
        curScore.startCmd("Edit jianzipu")
        setLastLine(mark, code)
        curScore.endCmd()

        popup.code = code
        popup.half = next.half
        popup.currentPage = next.page
        if (field === "pinch" || before === "\\qia" || Jianzipu.isBare(Jianzipu.parse(before))) {
            followMark()                // a pinch is much taller, and so is 掐起 with a finger or a new character
        }
    }

    function watch() {
        var mark = selectedMark()
        if (!mark || !ensureView()) {
            offeredFor = typedIn = null
            closePopup()
        } else if (press.active) {
            return                      // wait until a drag or click is finished
        } else if (typedIn && typedIn.is(mark)) {
            closePopup()
        } else if (!offeredFor || !offeredFor.is(mark)) {
            offeredFor = prepare(mark)
            openPopup(offeredFor, 0)
        } else if (popup && popup.code !== lastLine(mark)) {
            openPopup(mark, popup.half)     // undone, redone or typed over
        }
    }

    Timer {
        id: watcher
        interval: 80
        repeat: true
        onTriggered: root.watch()
    }

    Item {
        id: anchor
        parent: root.view
    }

    Connections {
        target: root.view
        function onMatrixChanged() { Qt.callLater(root.followMarkUnlessHovered) }
        function onShowElementPopupRequested(type) {
            if (type === AbstractElementPopupModel.TYPE_TEXT) {
                root.typedIn = root.selectedMark()
            }
        }
        function onHideElementPopupRequested() {
            if (root.typedIn) {
                root.typedIn = root.offeredFor = null
            }
        }
    }

    Connections {
        target: Qt.application
        function onStateChanged() {
            // Popups close when switching to another program; offer it again on return
            if (Qt.application.state === Qt.ApplicationActive && !root.popup) {
                root.offeredFor = null
            }
        }
    }

    Component {
        id: pressComponent

        PointHandler {
            acceptedButtons: Qt.LeftButton
            onActiveChanged: {
                if (active) {
                    return
                }
                if (root.popup) {
                    Qt.callLater(root.followMarkUnlessHovered)      // the mark may have been dragged
                } else {
                    root.offeredFor = null                          // offer a closed popup again
                }
            }
        }
    }

    Component {
        id: locatorComponent
        DynamicPopupModel {}
    }

    Component {
        id: popupComponent

        JianzipuPopup {
            id: jianzipuPopup
            onChosen: function(field, value) { root.choose(field, value) }
            onContainsMouseChanged: root.followMarkUnlessHovered()
            onClosed: {
                if (root.popup === jianzipuPopup) {
                    root.popup = null
                }
                jianzipuPopup.destroy()
            }
        }
    }
}
