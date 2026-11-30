import QtQuick 2.15

Item {
    id: slide
    width: 800
    height: 500

    Rectangle {
        anchors.fill: parent
        color: "#0A0F1A"
    }

    Image {
        anchors.fill: parent
        source: "sidebar.png"
        fillMode: Image.PreserveAspectCrop
        opacity: 0.28
    }

    Column {
        anchors.left: parent.left
        anchors.verticalCenter: parent.verticalCenter
        anchors.leftMargin: 64
        spacing: 18

        Text {
            text: "AUREON LINUX"
            color: "#E6EDF3"
            font.family: "Noto Sans"
            font.pixelSize: 40
            font.weight: Font.Bold
            font.letterSpacing: 10
        }

        Text {
            text: "1.3.1-beta3  ·  DELFINO BETA"
            color: "#54D7C6"
            font.family: "Noto Sans"
            font.pixelSize: 16
            font.letterSpacing: 4
        }

        Rectangle { width: 120; height: 3; color: "#54D7C6"; radius: 1.5 }

        Text {
            width: 520
            text: "Debian stability, a considered KDE Plasma desktop, and a gaming stack that is ready when you are."
            color: "#B9C7D6"
            font.family: "Noto Sans"
            font.pixelSize: 16
            wrapMode: Text.WordWrap
            lineHeight: 1.35
        }

        Text {
            text: "Installing takes a few minutes. Your disk will not be changed until you confirm."
            color: "#6F8296"
            font.family: "Noto Sans"
            font.pixelSize: 12
        }
    }

    Text {
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        anchors.margins: 28
        text: "Canyon Lake Labs"
        color: "#F0C674"
        font.family: "Noto Sans"
        font.pixelSize: 13
        font.weight: Font.DemiBold
    }
}
