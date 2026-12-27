#!/bin/sh
# Debug wrapper for the Phase 2 test unit (zeitnehmung-dev@.service).
# Logs the session environment, runs cage and reports the exit code (add -D to cage for debug logs).
APP="$HOME/zeitnehmung"
echo "run-dev: user=$(id -un) groups=$(id -Gn)"
echo "run-dev: tty=$(tty) XDG_RUNTIME_DIR=${XDG_RUNTIME_DIR:-unset} XDG_SESSION_ID=${XDG_SESSION_ID:-unset} XDG_SEAT=${XDG_SEAT:-unset} XDG_VTNR=${XDG_VTNR:-unset}"
echo "run-dev: $(cage -v 2>&1)"
ls -l /dev/dri
cage -s -- python3 "$APP/app/main.py" --kiosk --config "$APP/deploy/config.toml" --data-dir "$APP/data"
rc=$?
echo "run-dev: cage exited with $rc"
exit $rc
