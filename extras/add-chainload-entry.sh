#!/bin/sh
# Add a GRUB menu entry that chainloads another OS's EFI boot manager —
# e.g. an Omarchy/Arch install with an encrypted root that os-prober can't see.
#
#   sudo extras/add-chainload-entry.sh --name Omarchy --class omarchy
#   sudo extras/add-chainload-entry.sh --name Omarchy --uuid B1BD-7166 \
#        --efi /EFI/systemd/systemd-bootx64.efi
#
# Without --uuid, every FAT partition is searched for --efi
# (default /EFI/systemd/systemd-bootx64.efi). --class picks the theme icon.
set -eu
NAME=""; CLASS=""; UUID=""; EFI=/EFI/systemd/systemd-bootx64.efi
usage() { sed -n '2,10p' "$0" | sed 's/^# \{0,1\}//'; exit "${1:-0}"; }
while [ $# -gt 0 ]; do
  case "$1" in
    -n|--name)  NAME="$2"; shift 2 ;;
    -c|--class) CLASS="$2"; shift 2 ;;
    -u|--uuid)  UUID="$2"; shift 2 ;;
    -e|--efi)   EFI="$2"; shift 2 ;;
    -h|--help)  usage 0 ;;
    *) echo "unknown option: $1" >&2; usage 1 ;;
  esac
done
[ -n "$NAME" ] || usage 1
[ "$(id -u)" = 0 ] || exec sudo "$0" "$@"
[ -n "$CLASS" ] || CLASS=$(printf %s "$NAME" | tr 'A-Z ' 'a-z-')

if [ -z "$UUID" ]; then
  MNT=$(mktemp -d)
  CUR_ESP=$(findmnt -no SOURCE /boot/efi 2>/dev/null || true)
  for dev in $(lsblk -rpno NAME,FSTYPE | awk '$2=="vfat"{print $1}'); do
    [ "$dev" = "$CUR_ESP" ] && continue
    if mount -o ro "$dev" "$MNT" 2>/dev/null; then
      [ -f "$MNT$EFI" ] && UUID=$(blkid -s UUID -o value "$dev")
      umount "$MNT"
    fi
    [ -n "$UUID" ] && break
  done
  rmdir "$MNT"
  [ -n "$UUID" ] || { echo "no other EFI partition contains $EFI; pass --uuid" >&2; exit 1; }
  echo ">> found $EFI on partition UUID $UUID"
fi

SLUG=$(printf %s "$NAME" | tr 'A-Z ' 'a-z_' | tr -cd 'a-z0-9_')
OUT="/etc/grub.d/45_$SLUG"
cat > "$OUT" <<ENTRY
#!/bin/sh
exec tail -n +3 \$0
menuentry "$NAME" --class $CLASS --class gnu-linux --class os {
	insmod part_gpt
	insmod fat
	insmod chain
	search --no-floppy --fs-uuid --set=root $UUID
	chainloader $EFI
}
ENTRY
chmod 755 "$OUT"
echo ">> wrote $OUT"
if   command -v update-grub    >/dev/null; then update-grub
elif command -v grub-mkconfig  >/dev/null; then grub-mkconfig  -o /boot/grub/grub.cfg
else grub2-mkconfig -o /boot/grub2/grub.cfg; fi
