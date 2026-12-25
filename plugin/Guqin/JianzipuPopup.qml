// SPDX-License-Identifier: GPL-3.0-only
import QtQuick
import QtQuick.Layouts
import Muse.Ui
import Muse.UiComponents
import "jianzipu.js" as Jianzipu
import "ink.js" as Ink

// Same look and behaviour as the dynamics popup: pages of characters between two arrows.
// A title says what the page is for, and a pinch has a button for each of its strings
StyledPopupView {
    id: root

    property string code: ""            // the character being edited
    property int half: 0                // the string of a pinch being edited: 0 is left, 1 is right
    property bool placeAbove: false
    property NavigationSection scoreNavigationSection: null
    property int scoreNavigationOrder: 0

    readonly property bool containsMouse: hoverHandler.hovered

    property var pages: Jianzipu.pages(code, half)
    property int currentPage: 0
    readonly property var page: pages[Math.min(currentPage, pages.length - 1)]

    signal chosen(string field, string value)

    function goToPage(page, buttonIndex) {
        currentPage = (page + pages.length) % pages.length
        if (!containsMouse) {           // the score keeps the keyboard, so that Ctrl+Z works
            Qt.callLater(focusButton, buttonIndex)
        }
    }

    // Stays with the same kind of choice
    function goToHalf(index) {
        var title = page.title
        half = index
        currentPage = Jianzipu.pageNamed(code, half, title)
    }

    function focusButton(index) {
        var button = buttons.itemAt(index < 0 ? buttons.count - 1 : index)
        if (button) {
            button.navigation.requestActive()
        }
    }

    margins: 4
    contentWidth: content.width
    contentHeight: content.height
    showArrow: false

    openPolicies: PopupView.NoActivateFocus
    focusPolicies: PopupView.DefaultFocus & ~PopupView.ClickFocus
    placementPolicies: placeAbove ? PopupView.PreferAbove : PopupView.PreferBelow
    navigationSection: null

    HoverHandler {
        id: hoverHandler
        parent: root.contentItem
    }

    component PopupPanel: NavigationPanel {
        direction: NavigationPanel.Horizontal
        section: root.scoreNavigationSection
        onNavigationEvent: function(event) {
            if (event.type === NavigationEvent.Escape) {
                root.close()
            }
        }
    }

    component Arrow: FlatButton {
        property int step: 1

        implicitWidth: 16
        Layout.fillHeight: true
        visible: root.pages.length > 1
        transparent: true

        contentItem: StyledIconLabel {
            iconCode: step < 0 ? IconCode.CHEVRON_LEFT : IconCode.CHEVRON_RIGHT
            font.pixelSize: 16
        }

        onClicked: root.goToPage(root.currentPage + step, step < 0 ? -1 : 0)
    }

    ColumnLayout {
        id: content

        width: 316
        spacing: 2

        PopupPanel {
            id: halfPanel
            name: "JianzipuPopupStrings"
            order: root.scoreNavigationOrder
            enabled: halves.visible
            accessible.name: "Strings of the pinch"
        }

        PopupPanel {
            id: navPanel
            name: "JianzipuPopup"
            order: root.scoreNavigationOrder + 1
            accessible.name: "Jianzipu popup"
        }

        RowLayout {
            id: halves

            visible: Jianzipu.isPinch(root.code)
            spacing: 4

            Repeater {
                model: ["Left string", "Right string"]

                delegate: FlatButton {
                    required property string modelData
                    required property int index

                    Layout.fillWidth: true
                    Layout.preferredWidth: 1        // equal shares
                    Layout.preferredHeight: 24

                    text: modelData
                    accentButton: root.half === index

                    navigation.panel: halfPanel
                    navigation.order: index

                    onClicked: root.goToHalf(index)
                }
            }
        }

        StyledTextLabel {
            Layout.alignment: Qt.AlignHCenter
            text: root.page.title
            opacity: 0.8
        }

        RowLayout {
            spacing: 1

            Arrow { step: -1 }

            Item { Layout.fillWidth: true }

            GridLayout {
                columns: root.page.columns
                rowSpacing: 0
                columnSpacing: 1

                Repeater {
                    id: buttons

                    model: root.page.items

                    delegate: FlatButton {
                        id: button

                        required property var modelData
                        required property int index

                        // Hui and tenths have their number below, so they don't look like strings
                        readonly property string caption: modelData.unit ? modelData.unit + " " + modelData.value : ""

                        implicitWidth: root.page.items[0].unit ? 39 : root.page.columns > 8 ? 30 : 31
                        implicitHeight: root.page.items[0].unit ? 44 : 36

                        transparent: !modelData.checked
                        accentButton: modelData.checked

                        toolTipTitle: modelData.name
                        toolTipDescription: modelData.hint

                        navigation.panel: navPanel
                        navigation.order: index
                        navigation.onNavigationEvent: function(event) {
                            var up = event.type === NavigationEvent.Up
                            var down = event.type === NavigationEvent.Down
                            var columns = root.page.columns
                            if ((up || down) && buttons.count > columns) {      // more rows
                                var other = button.index + (up ? -columns : columns)
                                if (other >= 0 && other < buttons.count) {
                                    root.focusButton(other)
                                }
                                event.accepted = true
                            } else if ((up || event.type === NavigationEvent.Left) && button.index === 0) {
                                root.goToPage(root.currentPage - 1, -1)
                                event.accepted = true
                            } else if ((down || event.type === NavigationEvent.Right) && button.index === buttons.count - 1) {
                                root.goToPage(root.currentPage + 1, 0)
                                event.accepted = true
                            }
                        }

                        // The font draws parts such as 大 where they sit in a character, so scale
                        // each glyph to the button, up to a limit that keeps small signs from looking
                        // bold, and centre its ink. Those parts also have no
                        // width, and Qt Quick skips text without any: the space adds some
                        contentItem: Column {
                            Item {
                                id: glyph

                                implicitWidth: button.caption ? 33 : 25
                                implicitHeight: button.caption ? 20 : 26

                                Text {
                                    readonly property var box: Ink.BOXES[button.modelData.glyph]
                                    readonly property real unit: font.pixelSize / 1000

                                    text: " " + button.modelData.glyph
                                    textFormat: Text.PlainText
                                    renderType: Text.CurveRendering     // small parts are blurry otherwise
                                    color: ui.theme.fontPrimaryColor
                                    font.family: Jianzipu.FONT
                                    font.pixelSize: Math.min(60, Math.floor(1000 * Math.min(glyph.width / (box[2] - box[0]),
                                                                                  glyph.height / (box[3] - box[1]))))

                                    x: glyph.width / 2 - ((box[0] + box[2]) / 2 + Ink.SPACE) * unit
                                    y: glyph.height / 2 - baselineOffset + (box[1] + box[3]) / 2 * unit
                                }
                            }

                            StyledTextLabel {
                                width: glyph.width
                                visible: text !== ""
                                text: button.caption
                                font.pixelSize: 11
                            }
                        }

                        onClicked: root.chosen(modelData.field, modelData.value)
                    }
                }
            }

            Item { Layout.fillWidth: true }

            Arrow { step: 1 }
        }
    }
}
