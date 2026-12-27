#!/usr/bin/env python3
"""Check the Pi environment for the timer app. Prints one report to paste back.

Usage on the Pi:  python3 tools/pi_env_check.py
"""

import grp
import os
import platform
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ok_all = True


def line(name, ok, detail=""):
    global ok_all
    ok_all &= bool(ok)
    print(f"[{'OK ' if ok else 'ERR'}] {name:28s} {detail}")


print(f"host {platform.node()}  {platform.machine()}  {platform.platform()}")
line("python >= 3.11", sys.version_info >= (3, 11), sys.version.split()[0])

try:
    import tomllib  # noqa: F401
    line("tomllib", True)
except ImportError as exc:
    line("tomllib", False, str(exc))

try:
    from PyQt5.QtCore import PYQT_VERSION_STR, QT_VERSION_STR
    line("PyQt5", True, f"PyQt {PYQT_VERSION_STR}, Qt {QT_VERSION_STR}")
except ImportError as exc:
    line("PyQt5", False, f"{exc}  -> sudo apt install python3-pyqt5")

try:
    import gpiozero
    line("gpiozero", True, gpiozero.__version__ if hasattr(gpiozero, "__version__") else "")
except ImportError as exc:
    line("gpiozero", False, f"{exc}  -> sudo apt install python3-gpiozero")

try:
    import lgpio  # noqa: F401
    line("lgpio", True)
except ImportError as exc:
    line("lgpio", False, f"{exc}  -> sudo apt install python3-lgpio")

for tool, pkg in (("aplay", "alsa-utils"), ("cage", "cage")):
    path = shutil.which(tool)
    line(tool, path, path or f"-> sudo apt install {pkg}")

groups = {g.gr_name for g in grp.getgrall() if os.environ.get("USER", "") in g.gr_mem}
for g in ("gpio", "audio", "video", "input", "render"):
    line(f"group {g}", g in groups, "" if g in groups else f"-> sudo usermod -aG {g} $USER")

missing = [p for p in ("assets/audio/applause.wav", "assets/fonts/BarlowSemiCondensed-Bold.ttf",
                       "deploy/config.toml", "app/main.py") if not (ROOT / p).is_file()]
line("repo files", not missing, ", ".join(missing) or str(ROOT))

try:
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    sys.path.insert(0, str(ROOT / "app"))
    from PyQt5.QtWidgets import QApplication
    app = QApplication(sys.argv[:1])
    from zeitnehmung.ui import theme
    fams = theme.families()
    line("fonts", fams == ("Barlow Semi Condensed", "Barlow"), f"{fams}")
except Exception as exc:  # report, do not crash
    line("fonts", False, repr(exc))

print("RESULT:", "all OK" if ok_all else "see ERR lines")
