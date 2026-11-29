// Aureon Linux splash screen — Canyon Lake Labs.
import QtQuick 2.15
import QtQuick.Layouts 1.15

Rectangle {
    id: root
    width: 1920
    height: 1080
    color: "#080d16"

    Image {
        anchors.fill: parent
        source: "images/background.png"
        fillMode: Image.PreserveAspectCrop
    }

    ColumnLayout {
        anchors.centerIn: parent
        spacing: 18

        Image {
            Layout.alignment: Qt.AlignHCenter
            source: "images/logo.png"
            sourceSize.width: 180
            sourceSize.height: 180
            Layout.preferredWidth: 180
            Layout.preferredHeight: 180
        }

        Text {
            Layout.alignment: Qt.AlignHCenter
            text: "AUREON"
            color: "#E6EDF3"
            font.family: "Noto Sans"
            font.pixelSize: 34
            font.weight: Font.Bold
            font.letterSpacing: 14
        }

        Text {
            Layout.alignment: Qt.AlignHCenter
            text: "L I N U X   ·   D E L F I N O   B E T A"
            color: "#54D7C6"
            font.family: "Noto Sans"
            font.pixelSize: 12
            font.letterSpacing: 4
        }

        Item { Layout.preferredHeight: 20 }

        Rectangle {
            Layout.alignment: Qt.AlignHCenter
            width: 240
            height: 3
            radius: 1.5
            color: "#1b2b3a"

            Rectangle {
                id: pulse
                width: 90
                height: 3
                radius: 1.5
                color: "#54D7C6"
                x: 0

                SequentialAnimation on x {
                    loops: Animation.Infinite
                    NumberAnimation { from: 0; to: 150; duration: 1100; easing.type: Easing.InOutSine }
                    NumberAnimation { from: 150; to: 0; duration: 1100; easing.type: Easing.InOutSine }
                }
                SequentialAnimation on opacity {
                    loops: Animation.Infinite
                    NumberAnimation { from: 0.55; to: 1.2; duration: 900 }
                    NumberAnimation { from: 1.2; to: 0.55; duration: 900 }
                }
            }
        }
    }

    Text {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 42
        text: "Canyon Lake Labs"
        color: "#6F8296"
        font.family: "Noto Sans"
        font.pixelSize: 12
        font.letterSpacing: 2
    }
}
