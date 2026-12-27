#!/bin/sh
# Install or update the Zeitnehmung kiosk on the Raspberry Pi.
#
#   sudo ./deploy/install.sh                    install / update, keep /etc config
#   sudo ./deploy/install.sh --replace-config   also replace the config with the
#                                               template (old one -> config.toml.bak)
#
# Safe to run again: every step checks what is already there. Does not need
# network access (packages are only checked, see docs/installation.md).
# Steps: packages, user, app in /opt, config in /etc, data dir, USB helper,
# touch rule, systemd service. Docs: docs/installation.md, section 5.

set -eu

REPO=$(cd "$(dirname "$0")/.." && pwd)
PREFIX=/opt/zeitnehmung
ETC=/etc/zeitnehmung
DATA=/data/zeitnehmung
KIOSK_USER=timer
KIOSK_GROUPS="gpio audio video input render"
PACKAGES="python3 python3-pyqt5 python3-gpiozero python3-lgpio alsa-utils cage"
TOUCH_RULE=/etc/udev/rules.d/99-ignore-touchscreen.rules
UNIT=zeitnehmung.service

say() { echo "install: $*"; }
die() { echo "install: ERROR: $*" >&2; exit 1; }

replace_config=no
for arg in "$@"; do
    case "$arg" in
        --replace-config) replace_config=yes ;;
        *) die "unknown option $arg (see the header of $0)" ;;
    esac
done

[ "$(id -u)" -eq 0 ] || die "run with sudo"
[ -f "$REPO/app/main.py" ] || die "$REPO does not look like the zeitnehmung repository"

# --- 1. packages (checked only) ---------------------------------------------
missing=""
for p in $PACKAGES; do
    status=$(dpkg-query -W -f='${Status}' "$p" 2>/dev/null || true)
    [ "$status" = "install ok installed" ] || missing="$missing $p"
done
[ -z "$missing" ] || die "missing packages:$missing -> sudo apt install$missing"
say "packages OK"

# --- 2. kiosk user -------------------------------------------------------------
# A regular (non-system) user, like the account the Phase 2 test ran with, so
# logind gives the session the seat; no login shell, no password.
if ! id "$KIOSK_USER" >/dev/null 2>&1; then
    useradd --create-home --shell /usr/sbin/nologin --comment "Zeitnehmung kiosk" "$KIOSK_USER"
    say "user $KIOSK_USER created"
fi
for g in $KIOSK_GROUPS; do
    if getent group "$g" >/dev/null; then
        usermod -aG "$g" "$KIOSK_USER"
    else
        say "WARNING: group $g does not exist"
    fi
done
say "user $KIOSK_USER: $(id -Gn "$KIOSK_USER")"

# --- 3. app to /opt (staged, previous version kept as .old) --------------------
stage="$PREFIX.new"
rm -rf "$stage"
mkdir -p "$stage"
cp -R "$REPO/app" "$REPO/assets" "$stage/"
rm -rf "$stage/assets/audio/original"
find "$stage" -name __pycache__ -type d -prune -exec rm -rf {} +
find "$stage" -name .DS_Store -type f -delete
version=$(PYTHONDONTWRITEBYTECODE=1 python3 -c 'import sys; sys.path.insert(0, sys.argv[1]); import zeitnehmung; print(zeitnehmung.__version__)' "$stage/app")
commit=$(git -c safe.directory="$REPO" -C "$REPO" rev-parse --short HEAD 2>/dev/null || echo "no-git")
echo "$version $commit installed $(date '+%Y-%m-%d %H:%M')" > "$stage/VERSION"
python3 -m compileall -q -d "$PREFIX/app" "$stage/app" >/dev/null
chown -R root:root "$stage"
chmod -R u+rwX,go+rX,go-w "$stage"

was_active=no
systemctl is-active --quiet "$UNIT" && was_active=yes
rm -rf "$PREFIX.old"
[ -d "$PREFIX" ] && mv "$PREFIX" "$PREFIX.old"
mv "$stage" "$PREFIX"
say "app $(cat "$PREFIX/VERSION") -> $PREFIX"

# --- 4. config in /etc (local changes are kept) --------------------------------
mkdir -p "$ETC"
template="$REPO/deploy/config.toml"
if [ ! -f "$ETC/config.toml" ]; then
    install -m 0644 "$template" "$ETC/config.toml"
    say "config installed: $ETC/config.toml"
elif cmp -s "$template" "$ETC/config.toml"; then
    rm -f "$ETC/config.toml.new"
    say "config unchanged"
elif [ "$replace_config" = yes ]; then
    cp -p "$ETC/config.toml" "$ETC/config.toml.bak"
    install -m 0644 "$template" "$ETC/config.toml"
    rm -f "$ETC/config.toml.new"
    say "config replaced, previous one: $ETC/config.toml.bak"
else
    install -m 0644 "$template" "$ETC/config.toml.new"
    say "NOTE: $ETC/config.toml differs from the template and was kept."
    say "      Template: $ETC/config.toml.new  (diff $ETC/config.toml $ETC/config.toml.new)"
    say "      Take over the template: sudo $0 --replace-config"
fi

# --- 5. data directory ---------------------------------------------------------
install -d -m 0755 "$(dirname "$DATA")"
install -d -m 0755 -o "$KIOSK_USER" -g "$KIOSK_USER" "$DATA"
chown -R "$KIOSK_USER:$KIOSK_USER" "$DATA"
say "data: $DATA ($(find "$DATA" -name 'uebung_*.csv' | wc -l) practices)"

# --- 6. USB export helper ------------------------------------------------------
install -m 0755 -o root -g root "$REPO/deploy/zeitnehmung-usb" /usr/local/sbin/zeitnehmung-usb
# Files with a dot are ignored by sudo, so the check happens before the rename.
install -m 0440 -o root -g root "$REPO/deploy/sudoers" /etc/sudoers.d/zeitnehmung.check
visudo -cqf /etc/sudoers.d/zeitnehmung.check || { rm -f /etc/sudoers.d/zeitnehmung.check; die "sudoers rule invalid"; }
mv /etc/sudoers.d/zeitnehmung.check /etc/sudoers.d/zeitnehmung
say "USB helper and sudoers rule installed"

# --- 7. touch panel ignored (O5, from phase1/touch_disable.sh) ----------------
if [ ! -f "$TOUCH_RULE" ]; then
    {
        echo "# Ignore the unreliable touch panel (mouse-only operation)."
        echo 'ACTION=="add|change", SUBSYSTEM=="input", KERNEL=="event*", ATTRS{idVendor}=="0eef", ATTRS{idProduct}=="0005", ENV{LIBINPUT_IGNORE_DEVICE}="1"'
    } > "$TOUCH_RULE"
    udevadm control --reload
    udevadm trigger --subsystem-match=input --action=change
    say "touch rule installed: $TOUCH_RULE"
else
    say "touch rule present"
fi

# --- 8. systemd ----------------------------------------------------------------
install -m 0644 "$REPO/deploy/$UNIT" "/etc/systemd/system/$UNIT"
install -m 0644 "$REPO/deploy/zeitnehmung-dev@.service" /etc/systemd/system/zeitnehmung-dev@.service
systemctl daemon-reload
systemctl disable --quiet getty@tty1.service
systemctl enable --quiet "$UNIT"
say "service enabled (starts at boot, text console on tty1 disabled)"

if [ "$was_active" = yes ]; then
    systemctl restart "$UNIT"
    say "service restarted with the new version"
else
    say "start now:  sudo systemctl start $UNIT   (or reboot)"
fi
say "done"
