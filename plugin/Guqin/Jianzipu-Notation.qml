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
    version: "1.0.0"
    categoryCode: "composing-arranging-tools"

    property Item view: null            // the score view
    property var press: null            // follows the left mouse button there
    property var popup: null
    property var offeredFor: null       // the mark the popup was last opened for
    property var typedIn: null          // the mark open in MuseScore's own text editor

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

    function selectedMark() {
        if (!curScore) {
            return null
        }
        var elements = curScore.selection.elements
        if (elements.length !== 1) {
            return null
        }
        var element = elements[0]
        if (!element || element.type !== Element.STAFF_TEXT || Jianzipu.FONTS.indexOf(element.fontFace) < 0) {
            return null
        }
        return element
    }

    // One staff text may hold several characters, one per line; the last one is edited
    function lines(mark) {
        return mark.text.replace(/<br\s*\/?>/g, "\n").replace(/<[^>]*>/g, "").split(/\r?\n/)
    }

    function lastLine(mark) {
        return lines(mark).pop()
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

    function openPopup(mark) {
        closePopup()

        var code = lastLine(mark)
        if (Jianzipu.pages(code).length === 0) {
            return
        }
        var panel = view.navigationPanel
        popup = popupComponent.createObject(anchor, {
            code: code,
            currentPage: Jianzipu.firstPage(code),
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
        var code = Jianzipu.choose(all.pop(), field, value)
        curScore.startCmd("Edit jianzipu")
        mark.text = all.concat(code).join("\n")
        curScore.endCmd()

        popup.code = code
        if (field === "pinch") {
            popup.currentPage = Jianzipu.parse(code).pinch ? 0 : 1      // choose the second string next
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
            offeredFor = mark
            openPopup(mark)
        } else if (popup && popup.code !== lastLine(mark)) {
            openPopup(mark)             // undone, redone or typed over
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
