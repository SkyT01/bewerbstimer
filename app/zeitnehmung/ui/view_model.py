"""Plain data the main window renders. Built by the session from controller state."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from ..rating import Rating
from ..run_controller import Phase

__all__ = ["Phase", "Rating", "RunRow", "ScreenState", "format_time", "format_delta"]


@dataclass(frozen=True)
class RunRow:
    run_id: int
    duration_ms: int
    penalty: bool = False


@dataclass
class ScreenState:
    phase: Phase = Phase.IDLE
    display_ms: int = 0
    practice_no: int = 1
    runs: list = field(default_factory=list)      # list[RunRow], oldest first
    selected_run: Optional[int] = None
    best_ms: Optional[int] = None
    mean_ms: Optional[int] = None
    threshold_s: int = 40
    threshold_min_s: int = 15
    threshold_max_s: int = 60
    margin_s: int = 3
    sound_name: str = ""
    sound_icon: Optional[Path] = None
    sound_index: int = 0
    sound_count: int = 0
    start_sound_on: bool = True
    start_progress: float = 0.0                   # 0..1 while the start command plays
    last_rating: Optional[Rating] = None
    last_is_best: bool = False
    shown_run: Optional[int] = None               # run the result line describes
    next_run: int = 1                             # id the next valid run will get
    notice: str = ""                              # config or asset problem, shown as banner
    info: str = ""                                # short status, e.g. "Lauf abgebrochen"


def format_time(ms: Optional[int]) -> str:
    """Seconds,hundredths, truncated like V1.13 (38127 ms -> '38,12')."""
    if ms is None:
        return "–"
    return f"{ms // 1000},{(ms % 1000) // 10:02d}"


def format_delta(ms: int) -> str:
    """Signed difference with a typographic minus, e.g. '−1,88' or '+0,40'."""
    sign = "−" if ms < 0 else "+"
    return sign + format_time(abs(ms))
