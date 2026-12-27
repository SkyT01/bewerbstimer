#!/bin/sh
# Phase 1 input check: list USB devices and every input event node with the
# udev properties that matter for disabling the touch panel (vendor/product
# ID, device name, touchscreen/mouse classification, LIBINPUT_IGNORE_DEVICE).

echo "== USB devices"
lsusb

for dev in /dev/input/event*; do
    [ -e "$dev" ] || continue
    name=$(cat "/sys/class/input/$(basename "$dev")/device/name" 2>/dev/null)
    echo
    echo "== $dev: $name"
    udevadm info --query=property --name="$dev" \
        | grep -E "^(ID_VENDOR_ID|ID_MODEL_ID|ID_BUS|ID_INPUT_TOUCHSCREEN|ID_INPUT_MOUSE|ID_INPUT_KEYBOARD|ID_INPUT_TABLET|LIBINPUT_IGNORE_DEVICE)=" \
        | sed 's/^/   /'
done

echo
echo "Touch panel = node with ID_INPUT_TOUCHSCREEN=1 (some cheap panels report"
echo "ID_INPUT_MOUSE=1 instead; unplug the real mouse and re-run to tell them apart)."
echo "Then: ./touch_disable.sh id <VENDOR_ID> <MODEL_ID>   (or: name \"<device name>\")"
