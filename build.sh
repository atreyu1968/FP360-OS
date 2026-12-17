#!/usr/bin/env bash
set -Eeuo pipefail
root="$(cd -- "$(dirname -- "$0")" && pwd)"
profile="${1:-lite}"
case "$profile" in lite|education|studio) ;; *) echo "Perfil no válido" >&2; exit 2;; esac
[[ $EUID -eq 0 ]] || { echo "Ejecute como root dentro de una VM Debian 13 dedicada." >&2; exit 1; }
[[ "$(dpkg --print-architecture)" == amd64 ]] || { echo "Se requiere amd64" >&2; exit 1; }
. /etc/os-release
[[ "$ID" == debian && "$VERSION_CODENAME" == trixie ]] || { echo "Se requiere Debian 13 Trixie" >&2; exit 1; }
for cmd in lb debootstrap xorriso mksquashfs python3; do command -v "$cmd" >/dev/null || { echo "Falta $cmd" >&2; exit 1; }; done
version="$(cat "$root/VERSION")"
[[ "$version" =~ ^[0-9]+\.[0-9]+\.[0-9]+[-a-zA-Z0-9.]*$ ]] || exit 2
mkdir -p "$root/.build" "$root/dist"
work="$(mktemp -d "$root/.build/$profile.XXXXXXXX")"
echo "Directorio de trabajo: $work"
cd "$work"
lb config --mode debian --distribution trixie --architecture amd64 \
  --binary-image iso-hybrid --bootloaders 'syslinux grub-efi' --archive-areas "main contrib non-free-firmware" \
  --debian-installer live --debian-installer-gui true \
  --apt-recommends false --security true --updates true \
  --bootappend-live "boot=live components locales=es_ES.UTF-8 keyboard-layouts=es timezone=Atlantic/Canary" \
  --bootappend-install "locale=es_ES.UTF-8 keyboard-configuration/xkb-keymap=es time/zone=Atlantic/Canary" \
  --iso-application "FP360 OS" --iso-publisher "FP360 OS" \
  --iso-volume "FP360_OS_0_1" --firmware-chroot true --firmware-binary true
cp -a "$root/live/config/." config/
bash "$root/branding/stage-login.sh" config/includes.chroot
python3 "$root/branding/xfce/stage-discovered-menu.py" config/includes.chroot
python3 "$root/branding/xfce/stage-launchers.py" config/includes.chroot
bash "$root/branding/xfce/stage-theme.sh" config/includes.chroot
menu_configs=(config/includes.chroot/etc/skel/.config/xfce4/panel/whiskermenu-*.rc)
for menu_config in "${menu_configs[@]}"; do test -f "$menu_config"; done
cp "$root/profiles/$profile.list.chroot" config/package-lists/profile.list.chroot
# Build the native tools from the same checked-out source as the ISO.
bash "$root/packaging/build-tools.sh" 0.1.0~alpha11
mkdir -p config/packages.chroot
install -m 644 "$root/packages/fp360-tools_0.1.0~alpha11_all.deb" config/packages.chroot/
lb build 2>&1 | tee "$root/dist/build-$profile.log"
shopt -s nullglob
images=(*.iso)
[[ ${#images[@]} -eq 1 && -s "${images[0]}" ]] || { echo "ISO ausente o ambigua" >&2; exit 1; }
name="FP360-OS-$version-$profile-amd64"
# Inspect the actual live filesystem, not the potentially cleaned build chroot.
verify="$(mktemp -d "$work/verify.XXXXXXXX")"
xorriso -osirrox on -indev "${images[0]}" -extract /live/filesystem.squashfs "$verify/filesystem.squashfs"
unsquashfs -cat "$verify/filesystem.squashfs" var/lib/dpkg/status > "$verify/status"
dpkg-query --admindir="$verify" -W -f='${Status} ${Version}\n' fp360-tools | grep -Fx 'install ok installed 0.1.0~alpha11'
# Live autologin requires user-setup even when APT Recommends are disabled.
for pkg in user-setup live-config live-config-systemd lightdm xfce4-session; do
  dpkg-query --admindir="$verify" -W -f='${Status}\n' "$pkg" | grep -Fx 'install ok installed'
done
unsquashfs -cat "$verify/filesystem.squashfs" usr/share/fp360-tools/software-center.py > /dev/null
for asset in usr/share/backgrounds/fp360/fp360-corporate.svg etc/lightdm/lightdm-gtk-greeter.conf.d/60-fp360-brand.conf usr/share/fp360/branding/palette.json usr/share/fp360/branding/fp360.css; do
  unsquashfs -cat "$verify/filesystem.squashfs" "$asset" > /dev/null
done
unsquashfs -cat "$verify/filesystem.squashfs" usr/share/pixmaps/fp360-menu.svg > /dev/null
for menu_config in "${menu_configs[@]}"; do
  unsquashfs -cat "$verify/filesystem.squashfs" "${menu_config#config/includes.chroot/}" > /dev/null
done
for asset in etc/xdg/xfce4/xfconf/xfce-perchannel-xml/xsettings.xml etc/xdg/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml; do
  unsquashfs -cat "$verify/filesystem.squashfs" "$asset" > /dev/null
done
for id in 8 9 10; do
  unsquashfs -cat "$verify/filesystem.squashfs" "etc/skel/.config/xfce4/panel/launcher-$id/fp360-$id.desktop" > /dev/null
done
for asset in browser-status.py chrome-install-plan.py chrome-policy-plan.py browser-default.py; do
  unsquashfs -cat "$verify/filesystem.squashfs" "usr/share/fp360-tools/$asset" > /dev/null
done
rm -rf "$verify"
cp "${images[0]}" "$root/dist/$name.iso"
manifests=(*.packages)
if (( ${#manifests[@]} )); then cp "${manifests[0]}" "$root/dist/$name.packages"; fi
cd "$root/dist"
sha256sum "$name.iso" > "$name.sha256"
sha256sum -c "$name.sha256"
xorriso -indev "$name.iso" -report_el_torito plain > "$name.boot-report.txt" 2>&1
# Check that the ISO advertises both boot platforms; this is not a boot test.
grep -Eq "El Torito boot img.*BIOS" "$name.boot-report.txt"
grep -Eq "El Torito boot img.*UEFI" "$name.boot-report.txt"
echo "ISO generada: $root/dist/$name.iso (arranque e instalación pendientes de prueba)"
