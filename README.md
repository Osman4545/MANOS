# MANOS 0.1.0 — Your System. Your Rules.

## Derleme (Debian 13, root, 30+ GB boş alan, internet)
    sudo ./scripts/build.sh
Alternatif: depoyu GitHub’a yükleyin > Actions > “MANOS ISO” > Run workflow.
(Bu yol için ayrı bir Debian makinesi gerekmez; GitHub çalıştırıcısında disk yetmezse derleme başarısız olur.)

## Test
    ./tests/static.sh
    sudo apt install qemu-system-x86 qemu-utils ovmf
    ./tests/iso.sh bios
    ./tests/iso.sh uefi
Kontrol listesi: GRUB, Plymouth, SDDM, masaüstü ve dock, altı uygulama, Calamares kurulumu, kurulu sistemin yeniden açılışı.

## USB
    sudo dd if=build/MANOS-0.1.0-amd64.iso of=/dev/sdX bs=4M status=progress conv=fsync
DİKKAT: /dev/sdX üzerindeki her şey silinir; aygıtı `lsblk` ile doğrulayın.

## Yapı
config/, packages/: live-build · themes/rootfs: sisteme kopyalanan dosyalar · applications/: PyQt6 uygulamaları
branding/, wallpapers/: SVG kaynakları · installer/: Calamares markası · simgeler: themes/rootfs/usr/share/icons/MANOS

## Durum
ISO henüz DERLENMEDİ ve açılış testi YAPILMADI.
Simge paketi temel uygulamaları kapsar; diğer simgeler Breeze Dark’tan gelir. Dock, simge ve canlı menü eklemeleri gerçek sistemde denenmedi.
Secure Boot test edilmedi. Anti-cheat uyumluluğu garanti edilmez.
