// SPDX-License-Identifier: GPL-3.0-only
import QtQuick
import QtQuick.Layouts
import Muse.Ui
import Muse.UiComponents
import "jianzipu.js" as Jianzipu

// Same look and behaviour as the dynamics popup: pages of characters between two arrows
StyledPopupView {
    id: root

    property string code: ""            // the character being edited
    property string face: ""            // the font it is drawn in
    property bool placeAbove: false
    property NavigationSection scoreNavigationSection: null
    property int scoreNavigationOrder: 0

    readonly property bool containsMouse: hoverHandler.hovered

    property var pages: Jianzipu.pages(code)
    property int currentPage: 0

    signal chosen(string field, string value)

    function goToPage(page, buttonIndex) {
        currentPage = (page + pages.length) % pages.length
        Qt.callLater(focusButton, buttonIndex)
    }

    function focusButton(index) {
        var button = buttons.itemAt(index < 0 ? buttons.count - 1 : index)
        if (button) {
            button.navigation.requestActive()
        }
    }

    onPagesChanged: currentPage = Math.max(0, Math.min(currentPage, pages.length - 1))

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

    RowLayout {
        id: content

        width: 292
        height: 36
        spacing: 1

        NavigationPanel {
            id: navPanel
            name: "JianzipuPopup"
            direction: NavigationPanel.Horizontal
            section: root.scoreNavigationSection
            order: root.scoreNavigationOrder
            accessible.name: "Jianzipu popup"

            onNavigationEvent: function(event) {
                if (event.type === NavigationEvent.Escape) {
                    root.close()
                }
            }
        }

        FlatButton {
            implicitWidth: 16
            Layout.fillHeight: true
            transparent: true

            contentItem: StyledIconLabel {
                iconCode: IconCode.CHEVRON_LEFT
                font.pixelSize: 16
            }

            onClicked: root.goToPage(root.currentPage - 1, -1)
        }

        Item { Layout.fillWidth: true }

        Repeater {
            id: buttons

            model: root.pages[root.currentPage]

            delegate: FlatButton {
                id: button

                required property var modelData
                required property int index

                implicitWidth: 31
                Layout.fillHeight: true

                transparent: !modelData.checked
                accentButton: modelData.checked

                toolTipTitle: modelData.name
                toolTipDescription: modelData.hint

                navigation.panel: navPanel
                navigation.order: index
                navigation.onNavigationEvent: function(event) {
                    var back = event.type === NavigationEvent.Up || event.type === NavigationEvent.Left
                    var forward = event.type === NavigationEvent.Down || event.type === NavigationEvent.Right
                    if (back && button.index === 0) {
                        root.goToPage(root.currentPage - 1, -1)
                        event.accepted = true
                    } else if (forward && button.index === buttons.count - 1) {
                        root.goToPage(root.currentPage + 1, 0)
                        event.accepted = true
                    }
                }

                // The font draws small parts such as 大 far from where text starts,
                // so scale each glyph to the button and centre its ink. Those parts also
                // have no width, and Qt Quick skips text without any: the space adds some
                contentItem: Item {
                    implicitWidth: 25
                    implicitHeight: 26

                    Text {
                        readonly property var box: button.modelData.box
                        readonly property real unit: font.pixelSize / 1024

                        readonly property int space: 260        // its width, in font units

                        text: " " + button.modelData.glyph
                        textFormat: Text.PlainText
                        color: ui.theme.fontPrimaryColor
                        font.family: root.face
                        font.pixelSize: Math.min(80, Math.floor(Math.min(25 / (box[2] - box[0]), 26 / (box[3] - box[1])) * 1024))

                        x: parent.implicitWidth / 2 - ((box[0] + box[2]) / 2 + space) * unit
                        y: parent.implicitHeight / 2 - baselineOffset + (box[1] + box[3]) / 2 * unit
                    }
                }

                onClicked: root.chosen(modelData.field, modelData.value)
            }
        }

        Item { Layout.fillWidth: true }

        FlatButton {
            implicitWidth: 16
            Layout.fillHeight: true
            transparent: true

            contentItem: StyledIconLabel {
                iconCode: IconCode.CHEVRON_RIGHT
                font.pixelSize: 16
            }

            onClicked: root.goToPage(root.currentPage + 1, 0)
        }
    }
}
