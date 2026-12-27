#!/bin/sh
# Read-only system partition (overlay in RAM) on or off. /data stays writable.
#
#   sudo ./deploy/overlay.sh status
#   sudo ./deploy/overlay.sh off     then: sudo reboot  -> system writable (updates, config)
#   sudo ./deploy/overlay.sh on      then: sudo reboot  -> system read-only again
#
# Use this instead of raspi-config: raspi-config writes "overlayroot=tmpfs",
# which also puts /data into RAM (overlayroot default recurse=1, O19), and its
# "off" does not recognise our variant. This script sets
# "overlayroot=tmpfs:recurse=0" in cmdline.txt (the kernel command line
# overrides /etc/overlayroot.conf) and the boot partition ro/rw in /etc/fstab.
# Docs: docs/installation.md, section 7; docs/wartung.md, "Updates".

set -eu

CMDLINE=/boot/firmware/cmdline.txt
PARAM="overlayroot=tmpfs:recurse=0"
LOWER=/media/root-ro     # the real system partition while the overlay is active

say() { echo "overlay: $*"; }
die() { echo "overlay: ERROR: $*" >&2; exit 1; }

active_now() { [ "$(findmnt -no FSTYPE /)" = overlay ]; }
configured() { grep -qE '(^| )overlayroot=' "$CMDLINE"; }

boot_rw() {
    if findmnt -no OPTIONS /boot/firmware | grep -qE '(^|,)ro(,|$)'; then
        mount -o remount,rw /boot/firmware
    fi
}

# Edit /etc/fstab on the real system partition (not only in the RAM overlay).
edit_fstab() {
    expr=$1
    if active_now; then
        mount -o remount,rw "$LOWER"
        sed -i -E "$expr" "$LOWER/etc/fstab"
        sync
        mount -o remount,ro "$LOWER" || say "note: $LOWER stays writable until the reboot"
    else
        sed -i -E "$expr" /etc/fstab
    fi
}

status() {
    if active_now; then say "now:       ON (system read-only, changes are lost at reboot)"
    else                say "now:       OFF (system writable)"; fi
    if configured; then say "next boot: $(grep -oE 'overlayroot=[^ ]*' "$CMDLINE")"
    else                say "next boot: OFF"; fi
    say "/data:     $(findmnt -no SOURCE,FSTYPE,OPTIONS /data || echo 'NOT MOUNTED')"
    say "/boot:     $(findmnt -no OPTIONS /boot/firmware | cut -d, -f1)"
}

[ "$(id -u)" -eq 0 ] || die "run with sudo"

case "${1:-status}" in
    status)
        status
        ;;
    on)
        dpkg-query -W -f='${Status}' overlayroot 2>/dev/null | grep -q "install ok installed" \
            || die "package overlayroot missing: with the overlay off run: sudo apt install overlayroot"
        boot_rw
        sed -i -E -e 's/(^| )overlayroot=[^ ]*//g' -e 's/^ +//' -e "1 s/^/$PARAM /" "$CMDLINE"
        edit_fstab '/[[:space:]]\/boot\/firmware[[:space:]]/ s/defaults(,ro)?/defaults,ro/'
        sync
        say "ON after reboot: $(head -c 60 "$CMDLINE")..."
        say "now: sudo reboot"
        ;;
    off)
        boot_rw
        sed -i -E -e 's/(^| )overlayroot=[^ ]*//g' -e 's/^ +//' "$CMDLINE"
        edit_fstab '/[[:space:]]\/boot\/firmware[[:space:]]/ s/defaults,ro/defaults/'
        sync
        say "OFF after reboot. Remember: sudo ./deploy/overlay.sh on  when done."
        say "now: sudo reboot"
        ;;
    *)
        die "usage: $0 status|on|off"
        ;;
esac
