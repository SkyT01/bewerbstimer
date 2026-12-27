"""USB export flow: mount the stick via the root helper, export, unmount.

The helper (deploy/zeitnehmung-usb, installed to /usr/local/sbin) is the only
part that runs as root; it is allowed for the kiosk user by a fixed sudoers
rule. Exit codes of "helper mount": 0 = mounted (prints the mount point),
2 = no usable stick, other = error. The app writes the files itself as the
kiosk user, then unmounts so the stick can be pulled right away.

run() blocks (a few seconds) and must be called from a worker thread.
"""

import logging
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional

from .export import export_all

log = logging.getLogger(__name__)
NO_STICK = 2
TIMEOUT_S = 30


@dataclass
class Result:
    ok: bool
    message: str   # German, short enough for the result line (about 50 chars)


def _helper(cmd: List[str], action: str) -> subprocess.CompletedProcess:
    return subprocess.run(cmd + [action], capture_output=True, text=True, timeout=TIMEOUT_S)


def run(data_dir: Path, sound_names: Dict[str, str], helper_cmd: Optional[List[str]] = None,
        export_dir: Optional[Path] = None) -> Result:
    """Export to export_dir if given (development), else to the USB stick via helper_cmd."""
    if export_dir is not None:
        return _export(data_dir, Path(export_dir), sound_names)
    try:
        mounted = _helper(helper_cmd, "mount")
    except (OSError, subprocess.TimeoutExpired) as exc:
        log.error("usb helper failed: %s", exc)
        return Result(False, "USB-Export nicht möglich (Helfer fehlt)")
    if mounted.returncode == NO_STICK:
        return Result(False, "Kein USB-Stick gefunden (FAT32/exFAT)")
    if mounted.returncode != 0:
        log.error("usb mount failed (%d): %s", mounted.returncode, mounted.stderr.strip())
        return Result(False, "USB-Stick konnte nicht geöffnet werden")
    result = _export(data_dir, Path(mounted.stdout.strip()), sound_names)
    try:
        unmounted = _helper(helper_cmd, "unmount")
        unmount_ok = unmounted.returncode == 0
        if not unmount_ok:
            log.error("usb unmount failed (%d): %s", unmounted.returncode, unmounted.stderr.strip())
    except (OSError, subprocess.TimeoutExpired) as exc:
        log.error("usb unmount failed: %s", exc)
        unmount_ok = False
    if not unmount_ok:
        return Result(False, "Stick nicht abziehen – Auswerfen fehlgeschlagen")
    return result


def _export(data_dir: Path, target: Path, sound_names: Dict[str, str]) -> Result:
    try:
        res = export_all(data_dir, target, sound_names)
    except OSError as exc:
        log.error("export to %s failed: %s", target, exc)
        return Result(False, "Export fehlgeschlagen (Stick voll oder defekt?)")
    log.info("exported %d practices to %s", res.practices, res.folder)
    if res.practices == 0:
        return Result(True, "Keine Übungen gespeichert – nichts exportiert")
    word = "Übung" if res.practices == 1 else "Übungen"
    return Result(True, f"{res.practices} {word} → {res.folder.name} – Stick abziehen")
