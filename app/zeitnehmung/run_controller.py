"""Run state machine (docs/architektur.md, section 2). Pure logic, time is passed in.

The controller decides; it does not play sounds or store results. Each input
returns an Outcome that the session acts on.
"""

from dataclasses import dataclass
from enum import Enum
from typing import Optional


class Phase(Enum):
    IDLE = "idle"
    START_SOUND = "start_sound"
    RUNNING = "running"
    FINISHED = "finished"   # resting state after a run; behaves like IDLE for input


class Kind(Enum):
    IGNORED = "ignored"
    SOUND_STARTED = "sound_started"   # play the start command now
    RUNNING = "running"               # clock started (start sound off, or sound ended)
    CANCELLED = "cancelled"           # stop the start command, nothing recorded
    FINISHED = "finished"             # valid run, duration_ms set
    DISCARDED = "discarded"           # shorter than min_valid, duration_ms set


@dataclass(frozen=True)
class Outcome:
    kind: Kind
    duration_ms: Optional[int] = None


IGNORED = Outcome(Kind.IGNORED)


class RunController:
    def __init__(self, min_valid_ms: int):
        self.min_valid_ms = min_valid_ms
        self.phase = Phase.IDLE
        self.t_press_ns = 0
        self.t_start_ns = 0
        self.last_duration_ms: Optional[int] = None

    @property
    def busy(self) -> bool:
        return self.phase in (Phase.START_SOUND, Phase.RUNNING)

    # --- inputs -------------------------------------------------------------

    def toggle(self, t_ns: int, sound_ns: Optional[int]) -> Outcome:
        """Buzzer or space bar: start when resting, otherwise stop/cancel.

        sound_ns: start command length incl. output latency, None = start sound off (E16).
        """
        return self.stop(t_ns) if self.busy else self.start(t_ns, sound_ns)

    def start(self, t_ns: int, sound_ns: Optional[int]) -> Outcome:
        """START button: only from a resting state."""
        if self.busy:
            return IGNORED
        self.t_press_ns = t_ns
        if sound_ns is None:
            self.t_start_ns = t_ns
            self.phase = Phase.RUNNING
            return Outcome(Kind.RUNNING)
        self.t_start_ns = t_ns + sound_ns
        self.phase = Phase.START_SOUND
        return Outcome(Kind.SOUND_STARTED)

    def stop(self, t_ns: int) -> Outcome:
        """STOP button: cancels during the start command (E6), stops a running clock."""
        if self.phase == Phase.START_SOUND and t_ns < self.t_start_ns:
            self.phase = Phase.IDLE
            return Outcome(Kind.CANCELLED)
        if not self.busy:
            return IGNORED
        # A press after t_start counts as a stop even if tick() has not run yet.
        duration_ms = (t_ns - self.t_start_ns) // 1_000_000
        self.last_duration_ms = duration_ms
        if duration_ms < self.min_valid_ms:
            self.phase = Phase.IDLE
            return Outcome(Kind.DISCARDED, duration_ms)
        self.phase = Phase.FINISHED
        return Outcome(Kind.FINISHED, duration_ms)

    def tick(self, t_ns: int) -> Outcome:
        """Called by the display timer; moves START_SOUND to RUNNING at t_start."""
        if self.phase == Phase.START_SOUND and t_ns >= self.t_start_ns:
            self.phase = Phase.RUNNING
            return Outcome(Kind.RUNNING)
        return IGNORED

    # --- display ------------------------------------------------------------

    def elapsed_ms(self, t_ns: int) -> int:
        if self.phase == Phase.RUNNING:
            return max(0, (t_ns - self.t_start_ns) // 1_000_000)
        return 0

    def start_progress(self, t_ns: int) -> float:
        if self.phase != Phase.START_SOUND:
            return 0.0
        total = self.t_start_ns - self.t_press_ns
        return 1.0 if total <= 0 else min(1.0, (t_ns - self.t_press_ns) / total)
