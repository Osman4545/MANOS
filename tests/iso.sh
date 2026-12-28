#!/bin/bash
# Usage: tests/iso.sh bios|uefi   (verifies checksum, then boots in QEMU)
set -euo pipefail
cd "$(dirname "$0")/../build"
sha256sum -c MANOS-0.1.0-amd64.iso.sha256
[ -f test-disk.qcow2 ] || qemu-img create -f qcow2 test-disk.qcow2 40G
A=(-m 4096 -smp 2 -vga virtio -cdrom MANOS-0.1.0-amd64.iso -drive file=test-disk.qcow2,if=virtio)
[ -w /dev/kvm ] && A+=(-enable-kvm -cpu host)
case "${1:-bios}" in
  uefi) A+=(-bios /usr/share/ovmf/OVMF.fd) ;;
  bios) ;;
  *) echo "bios|uefi" >&2; exit 1 ;;
esac
exec qemu-system-x86_64 "${A[@]}"
