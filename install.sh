#!/bin/sh
# Install the Bangladesh GRUB theme.
#   sudo ./install.sh                     # install, keep current resolution
#   sudo ./install.sh -r 2560x1440        # also set GRUB_GFXMODE
#   sudo ./install.sh -t 10               # also set the menu timeout (seconds)
set -eu

THEME=bangladesh
SRC="$(dirname "$(readlink -f "$0")")/theme/$THEME"
CFG=/etc/default/grub
RES=""; TIMEOUT=""

usage() { sed -n '2,5p' "$0" | sed 's/^# \{0,1\}//'; exit "${1:-0}"; }
while [ $# -gt 0 ]; do
  case "$1" in
    -r|--resolution) RES="${2:?missing WxH}"; shift 2 ;;
    -t|--timeout)    TIMEOUT="${2:?missing seconds}"; shift 2 ;;
    -h|--help)       usage 0 ;;
    *) echo "unknown option: $1" >&2; usage 1 ;;
  esac
done

[ "$(id -u)" = 0 ] || exec sudo "$0" "$@"
[ -d "$SRC" ] || { echo "theme files not found in $SRC" >&2; exit 1; }
[ -f "$CFG" ] || { echo "$CFG not found — is GRUB installed?" >&2; exit 1; }

# GRUB directory differs between distro families
if   [ -d /boot/grub2 ] && command -v grub2-mkconfig >/dev/null; then GRUBDIR=/boot/grub2
elif [ -d /boot/grub ]; then GRUBDIR=/boot/grub
else echo "could not find /boot/grub or /boot/grub2" >&2; exit 1; fi
DEST="$GRUBDIR/themes/$THEME"

echo ">> installing theme to $DEST"
rm -rf "$DEST"; mkdir -p "$DEST"; cp -r "$SRC"/. "$DEST"/

cp "$CFG" "$CFG.bak-$(date +%Y%m%d-%H%M%S)"
setopt() {  # replace KEY (even if commented out) or append it
  if grep -qE "^#?[[:space:]]*$1=" "$CFG"; then
    sed -i -E "s|^#?[[:space:]]*$1=.*|$1=$2|" "$CFG"
  else
    echo "$1=$2" >> "$CFG"
  fi
}
setopt GRUB_THEME "\"$DEST/theme.txt\""
# a console-only terminal hides the theme
sed -i -E 's|^(GRUB_TERMINAL(_OUTPUT)?=.*console.*)|#\1  # disabled by bangladesh-grub-theme|' "$CFG"
grep -qE '^GRUB_TIMEOUT_STYLE=hidden' "$CFG" && setopt GRUB_TIMEOUT_STYLE menu
[ -n "$RES" ] && setopt GRUB_GFXMODE "$RES,auto"
grep -qE '^GRUB_GFXMODE=' "$CFG" || setopt GRUB_GFXMODE auto
[ -n "$TIMEOUT" ] && setopt GRUB_TIMEOUT "$TIMEOUT"

echo ">> regenerating grub.cfg"
if   command -v update-grub    >/dev/null; then update-grub
elif command -v grub-mkconfig  >/dev/null; then grub-mkconfig  -o "$GRUBDIR/grub.cfg"
elif command -v grub2-mkconfig >/dev/null; then grub2-mkconfig -o "$GRUBDIR/grub.cfg"
else echo "no grub-mkconfig found; regenerate grub.cfg yourself" >&2; exit 1; fi

echo
echo "Done. Reboot to see the theme."
grep -E '^GRUB_(THEME|GFXMODE|TIMEOUT)' "$CFG"
