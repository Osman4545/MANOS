#!/bin/sh
set -eu
lb config noauto \
  --distribution trixie --architectures amd64 \
  --archive-areas "main contrib non-free non-free-firmware" \
  --binary-images iso-hybrid --bootloaders "grub-pc,grub-efi" \
  --debian-installer none --apt-recommends true --firmware-chroot true \
  --image-name MANOS-0.1.0 --iso-volume MANOS_0_1_0 --iso-application MANOS \
  --bootappend-live "boot=live components quiet splash locales=tr_TR.UTF-8 keyboard-layouts=tr timezone=Europe/Istanbul username=manos hostname=manos"
