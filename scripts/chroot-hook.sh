#!/bin/sh
set -eu
export DEBIAN_FRONTEND=noninteractive
S=/usr/share/manos
# Gaming: Steam and Wine need i386
dpkg --add-architecture i386
apt-get update
echo "steam steam/question select I AGREE" | debconf-set-selections
echo "steam steam/license note ''" | debconf-set-selections
apt-get install -y steam-installer wine wine64 wine32:i386 mesa-vulkan-drivers:i386 libgl1-mesa-dri:i386 gamemode:i386
# Branding images
rsvg-convert -w 3840 -h 2160 $S/manos.svg -o $S/wallpaper.png
P=/usr/share/plymouth/themes/manos
rsvg-convert -w 256 -h 256 $S/logo.svg -o $P/logo.png
rsvg-convert -w 256 -h 256 $S/logo.svg -o $S/logo.png
plymouth-set-default-theme manos
update-initramfs -u
mkdir -p /boot/grub/themes/manos
cp /usr/share/manos/grub-theme.txt /boot/grub/themes/manos/theme.txt
cp $S/wallpaper.png /boot/grub/themes/manos/bg.png
# Calamares: keep Debian modules, replace branding only
C=/etc/calamares
mkdir -p $C/branding/manos
cp $S/calamares.desc $C/branding/manos/branding.desc
cp $S/show.qml $S/logo.png $C/branding/manos/
sed -i 's/^branding:.*/branding: manos/' $C/settings.conf
# Identity (PRETTY_NAME only; ID stays debian so updates keep working)
sed -i 's/^PRETTY_NAME=.*/PRETTY_NAME="MANOS 0.1.0"/' /usr/lib/os-release
systemctl enable NetworkManager bluetooth sddm
