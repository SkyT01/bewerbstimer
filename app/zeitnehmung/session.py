"""Session: wires controller, results, rating and sound. Qt-free.

The UI calls the input methods with monotonic timestamps and renders
screen_state(); GPIO and keyboard both end up in toggle().
"""

import logging
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional

from .config import Config
from .rating import Rating, rate
from .results import (EV_DELETE, EV_PENALTY_OFF, EV_PENALTY_ON, EV_RUN, NO_SOUND, Event,
                      Practice, PracticeStore, StorageError)
from .run_controller import Kind, Outcome, RunController
from .sound import SoundPort, wav_duration_ns
from .ui.view_model import RunRow, ScreenState

log = logging.getLogger(__name__)


@dataclass
class _Sound:
    name: str
    wav: str
    icon: Optional[Path]
    duration_ns: int


class Session:
    def __init__(self, cfg: Config, store: PracticeStore, sound: SoundPort = None,
                 notices: List[str] = None):
        self.cfg = cfg
        self.store = store
        self.sound = sound or SoundPort()
        self.notices: List[str] = list(notices or [])
        self.controller = RunController(cfg.timing.min_valid_s * 1000)
        self.practice = Practice()
        self.threshold_s = cfg.rating.threshold_default_s
        self.sounds = self._check_sounds()
        self.sound_index = 0
        self.start_sound_on = bool(self.sounds)
        self.selected_run: Optional[int] = None
        self.last_rating: Optional[Rating] = None
        self.last_is_best = False
        self.shown_run: Optional[int] = None   # run the result line refers to
        self.display_ms = 0                    # big time while not running
        self.info = ""

    def _check_sounds(self) -> list:
        """Keep only readable start commands; report the others (section 5)."""
        ok = []
        for s in self.cfg.start_sounds:
            dur = wav_duration_ns(self.cfg.audio_dir / s.wav)
            if dur is None:
                self.notices.append(f"Startbefehl fehlt oder unlesbar: {s.wav}")
                continue
            icon = self.cfg.img_dir / s.icon if s.icon else None
            ok.append(_Sound(s.name, s.wav, icon if icon and icon.is_file() else None, dur))
        if not ok:
            self.notices.append("Kein Startbefehl verfügbar – Start ohne Startton")
        return ok

    # --- run inputs ---------------------------------------------------------

    def _sound_ns(self) -> Optional[int]:
        if not (self.start_sound_on and self.sounds):
            return None
        return self.sounds[self.sound_index].duration_ns + self.cfg.timing.audio_latency_ms * 1_000_000

    def toggle(self, t_ns: int) -> Outcome:
        """Buzzer and space bar."""
        return self._handle(self.controller.toggle(t_ns, self._sound_ns()))

    def start(self, t_ns: int) -> Outcome:
        return self._handle(self.controller.start(t_ns, self._sound_ns()))

    def stop(self, t_ns: int) -> Outcome:
        return self._handle(self.controller.stop(t_ns))

    def tick(self, t_ns: int) -> Outcome:
        return self._handle(self.controller.tick(t_ns))

    def _handle(self, out: Outcome) -> Outcome:
        if out.kind in (Kind.SOUND_STARTED, Kind.RUNNING):
            if out.kind == Kind.SOUND_STARTED:
                self.sound.play_start(self.sound_index)
            self.info = ""
            self.last_rating = None
            self.shown_run = None
        elif out.kind == Kind.CANCELLED:
            self.sound.stop_start()
            self.info = "Lauf abgebrochen"
            self.display_ms = 0
        elif out.kind == Kind.DISCARDED:
            self.info = f"Lauf unter {self.cfg.timing.min_valid_s} s verworfen"
            self.display_ms = out.duration_ms
        elif out.kind == Kind.FINISHED:
            self._record(out.duration_ms)
            self.display_ms = out.duration_ms
        return out

    def _record(self, duration_ms: int) -> None:
        best_before = self.practice.best_ms()
        run_id = self.practice.next_id
        sound = self.sounds[self.sound_index].wav if self._sound_ns() is not None else NO_SOUND
        ev = Event(EV_RUN, run_id, duration_ms, sound, self.threshold_s)
        self.practice.apply(ev)
        self._persist(ev)
        self.last_rating = rate(duration_ms, self.threshold_s, self.cfg.rating.margin_s,
                                self.practice.mean_ms())
        self.last_is_best = best_before is None or duration_ms < best_before
        self.shown_run = run_id
        self.selected_run = run_id   # penalties are almost always entered right after the run
        self.sound.play_feedback(self.last_rating)

    def _persist(self, ev: Event) -> None:
        try:
            self.store.append(ev)
        except StorageError as exc:
            log.error("storage failed: %s", exc)
            msg = "Speichern fehlgeschlagen – Zeiten nur im Speicher"
            if msg not in self.notices:
                self.notices.append(msg)

    # --- list and settings --------------------------------------------------

    def select_run(self, run_id: int) -> None:
        """One run is always selected while there are runs; unknown ids are ignored."""
        if self.practice.get(run_id) is not None:
            self.selected_run = run_id

    def toggle_penalty(self, run_id: int) -> None:
        run = self.practice.get(run_id)
        if run is None or self.controller.busy:
            return
        ev = Event(EV_PENALTY_OFF if run.penalty else EV_PENALTY_ON, run_id)
        self.practice.apply(ev)
        self._persist(ev)

    def delete(self, run_id: int) -> None:
        if self.practice.get(run_id) is None or self.controller.busy:
            return
        ev = Event(EV_DELETE, run_id)
        self.practice.apply(ev)
        self._persist(ev)
        if self.selected_run == run_id:
            self.selected_run = self.practice.runs[-1].run_id if self.practice.runs else None
        if self.shown_run == run_id:
            self.shown_run = None
            self.last_rating = None
            self.display_ms = 0

    def set_threshold(self, seconds: int) -> None:
        r = self.cfg.rating
        if not self.controller.busy:
            self.threshold_s = max(r.threshold_min_s, min(r.threshold_max_s, seconds))

    def next_sound(self) -> None:
        if self.sounds and not self.controller.busy:
            self.sound_index = (self.sound_index + 1) % len(self.sounds)

    def set_start_sound(self, on: bool) -> None:
        if not self.controller.busy:
            self.start_sound_on = on and bool(self.sounds)

    # --- display ------------------------------------------------------------

    def screen_state(self, t_ns: int) -> ScreenState:
        c = self.controller
        shown = self.practice.get(self.shown_run) if self.shown_run else None
        display = c.elapsed_ms(t_ns) if c.busy else self.display_ms
        snd = self.sounds[self.sound_index] if self.sounds else None
        r = self.cfg.rating
        return ScreenState(
            phase=c.phase,
            display_ms=display,
            practice_no=self.store.number,
            runs=[RunRow(x.run_id, x.duration_ms, x.penalty) for x in self.practice.runs],
            selected_run=self.selected_run,
            best_ms=self.practice.best_ms(),
            mean_ms=self.practice.mean_ms(),
            threshold_s=self.threshold_s,
            threshold_min_s=r.threshold_min_s,
            threshold_max_s=r.threshold_max_s,
            margin_s=r.margin_s,
            sound_name=snd.name if snd else "Kein Startbefehl",
            sound_icon=snd.icon if snd else None,
            sound_index=self.sound_index,
            sound_count=len(self.sounds),
            start_sound_on=self.start_sound_on,
            start_progress=c.start_progress(t_ns),
            last_rating=self.last_rating if shown else None,
            last_is_best=self.last_is_best,
            shown_run=self.shown_run if shown else None,
            next_run=self.practice.next_id,
            notice="  ·  ".join(self.notices),
            info=self.info,
        )
