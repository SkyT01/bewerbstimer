"""Practice results: in-memory event log, statistics and CSV persistence.

Every change is appended as one CSV line (flush + fsync); existing lines are
never rewritten. The state of a practice is the replay of its events.
"""

import csv
import io
import logging
import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable, List, Optional

log = logging.getLogger(__name__)

HEADER = ["event", "run_id", "duration_ms", "start_sound", "threshold_s"]
EV_RUN = "run"
EV_PENALTY_ON = "penalty_on"
EV_PENALTY_OFF = "penalty_off"
EV_DELETE = "delete"
NO_SOUND = "none"
FILE_RE = re.compile(r"^uebung_(\d+)\.csv$")


class StorageError(Exception):
    """Writing the practice file failed (SD card full, read-only, ...)."""


@dataclass
class Run:
    run_id: int
    duration_ms: int
    start_sound: str
    threshold_s: int
    penalty: bool = False


@dataclass
class Event:
    kind: str
    run_id: int
    duration_ms: Optional[int] = None
    start_sound: str = ""
    threshold_s: Optional[int] = None

    def to_row(self) -> list:
        return [self.kind, self.run_id,
                "" if self.duration_ms is None else self.duration_ms,
                self.start_sound,
                "" if self.threshold_s is None else self.threshold_s]


@dataclass
class Practice:
    """Runs of one practice. Deleted runs are removed; ids are never reused."""

    runs: List[Run] = field(default_factory=list)
    last_id: int = 0

    def apply(self, ev: Event) -> bool:
        """Apply one event; returns False if it does not fit the current state."""
        if ev.kind == EV_RUN:
            if ev.duration_ms is None or ev.run_id <= self.last_id:
                return False
            self.runs.append(Run(ev.run_id, ev.duration_ms, ev.start_sound, ev.threshold_s or 0))
            self.last_id = ev.run_id
            return True
        run = self.get(ev.run_id)
        if run is None:
            return False
        if ev.kind == EV_PENALTY_ON:
            run.penalty = True
        elif ev.kind == EV_PENALTY_OFF:
            run.penalty = False
        elif ev.kind == EV_DELETE:
            self.runs.remove(run)
        else:
            return False
        return True

    def get(self, run_id: int) -> Optional[Run]:
        return next((r for r in self.runs if r.run_id == run_id), None)

    @property
    def next_id(self) -> int:
        return self.last_id + 1

    def best_ms(self) -> Optional[int]:
        """Fastest run without penalty (E17); None if there is none."""
        clean = [r.duration_ms for r in self.runs if not r.penalty]
        return min(clean) if clean else None

    def mean_ms(self) -> Optional[int]:
        """Mean of all runs including penalty runs (E17), truncated to ms."""
        if not self.runs:
            return None
        return sum(r.duration_ms for r in self.runs) // len(self.runs)


def parse_events(text: str) -> List[Event]:
    """Parse CSV text; malformed lines (e.g. a torn last line) are skipped."""
    events = []
    reader = csv.reader(io.StringIO(text))
    for lineno, row in enumerate(reader, start=1):
        if lineno == 1 and row == HEADER:
            continue
        try:
            if len(row) != len(HEADER):
                raise ValueError(f"expected {len(HEADER)} fields")
            kind, run_id, dur, sound, thr = row
            if kind not in (EV_RUN, EV_PENALTY_ON, EV_PENALTY_OFF, EV_DELETE):
                raise ValueError(f"unknown event {kind!r}")
            events.append(Event(kind, int(run_id), int(dur) if dur else None, sound,
                                int(thr) if thr else None))
        except ValueError as exc:
            log.warning("skipping line %d: %s", lineno, exc)
    return events


def replay(events: Iterable[Event]) -> Practice:
    practice = Practice()
    for ev in events:
        if not practice.apply(ev):
            log.warning("ignoring event that does not fit: %s", ev)
    return practice


def load_practice(path: Path) -> Practice:
    return replay(parse_events(path.read_text(encoding="utf-8", errors="replace")))


def next_practice_number(data_dir: Path) -> int:
    """Highest existing uebung_N.csv + 1; gaps do not matter (E20)."""
    numbers = [int(m.group(1)) for p in data_dir.glob("uebung_*.csv") if (m := FILE_RE.match(p.name))]
    return max(numbers, default=0) + 1


VOLATILE_FS = ("overlay", "tmpfs", "ramfs")


def mount_fstype(mount_point: str, mounts_file: str = "/proc/self/mounts") -> Optional[str]:
    """File system type mounted at mount_point (last entry wins), None if not mounted."""
    target = os.path.realpath(mount_point)
    fstype = None
    try:
        with open(mounts_file, encoding="utf-8") as f:
            for line in f:
                parts = line.split()
                if len(parts) >= 3 and parts[1].replace("\\040", " ") == target:
                    fstype = parts[2]
    except OSError:
        return None
    return fstype


def check_mount(mount_point: str, fstype_of=mount_fstype) -> Optional[str]:
    """German notice if the data partition is configured but not usable (O18).

    Without it the times land on the root file system, which is a RAM overlay
    once the system is read-only. An overlay or tmpfs mounted at the data
    mount point is just as volatile (overlayroot with recurse=1 does that).
    """
    if not mount_point:
        return None
    fstype = fstype_of(mount_point)
    if fstype is None:
        log.error("%s is not a mount point: data partition missing", mount_point)
        return "Datenpartition fehlt – Zeiten werden nicht dauerhaft gespeichert"
    if fstype in VOLATILE_FS:
        log.error("%s is mounted as %s: times are kept in RAM only", mount_point, fstype)
        return "Datenpartition nur im Arbeitsspeicher – Zeiten werden nicht dauerhaft gespeichert"
    return None


class PracticeStore:
    """Append-only CSV file for one practice. The file appears with the first event."""

    def __init__(self, data_dir: Path, number: int):
        self.data_dir = Path(data_dir)
        self.number = number
        self.path = self.data_dir / f"uebung_{number:04d}.csv"

    @classmethod
    def open_new(cls, data_dir: Path) -> "PracticeStore":
        data_dir = Path(data_dir)
        return cls(data_dir, next_practice_number(data_dir) if data_dir.is_dir() else 1)

    def append(self, ev: Event) -> None:
        try:
            self.data_dir.mkdir(parents=True, exist_ok=True)
            is_new = not self.path.exists()
            with open(self.path, "a", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                if is_new:
                    writer.writerow(HEADER)
                writer.writerow(ev.to_row())
                f.flush()
                os.fsync(f.fileno())
            if is_new:
                _fsync_dir(self.data_dir)
        except OSError as exc:
            raise StorageError(f"{self.path}: {exc}") from exc


def _fsync_dir(path: Path) -> None:
    """Make a newly created file's directory entry durable (power loss)."""
    try:
        fd = os.open(path, os.O_RDONLY)
    except OSError:
        return
    try:
        os.fsync(fd)
    except OSError:
        pass
    finally:
        os.close(fd)
