#!/bin/sh
# Remove the Bangladesh GRUB theme and restore the default look.
set -eu
[ "$(id -u)" = 0 ] || exec sudo "$0" "$@"
CFG=/etc/default/grub
for d in /boot/grub /boot/grub2; do rm -rf "$d/themes/bangladesh"; done
cp "$CFG" "$CFG.bak-$(date +%Y%m%d-%H%M%S)"
sed -i -E '/^GRUB_THEME=.*bangladesh/d' "$CFG"
sed -i -E 's|^#(GRUB_TERMINAL(_OUTPUT)?=.*)  # disabled by bangladesh-grub-theme$|\1|' "$CFG"
if   command -v update-grub    >/dev/null; then update-grub
elif command -v grub-mkconfig  >/dev/null; then grub-mkconfig  -o /boot/grub/grub.cfg
else grub2-mkconfig -o /boot/grub2/grub.cfg; fi
echo "Theme removed."
