#!/bin/sh
# Phase 1: make libinput ignore the touch panel, keep the USB mouse working.
#
# Usage:
#   ./touch_disable.sh id VVVV PPPP [--install]     match USB vendor/product ID
#   ./touch_disable.sh name "Device Name" [--install] match input device name
#
# Without --install the rule is only printed. With --install it is written to
# /etc/udev/rules.d/99-ignore-touchscreen.rules (sudo) and udev is reloaded.
# Use "name" if the touch controller shares its USB ID with a needed device.
# Do not blacklist usbhid: the mouse needs it.

set -eu

RULE_FILE=/etc/udev/rules.d/99-ignore-touchscreen.rules

usage() {
    sed -n '4,6p' "$0" | sed 's/^# //'
    exit 1
}

[ $# -ge 2 ] || usage
mode=$1
install=no

case "$mode" in
    id)
        [ $# -ge 3 ] || usage
        vid=$(echo "$2" | tr 'A-F' 'a-f')
        pid=$(echo "$3" | tr 'A-F' 'a-f')
        echo "$vid$pid" | grep -qE '^[0-9a-f]{8}$' || { echo "IDs must be 4 hex digits each"; exit 1; }
        match="ATTRS{idVendor}==\"$vid\", ATTRS{idProduct}==\"$pid\""
        [ "${4:-}" = "--install" ] && install=yes
        # Warn if a node with this ID is classified as mouse but not touchscreen.
        for dev in /dev/input/event*; do
            [ -e "$dev" ] || continue
            props=$(udevadm info --query=property --name="$dev")
            echo "$props" | grep -q "^ID_VENDOR_ID=$vid$" || continue
            echo "$props" | grep -q "^ID_MODEL_ID=$pid$" || continue
            if echo "$props" | grep -q "^ID_INPUT_MOUSE=1$" && ! echo "$props" | grep -q "^ID_INPUT_TOUCHSCREEN=1$"; then
                echo "WARNING: $dev with ID $vid:$pid is classified as mouse, not touchscreen."
                echo "         Make sure this is the touch panel and not the real mouse."
            fi
        done
        ;;
    name)
        match="ATTRS{name}==\"$2\""
        [ "${3:-}" = "--install" ] && install=yes
        ;;
    *)
        usage
        ;;
esac

rule="ACTION==\"add|change\", SUBSYSTEM==\"input\", KERNEL==\"event*\", $match, ENV{LIBINPUT_IGNORE_DEVICE}=\"1\""

echo "Rule:"
echo "  $rule"

if [ "$install" = yes ]; then
    echo "# Ignore the unreliable touch panel (mouse-only operation)." | sudo tee "$RULE_FILE" >/dev/null
    echo "$rule" | sudo tee -a "$RULE_FILE" >/dev/null
    sudo udevadm control --reload
    sudo udevadm trigger --subsystem-match=input --action=change
    echo "Written to $RULE_FILE. Re-run ./touch_check.sh: the touch node should show"
    echo "LIBINPUT_IGNORE_DEVICE=1. Reboot, then verify touches do nothing and the mouse works."
else
    echo "Dry run. Append --install to write $RULE_FILE."
fi
