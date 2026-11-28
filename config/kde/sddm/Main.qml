import QtQuick 2.15
import QtQuick.Layouts 1.15
import SddmComponents 2.0

Rectangle {
    id: root
    width: 1600
    height: 900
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

    RowLayout {
        anchors.left: parent.left
        anchors.top: parent.top
        anchors.margins: 48
        spacing: 14

        Image {
            source: "logo.png"
            sourceSize.width: 52
            sourceSize.height: 52
            Layout.preferredWidth: 52
            Layout.preferredHeight: 52
        }

        ColumnLayout {
            spacing: 0
            Text {
                text: "AUREON"
                color: "#E6EDF3"
                font.family: "Noto Sans"
                font.pixelSize: 21
                font.weight: Font.Bold
                font.letterSpacing: 7
            }
            Text {
                text: "LINUX 1.0  ·  CASCADE"
                color: "#1FD1C7"
                font.family: "Noto Sans"
                font.pixelSize: 10
                font.letterSpacing: 3
            }
        }
    }

    Rectangle {
        id: card
        anchors.centerIn: parent
        width: 420
        height: contentColumn.implicitHeight + 64
        radius: 18
        color: "#E60C1320"
        border.color: "#332A4658"
        border.width: 1

        ColumnLayout {
            id: contentColumn
            anchors.fill: parent
            anchors.margins: 32
            spacing: 12

            Text {
                text: "Welcome back"
                color: "#E6EDF3"
                font.family: "Noto Sans"
                font.pixelSize: 25
                font.weight: Font.DemiBold
                Layout.alignment: Qt.AlignHCenter
            }

            Text {
                text: "Sign in to continue to Aureon Linux"
                color: "#8FA3B8"
                font.family: "Noto Sans"
                font.pixelSize: 12
                Layout.alignment: Qt.AlignHCenter
                Layout.bottomMargin: 6
            }

            Rectangle {
                Layout.fillWidth: true
                height: 46
                radius: 9
                color: "#141F2E"
                border.width: 1
                border.color: userInput.activeFocus ? "#1FD1C7" : "#243244"

                Text {
                    anchors.left: parent.left
                    anchors.leftMargin: 14
                    anchors.verticalCenter: parent.verticalCenter
                    text: "Username"
                    color: "#6F8296"
                    font.family: "Noto Sans"
                    font.pixelSize: 14
                    visible: userInput.text.length === 0
                }

                TextInput {
                    id: userInput
                    anchors.fill: parent
                    anchors.leftMargin: 14
                    anchors.rightMargin: 14
                    verticalAlignment: TextInput.AlignVCenter
                    color: "#E6EDF3"
                    selectionColor: "#1FD1C7"
                    selectedTextColor: "#061014"
                    font.family: "Noto Sans"
                    font.pixelSize: 14
                    selectByMouse: true
                    text: userModel.lastUser
                    Keys.onReturnPressed: passInput.forceActiveFocus()
                }
            }

            Rectangle {
                Layout.fillWidth: true
                height: 46
                radius: 9
                color: "#141F2E"
                border.width: 1
                border.color: passInput.activeFocus ? "#1FD1C7" : "#243244"

                Text {
                    anchors.left: parent.left
                    anchors.leftMargin: 14
                    anchors.verticalCenter: parent.verticalCenter
                    text: "Password"
                    color: "#6F8296"
                    font.family: "Noto Sans"
                    font.pixelSize: 14
                    visible: passInput.text.length === 0
                }

                TextInput {
                    id: passInput
                    anchors.fill: parent
                    anchors.leftMargin: 14
                    anchors.rightMargin: 14
                    verticalAlignment: TextInput.AlignVCenter
                    color: "#E6EDF3"
                    selectionColor: "#1FD1C7"
                    selectedTextColor: "#061014"
                    font.family: "Noto Sans"
                    font.pixelSize: 14
                    echoMode: TextInput.Password
                    selectByMouse: true
                    onAccepted: doLogin()
                }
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

            Rectangle {
                id: loginButton
                Layout.fillWidth: true
                height: 44
                radius: 9
                color: loginMouse.pressed ? "#18B3A9" : (loginMouse.containsMouse ? "#3FE0D6" : "#1FD1C7")

                Text {
                    anchors.centerIn: parent
                    text: "Sign In"
                    color: "#071014"
                    font.family: "Noto Sans"
                    font.pixelSize: 14
                    font.weight: Font.DemiBold
                }

                MouseArea {
                    id: loginMouse
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: doLogin()
                }
            }

            RowLayout {
                Layout.alignment: Qt.AlignHCenter
                Layout.topMargin: 4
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
        anchors.bottomMargin: 28
        text: "Aureon Linux is an independent distribution by Canyon Lake Labs."
        color: "#5F7288"
        font.family: "Noto Sans"
        font.pixelSize: 11
    }

    function doLogin() {
        root.errorMessage = "";
        if (userInput.text.length === 0) {
            root.errorMessage = "Enter your username.";
            userInput.forceActiveFocus();
            return;
        }
        sddm.login(userInput.text, passInput.text, sessionModel.lastIndex);
    }

    Connections {
        target: sddm
        function onLoginFailed() {
            root.errorMessage = "Incorrect username or password.";
            passInput.text = "";
            passInput.forceActiveFocus();
        }
        function onInformationMessage(message) {
            root.errorMessage = message;
        }
    }

    Component.onCompleted: {
        if (userModel.lastUser !== "")
            userInput.text = userModel.lastUser;
        passInput.forceActiveFocus();
    }
}
