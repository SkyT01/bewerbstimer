"""USB export: readable tables plus raw event logs (docs/architektur.md, section 7).

Layout on the stick (a new folder per export, nothing is overwritten):

    zeitnehmung/export_003/
        uebersicht.csv            one line per practice
        uebung_0001.csv           readable runs of practice 1
        rohdaten/uebung_0001.csv  raw event log, copied unchanged

The readable files use the German Excel format: ';' separator, decimal comma,
UTF-8 with BOM, CRLF line ends. Mounting the stick is not done here, see
usb_export.py.
"""

import csv
import re
import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional

from .results import FILE_RE, NO_SOUND, Practice, load_practice

ROOT_DIR = "zeitnehmung"
RAW_DIR = "rohdaten"
SUMMARY = "uebersicht.csv"
EXPORT_RE = re.compile(r"^export_(\d+)$")
ENCODING = "utf-8-sig"   # BOM: Excel then shows umlauts correctly


@dataclass
class ExportResult:
    folder: Path
    practices: int


def seconds(ms: Optional[int]) -> str:
    """38470 -> '38,47' (truncated like the display); None -> ''."""
    if ms is None:
        return ""
    return f"{ms // 1000},{(ms % 1000) // 10:02d}"


def practice_files(data_dir: Path) -> List[Path]:
    """uebung_N.csv files sorted by number."""
    found = [(int(m.group(1)), p) for p in Path(data_dir).glob("uebung_*.csv")
             if p.is_file() and (m := FILE_RE.match(p.name))]
    return [p for _, p in sorted(found)]


def next_export_dir(root: Path) -> Path:
    numbers = [int(m.group(1)) for p in root.glob("export_*") if (m := EXPORT_RE.match(p.name))]
    return root / f"export_{max(numbers, default=0) + 1:03d}"


def _writer(f):
    return csv.writer(f, delimiter=";", lineterminator="\r\n")


def write_practice_table(path: Path, practice: Practice, sound_names: Dict[str, str]) -> None:
    with open(path, "w", newline="", encoding=ENCODING) as f:
        w = _writer(f)
        w.writerow(["Lauf", "Zeit (s)", "Fehler", "Startbefehl", "Zielzeit (s)"])
        for r in practice.runs:
            if r.start_sound == NO_SOUND:
                sound = "ohne Startbefehl"
            else:
                sound = sound_names.get(r.start_sound, r.start_sound)
            w.writerow([r.run_id, seconds(r.duration_ms), "ja" if r.penalty else "",
                        sound, r.threshold_s or ""])


def summary_row(number: int, practice: Practice) -> list:
    penalties = sum(1 for r in practice.runs if r.penalty)
    return [number, len(practice.runs), penalties,
            seconds(practice.best_ms()), seconds(practice.mean_ms())]


def export_all(data_dir: Path, target: Path, sound_names: Dict[str, str]) -> ExportResult:
    """Write all practices from data_dir into a new export folder below target.

    Raises OSError if the target cannot be written (stick full, removed, ...).
    """
    files = practice_files(data_dir)
    folder = next_export_dir(Path(target) / ROOT_DIR)
    (folder / RAW_DIR).mkdir(parents=True)
    rows = []
    for path in files:
        number = int(FILE_RE.match(path.name).group(1))
        shutil.copyfile(path, folder / RAW_DIR / path.name)
        practice = load_practice(path)
        write_practice_table(folder / path.name, practice, sound_names)
        rows.append(summary_row(number, practice))
    with open(folder / SUMMARY, "w", newline="", encoding=ENCODING) as f:
        w = _writer(f)
        w.writerow(["Übung", "Läufe", "davon mit Fehler", "Bestzeit ohne Fehler (s)", "Mittelwert (s)"])
        w.writerows(rows)
    return ExportResult(folder, len(files))
