import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasma5support as P5

PlasmoidItem {
    preferredRepresentation: fullRepresentation
    P5.DataSource {
        id: run; engine: "executable"
        onNewData: (source, data) => disconnectSource(source)
    }
    fullRepresentation: Row {
        id: row
        Layout.minimumWidth: implicitWidth
        Layout.preferredWidth: implicitWidth
        Repeater {
            model: [["system-file-manager","dolphin"],["firefox-esr","firefox-esr"],["utilities-terminal","konsole"],
                    ["manos-software","python3 /usr/lib/manos/manos.py software"],["manos-settings","python3 /usr/lib/manos/manos.py settings"]]
            Item {
                width: 52; height: 52
                Kirigami.Icon {
                    anchors.centerIn: parent
                    source: modelData[0]
                    width: mouse.containsMouse ? 50 : 36; height: width
                    Behavior on width { NumberAnimation { duration: Kirigami.Units.shortDuration; easing.type: Easing.OutBack } }
                }
                MouseArea { id: mouse; anchors.fill: parent; hoverEnabled: true; onClicked: run.connectSource(modelData[1]) }
            }
        }
    }
}
