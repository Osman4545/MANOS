#!/bin/bash
# MANOS ISO builder. Run on Debian 13 as root. Safe to re-run.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
W="$ROOT/build/live"
ISO="$ROOT/build/MANOS-0.1.0-amd64.iso"
[ "$(id -u)" -eq 0 ] || { echo "Root gerekli: sudo $0" >&2; exit 1; }
. /etc/os-release
[ "${VERSION_CODENAME:-}" = trixie ] || { echo "Debian 13 (trixie) gerekli." >&2; exit 1; }
command -v lb >/dev/null || { apt-get update; apt-get install -y live-build; }
[ "$(df --output=avail -BG "$ROOT" | tail -1 | tr -dc 0-9)" -ge 30 ] || { echo "En az 30 GB boş alan gerekli." >&2; exit 1; }
mkdir -p "$W"; cd "$W"
lb clean --purge || true
rm -rf config auto
sh "$ROOT/config/live-build.sh"
cp "$ROOT"/packages/*.list.chroot config/package-lists/
INC=config/includes.chroot
mkdir -p $INC/usr/lib/manos $INC/usr/share/manos $INC/usr/share/applications config/hooks/normal
cp -a "$ROOT/themes/rootfs/." $INC/
cp "$ROOT"/applications/*.py $INC/usr/lib/manos/
cp "$ROOT"/applications/desktop/*.desktop $INC/usr/share/applications/
cp "$ROOT/branding/logo.svg" "$ROOT/wallpapers/manos.svg" $INC/usr/share/manos/
cp "$ROOT/installer/branding.desc" $INC/usr/share/manos/calamares.desc
cp "$ROOT/installer/show.qml" $INC/usr/share/manos/
cp "$ROOT/scripts/chroot-hook.sh" config/hooks/normal/9000-manos.hook.chroot
chmod +x config/hooks/normal/*.chroot $INC/usr/lib/manos/*
command -v rsvg-convert >/dev/null || apt-get install -y librsvg2-bin
mkdir -p config/bootloaders
cp -a /usr/share/live/build/bootloaders/grub-pc config/bootloaders/
rm -f config/bootloaders/grub-pc/splash.svg*
rsvg-convert -w 800 -h 600 "$ROOT/wallpapers/manos.svg" -o config/bootloaders/grub-pc/splash.png
lb build 2>&1 | tee "$ROOT/build/build.log"
OUT="$(ls MANOS-0.1.0*.iso 2>/dev/null | head -1)"
[ -n "$OUT" ] || { echo "ISO üretilemedi; build/build.log dosyasına bakın." >&2; exit 1; }
mv "$OUT" "$ISO"
(cd "$ROOT/build" && sha256sum "$(basename "$ISO")" > "$(basename "$ISO").sha256")
echo "Hazır: $ISO"
