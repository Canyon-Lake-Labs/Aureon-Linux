import QtQuick 2.15
import QtQuick.Layouts 1.15

Rectangle {
    id: root
    width: 1600
    height: 900
    color: "#080D16"

    property string errorMessage: ""
    property string selectedUser: userModel.lastUser
    property bool manualUser: false
    property bool showPassword: false
    property int sessionIndex: sessionModel.lastIndex >= 0 ? sessionModel.lastIndex : 0
    property string sessionName: ""

    function refreshSessionName() {
        var label = "";
        try {
            label = sessionModel.data(sessionModel.index(sessionIndex, 0), Qt.UserRole + 4) || "";
        } catch (e) {
            label = "";
        }
        if (!label) {
            var item = sessionStash.itemAt(sessionIndex);
            label = item && item.sname ? item.sname : "";
        }
        sessionName = label;
    }

    function cycleSession() {
        if (sessionModel.count <= 0)
            return;
        sessionIndex = (sessionIndex + 1) % sessionModel.count;
        refreshSessionName();
    }

    function doLogin() {
        root.errorMessage = "";
        var username = manualUser ? userInput.text.trim() : selectedUser;
        if (username.length === 0) {
            root.errorMessage = "Enter your username.";
            if (manualUser)
                userInput.forceActiveFocus();
            return;
        }
        sddm.login(username, passInput.text, sessionIndex);
    }

    Image {
        anchors.fill: parent
        source: "background.png"
        fillMode: Image.PreserveAspectCrop
        asynchronous: false
    }

    Rectangle {
        anchors.fill: parent
        gradient: Gradient {
            GradientStop { position: 0.0; color: "#C0080D16" }
            GradientStop { position: 0.52; color: "#66080D16" }
            GradientStop { position: 1.0; color: "#D9080D16" }
        }
    }

    // Hidden helpers make session names readable without relying on a
    // particular SDDM ComboBox implementation.
    Item {
        id: sessionStash
        visible: false
        Repeater {
            model: sessionModel
            delegate: Item { property string sname: (model.name || "") }
        }
    }

    Timer {
        interval: 150
        running: true
        repeat: false
        onTriggered: root.refreshSessionName()
    }

    RowLayout {
        anchors.left: parent.left
        anchors.top: parent.top
        anchors.margins: 48
        spacing: 14

        Image {
            source: "logo.png"
            sourceSize.width: 56
            sourceSize.height: 56
            Layout.preferredWidth: 56
            Layout.preferredHeight: 56
        }

        ColumnLayout {
            spacing: 0
            Text {
                text: "AUREON"
                color: "#F2F7FB"
                font.family: "Noto Sans"
                font.pixelSize: 22
                font.weight: Font.Bold
                font.letterSpacing: 7
            }
            Text {
                text: "LINUX 1.3.1 BETA2  ·  DELFINO"
                color: "#54D7C6"
                font.family: "Noto Sans"
                font.pixelSize: 10
                font.letterSpacing: 3
            }
        }
    }

    ColumnLayout {
        anchors.right: parent.right
        anchors.top: parent.top
        anchors.margins: 48
        spacing: 2
        Text {
            id: clock
            text: Qt.formatTime(new Date(), "hh:mm")
            color: "#F2F7FB"
            font.family: "Noto Sans"
            font.pixelSize: 22
            font.weight: Font.DemiBold
            Layout.alignment: Qt.AlignRight
        }
        Text {
            text: Qt.formatDateTime(new Date(), "dddd, MMMM d")
            color: "#8FA8B8"
            font.family: "Noto Sans"
            font.pixelSize: 12
            Layout.alignment: Qt.AlignRight
        }
        Text {
            text: sddm.hostName ? sddm.hostName : ""
            color: "#647A8B"
            font.family: "Noto Sans"
            font.pixelSize: 11
            Layout.alignment: Qt.AlignRight
        }
    }

    Timer {
        interval: 1000
        repeat: true
        running: true
        onTriggered: {
            clock.text = Qt.formatTime(new Date(), "hh:mm");
        }
    }

    Rectangle {
        id: card
        anchors.centerIn: parent
        width: 560
        height: contentColumn.implicitHeight + 64
        radius: 20
        color: "#ED0D1622"
        border.color: "#405C7080"
        border.width: 1

        ColumnLayout {
            id: contentColumn
            anchors.fill: parent
            anchors.margins: 32
            spacing: 12

            Text {
                text: root.manualUser ? "Other user" : "Who's signing in?"
                color: "#F2F7FB"
                font.family: "Noto Sans"
                font.pixelSize: 25
                font.weight: Font.DemiBold
                Layout.alignment: Qt.AlignHCenter
            }

            Text {
                text: "Select your account, then enter your password."
                color: "#8FA8B8"
                font.family: "Noto Sans"
                font.pixelSize: 12
                Layout.alignment: Qt.AlignHCenter
                Layout.bottomMargin: 2
            }

            ListView {
                id: accountList
                Layout.fillWidth: true
                Layout.preferredHeight: 88
                orientation: ListView.Horizontal
                spacing: 10
                clip: true
                visible: !root.manualUser
                model: userModel
                currentIndex: userModel.lastIndex >= 0 ? userModel.lastIndex : 0

                delegate: Rectangle {
                    width: 164
                    height: 82
                    radius: 14
                    color: ListView.isCurrentItem ? "#234B5364" : (accountMouse.containsMouse ? "#1A26323E" : "#101C2834")
                    border.width: 1
                    border.color: ListView.isCurrentItem ? "#54D7C6" : "#263D4C5A"

                    RowLayout {
                        anchors.fill: parent
                        anchors.margins: 12
                        spacing: 10

                        Rectangle {
                            width: 46
                            height: 46
                            radius: 23
                            color: "#173742"
                            border.width: 1
                            border.color: "#2B6570"

                            Image {
                                anchors.fill: parent
                                source: model.icon ? model.icon : ""
                                fillMode: Image.PreserveAspectCrop
                                visible: model.icon && model.icon.length > 0
                            }
                            Text {
                                anchors.centerIn: parent
                                text: (model.realName ? model.realName : model.name).charAt(0).toUpperCase()
                                color: "#54D7C6"
                                font.family: "Noto Sans"
                                font.pixelSize: 20
                                font.weight: Font.Bold
                                visible: !model.icon || model.icon.length === 0
                            }
                        }

                        ColumnLayout {
                            Layout.fillWidth: true
                            spacing: 1
                            Text {
                                text: model.realName ? model.realName : model.name
                                color: "#F2F7FB"
                                font.family: "Noto Sans"
                                font.pixelSize: 13
                                font.weight: Font.DemiBold
                                elide: Text.ElideRight
                                Layout.fillWidth: true
                            }
                            Text {
                                text: model.name
                                color: "#8FA8B8"
                                font.family: "Noto Sans"
                                font.pixelSize: 10
                                elide: Text.ElideRight
                                Layout.fillWidth: true
                            }
                        }
                    }

                    MouseArea {
                        id: accountMouse
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: {
                            accountList.currentIndex = index;
                            root.selectedUser = model.name;
                            root.manualUser = false;
                            passInput.text = "";
                            passInput.forceActiveFocus();
                        }
                    }
                }
            }

            Rectangle {
                Layout.fillWidth: true
                height: 42
                radius: 9
                color: "#101C2834"
                border.width: 1
                border.color: userInput.activeFocus ? "#54D7C6" : "#263D4C5A"
                visible: root.manualUser

                Text {
                    anchors.left: parent.left
                    anchors.leftMargin: 14
                    anchors.verticalCenter: parent.verticalCenter
                    text: "Username"
                    color: "#6F8798"
                    font.family: "Noto Sans"
                    font.pixelSize: 13
                    visible: userInput.text.length === 0
                }

                TextInput {
                    id: userInput
                    anchors.fill: parent
                    anchors.leftMargin: 14
                    anchors.rightMargin: 14
                    verticalAlignment: TextInput.AlignVCenter
                    color: "#F2F7FB"
                    selectionColor: "#54D7C6"
                    selectedTextColor: "#061014"
                    font.family: "Noto Sans"
                    font.pixelSize: 13
                    selectByMouse: true
                    Keys.onReturnPressed: passInput.forceActiveFocus()
                }
            }

            RowLayout {
                Layout.fillWidth: true
                spacing: 8

                Text {
                    Layout.fillWidth: true
                    text: root.manualUser ? "" : (root.selectedUser.length > 0 ? "Account: " + root.selectedUser : "No local account selected")
                    color: "#8FA8B8"
                    font.family: "Noto Sans"
                    font.pixelSize: 11
                    elide: Text.ElideRight
                }

                Text {
                    text: root.manualUser ? "Use account list" : "Other user"
                    color: "#54D7C6"
                    font.family: "Noto Sans"
                    font.pixelSize: 11
                    MouseArea {
                        anchors.fill: parent
                        cursorShape: Qt.PointingHandCursor
                        onClicked: {
                            root.manualUser = !root.manualUser;
                            root.errorMessage = "";
                            if (root.manualUser) {
                                userInput.text = root.selectedUser;
                                userInput.forceActiveFocus();
                            } else {
                                passInput.text = "";
                                passInput.forceActiveFocus();
                            }
                        }
                    }
                }
            }

            Rectangle {
                Layout.fillWidth: true
                height: 46
                radius: 9
                color: "#101C2834"
                border.width: 1
                border.color: passInput.activeFocus ? "#54D7C6" : "#263D4C5A"

                Text {
                    anchors.left: parent.left
                    anchors.leftMargin: 14
                    anchors.right: showButton.left
                    anchors.rightMargin: 8
                    anchors.verticalCenter: parent.verticalCenter
                    text: "Password"
                    color: "#6F8798"
                    font.family: "Noto Sans"
                    font.pixelSize: 13
                    visible: passInput.text.length === 0
                }

                TextInput {
                    id: passInput
                    anchors.fill: parent
                    anchors.leftMargin: 14
                    anchors.rightMargin: 62
                    verticalAlignment: TextInput.AlignVCenter
                    color: "#F2F7FB"
                    selectionColor: "#54D7C6"
                    selectedTextColor: "#061014"
                    font.family: "Noto Sans"
                    font.pixelSize: 13
                    echoMode: root.showPassword ? TextInput.Normal : TextInput.Password
                    selectByMouse: true
                    onAccepted: root.doLogin()
                }

                Text {
                    id: showButton
                    anchors.right: parent.right
                    anchors.rightMargin: 14
                    anchors.verticalCenter: parent.verticalCenter
                    text: root.showPassword ? "Hide" : "Show"
                    color: "#8FA8B8"
                    font.family: "Noto Sans"
                    font.pixelSize: 11
                    MouseArea {
                        anchors.fill: parent
                        cursorShape: Qt.PointingHandCursor
                        onClicked: {
                            root.showPassword = !root.showPassword;
                            passInput.forceActiveFocus();
                        }
                    }
                }
            }

            Text {
                text: root.errorMessage
                color: "#FF8A8A"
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
                color: loginMouse.pressed ? "#2CBFB0" : (loginMouse.containsMouse ? "#7DEAD9" : "#54D7C6")

                Text {
                    anchors.centerIn: parent
                    text: "Sign In"
                    color: "#061014"
                    font.family: "Noto Sans"
                    font.pixelSize: 14
                    font.weight: Font.DemiBold
                }

                MouseArea {
                    id: loginMouse
                    anchors.fill: parent
                    hoverEnabled: true
                    cursorShape: Qt.PointingHandCursor
                    onClicked: root.doLogin()
                }
            }

            RowLayout {
                Layout.fillWidth: true
                spacing: 12

                Text {
                    Layout.fillWidth: true
                    text: root.sessionName.length > 0 ? "Session: " + root.sessionName : "Session"
                    color: "#8FA8B8"
                    font.family: "Noto Sans"
                    font.pixelSize: 11
                    elide: Text.ElideRight
                }

                Text {
                    text: "Change"
                    color: "#54D7C6"
                    font.family: "Noto Sans"
                    font.pixelSize: 11
                    visible: sessionModel.count > 1
                    MouseArea {
                        anchors.fill: parent
                        cursorShape: Qt.PointingHandCursor
                        onClicked: root.cycleSession()
                    }
                }
            }

            RowLayout {
                Layout.alignment: Qt.AlignHCenter
                Layout.topMargin: 2
                spacing: 18

                Text {
                    text: "Sleep"
                    color: "#8FA8B8"
                    font.family: "Noto Sans"
                    font.pixelSize: 12
                    MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: sddm.suspend() }
                }
                Text {
                    text: "Restart"
                    color: "#8FA8B8"
                    font.family: "Noto Sans"
                    font.pixelSize: 12
                    MouseArea { anchors.fill: parent; cursorShape: Qt.PointingHandCursor; onClicked: sddm.reboot() }
                }
                Text {
                    text: "Shut Down"
                    color: "#8FA8B8"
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
            root.selectedUser = userModel.lastUser;
        if (userModel.lastIndex >= 0)
            accountList.currentIndex = userModel.lastIndex;
        refreshSessionName();
        passInput.forceActiveFocus();
    }
}
