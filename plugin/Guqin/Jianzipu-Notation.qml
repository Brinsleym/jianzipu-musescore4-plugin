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
    version: "1.1.0"
    categoryCode: "composing-arranging-tools"

    property Item view: null            // the score view
    property var press: null            // follows the left mouse button there
    property var popup: null
    property var offeredFor: null       // the mark the popup was last opened for
    property var typedIn: null          // the mark open in MuseScore's own text editor
    property var adjusted: []           // marks that were lined up, to leave undo and redo alone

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

    // Marks are lyrics. Up to version 1.0 they were staff texts
    function isMark(element) {
        return (element.type === Element.LYRICS || element.type === Element.STAFF_TEXT)
            && Jianzipu.FONTS.indexOf(element.fontFace) >= 0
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
    // lyrics by its width: \3g would not be centred. It also measures the height of the
    // spelling, not of the drawn character, so tall ones need a larger gap to the notes
    function needsStyle() {
        return curScore.style.value("lyricsAlignVerseNumber") === true
    }

    function setStyle() {
        if (needsStyle()) {
            curScore.style.setValue("lyricsAlignVerseNumber", false)
            curScore.style.setValue("lyricsMinTopDistance", Math.max(2.5, Number(curScore.style.value("lyricsMinTopDistance")) || 0))
        }
    }

    // Called once for every mark that gets selected. Returns the mark to edit
    function prepare(mark) {
        if (adjusted.some(function(old) { return old.is(mark) })) {
            return mark                     // undone or redone: another change would end that
        }
        if (mark.type === Element.STAFF_TEXT) {
            return lineUp(mark)
        }
        // New marks arrive in the first line, where words or another mark may be
        var chordRest = mark.parent, line = mark.verse
        if (line === 0 && chordRest.parent.type === Element.SEGMENT) {      // not on a grace note
            line = lineFor(chordRest, linesInStaff(mark.staffIdx, mark), mark)
        }
        var result = mark
        if (line !== mark.verse || needsStyle()) {
            curScore.startCmd("Line up jianzipu")
            setStyle()
            if (line !== mark.verse) {
                result = replace(mark, chordRest.parent, mark.track, line)
            }
            curScore.endCmd()
            adjusted.push(mark)
            curScore.selection.select(result)
        }
        return result
    }

    // Puts lyrics with the same character on a line. Changing `verse` would reset the font
    function replace(mark, segment, track, line) {
        var lyric = newElement(Element.LYRICS)
        lyric.verse = line
        lyric.fontFace = mark.fontFace
        lyric.fontSize = mark.fontSize
        lyric.text = mark.text
        lyric.color = mark.color
        lyric.visible = mark.visible

        var cursor = curScore.newCursor()
        cursor.track = track
        cursor.rewindToTick(segment.tick)
        cursor.add(lyric)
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

    // Turns all staff text marks of the score into lyrics. Returns the one made from `selected`
    function lineUp(selected) {
        var result = selected, staves = {}

        adjusted.push(selected)
        curScore.startCmd("Line up jianzipu")
        setStyle()
        for (var segment = curScore.firstSegment(); segment; segment = segment.next) {
            var texts = []
            for (var i = 0; i < segment.annotations.length; i++) {
                var item = segment.annotations[i]
                if (item.type === Element.STAFF_TEXT && isMark(item) && Jianzipu.parse(lastLine(item))) {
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
            face: mark.fontFace,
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
        var all = lines(mark)
        var before = all.pop()
        var code = Jianzipu.choose(before, field, value, popup.half)
        var next = Jianzipu.next(before, code, popup.half, popup.currentPage)
        curScore.startCmd("Edit jianzipu")
        mark.text = all.concat(code).join("\n")
        curScore.endCmd()

        popup.code = code
        popup.half = next.half
        popup.currentPage = next.page
        if (field === "pinch") {
            followMark()                // a pinch is much taller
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
