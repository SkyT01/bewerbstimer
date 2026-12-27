#!/bin/sh
# Phase 1 display check: show DRM connector status, supported modes and EDID
# summary, so we know whether the panel reports 1024x600 by itself or needs
# video=HDMI-A-1:1024x600@60 in cmdline.txt.

for c in /sys/class/drm/card*-*; do
    [ -f "$c/status" ] || continue
    echo "== $(basename "$c"): $(cat "$c/status")"
    if [ -s "$c/modes" ]; then
        echo "   modes:"
        sed 's/^/     /' "$c/modes"
    fi
    if [ -s "$c/edid" ]; then
        if command -v edid-decode >/dev/null 2>&1; then
            echo "   EDID:"
            edid-decode "$c/edid" | grep -E "Manufacturer|Model|Display Product Name|DTD|Preferred" | sed 's/^/     /'
        else
            echo "   EDID present ($(wc -c < "$c/edid") bytes), install edid-decode for details"
        fi
    fi
done

echo
echo "== kernel cmdline"
cat /proc/cmdline

for cfg in /boot/firmware/config.txt /boot/config.txt; do
    if [ -f "$cfg" ]; then
        echo
        echo "== display/audio lines in $cfg"
        grep -nE "^[[:space:]]*(dtoverlay=vc4|hdmi_|disable_overscan|dtparam=audio|max_framebuffers)" "$cfg"
        break
    fi
done
