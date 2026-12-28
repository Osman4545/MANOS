#!/bin/sh
# Applies wallpaper and floating dock once per user
M="${XDG_CONFIG_HOME:-$HOME/.config}/manos-configured"
[ -e "$M" ] && exit 0
sleep 5
qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript '
panels().forEach(function(p){p.remove()});
var d=new Panel; d.location="bottom"; d.height=56; d.floating=true;
d.alignment="center"; d.lengthMode="fit";
["org.kde.plasma.kickoff","org.manos.dock","org.kde.plasma.icontasks","org.kde.plasma.systemtray","org.kde.plasma.digitalclock"].forEach(function(w){d.addWidget(w)});
desktops().forEach(function(k){k.wallpaperPlugin="org.kde.image";
k.currentConfigGroup=["Wallpaper","org.kde.image","General"];
k.writeConfig("Image","file:///usr/share/manos/wallpaper.png")});
' && mkdir -p "$(dirname "$M")" && touch "$M"
python3 /usr/lib/manos/manos.py welcome &
