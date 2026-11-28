import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import SddmComponents 2.0

Rectangle {
    id: root
    width: 1920
    height: 1080
    color: "#0A0F1A"

    property string errorMessage: ""

    Image {
        anchors.fill: parent
        source: "background.png"
        fillMode: Image.PreserveAspectCrop
    }

    Rectangle {
        anchors.fill: parent
        gradient: Gradient {
            GradientStop { position: 0.0; color: "#B3060B14" }
            GradientStop { position: 0.55; color: "#66060B14" }
            GradientStop { position: 1.0; color: "#CC060B14" }
        }
    }

    // Brand mark, top left
    RowLayout {
        anchors.left: parent.left
        anchors.top: parent.top
        anchors.margins: 56
        spacing: 16

        Image {
            source: "logo.png"
            sourceSize.width: 54
            sourceSize.height: 54
            Layout.preferredWidth: 54
            Layout.preferredHeight: 54
        }

        ColumnLayout {
            spacing: 0
            Text {
                text: "AUREON"
                color: "#E6EDF3"
                font.family: "Noto Sans"
                font.pixelSize: 22
                font.weight: Font.Bold
                font.letterSpacing: 8
            }
            Text {
                text: "LINUX 1.0  ·  CASCADE"
                color: "#1FD1C7"
                font.family: "Noto Sans"
                font.pixelSize: 11
                font.letterSpacing: 3
            }
        }
    }

    // Login card
    Rectangle {
        id: card
        anchors.centerIn: parent
        width: 420
        height: contentColumn.implicitHeight + 72
        radius: 18
        color: "#E60C1320"
        border.color: "#332A4658"
        border.width: 1

        ColumnLayout {
            id: contentColumn
            anchors.fill: parent
            anchors.margins: 36
            spacing: 14

            Text {
                text: "Welcome back"
                color: "#E6EDF3"
                font.family: "Noto Sans"
                font.pixelSize: 26
                font.weight: Font.DemiBold
                Layout.alignment: Qt.AlignHCenter
            }

            Text {
                text: "Sign in to continue to Aureon Linux"
                color: "#8FA3B8"
                font.family: "Noto Sans"
                font.pixelSize: 12
                Layout.alignment: Qt.AlignHCenter
                Layout.bottomMargin: 8
            }

            TextField {
                id: userField
                Layout.fillWidth: true
                placeholderText: "Username"
                text: userModel.lastUser
                color: "#E6EDF3"
                placeholderTextColor: "#6F8296"
                font.family: "Noto Sans"
                font.pixelSize: 14
                selectByMouse: true
                background: Rectangle {
                    color: "#141F2E"
                    radius: 9
                    border.color: userField.activeFocus ? "#1FD1C7" : "#243244"
                    border.width: 1
                }
                leftPadding: 14
                rightPadding: 14
                topPadding: 12
                bottomPadding: 12
                Keys.onReturnPressed: passField.forceActiveFocus()
            }

            TextField {
                id: passField
                Layout.fillWidth: true
                placeholderText: "Password"
                echoMode: TextInput.Password
                color: "#E6EDF3"
                placeholderTextColor: "#6F8296"
                font.family: "Noto Sans"
                font.pixelSize: 14
                selectByMouse: true
                background: Rectangle {
                    color: "#141F2E"
                    radius: 9
                    border.color: passField.activeFocus ? "#1FD1C7" : "#243244"
                    border.width: 1
                }
                leftPadding: 14
                rightPadding: 14
                topPadding: 12
                bottomPadding: 12
                onAccepted: doLogin()
            }

            Text {
                text: root.errorMessage
                color: "#FF7A7A"
                font.family: "Noto Sans"
                font.pixelSize: 12
                Layout.fillWidth: true
                horizontalAlignment: Text.AlignHCenter
                visible: root.errorMessage.length > 0
                wrapMode: Text.WordWrap
            }

            Button {
                id: loginButton
                Layout.fillWidth: true
                text: "Sign In"
                font.family: "Noto Sans"
                font.pixelSize: 14
                font.weight: Font.DemiBold
                contentItem: Text {
                    text: loginButton.text
                    color: "#071014"
                    font: loginButton.font
                    horizontalAlignment: Text.AlignHCenter
                    verticalAlignment: Text.AlignVCenter
                }
                background: Rectangle {
                    radius: 9
                    color: loginButton.down ? "#18B3A9" : (loginButton.hovered ? "#3FE0D6" : "#1FD1C7")
                }
                onClicked: doLogin()
            }

            RowLayout {
                Layout.alignment: Qt.AlignHCenter
                Layout.topMargin: 6
                spacing: 18

                Text {
                    text: "Sleep"
                    color: "#8FA3B8"
                    font.family: "Noto Sans"
                    font.pixelSize: 12
                    MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: sddm.suspend() }
                }
                Text {
                    text: "Restart"
                    color: "#8FA3B8"
                    font.family: "Noto Sans"
                    font.pixelSize: 12
                    MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: sddm.reboot() }
                }
                Text {
                    text: "Shut Down"
                    color: "#8FA3B8"
                    font.family: "Noto Sans"
                    font.pixelSize: 12
                    MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: sddm.powerOff() }
                }
            }
        }
    }

    Text {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 32
        text: "Aureon Linux is an independent distribution by Canyon Lake Labs."
        color: "#5F7288"
        font.family: "Noto Sans"
        font.pixelSize: 11
    }

    function doLogin() {
        root.errorMessage = "";
        if (userField.text.length === 0) {
            root.errorMessage = "Enter your username.";
            userField.forceActiveFocus();
            return;
        }
        sddm.login(userField.text, passField.text, sessionModel.lastIndex);
    }

    Connections {
        target: sddm
        function onLoginFailed() {
            root.errorMessage = "Incorrect username or password.";
            passField.text = "";
            passField.forceActiveFocus();
        }
        function onInformationMessage(message) {
            root.errorMessage = message;
        }
    }

    Component.onCompleted: {
        if (userModel.lastUser !== "")
            userField.text = userModel.lastUser;
        passField.forceActiveFocus();
    }
}
