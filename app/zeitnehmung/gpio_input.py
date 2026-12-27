"""Buzzer input via gpiozero. Qt-free; delivers accepted presses to a callback.

The timestamp is taken in the gpiozero callback thread, as close to the edge
as possible; debouncing runs there too. The callback must be thread-safe
(main.py forwards it through a queued Qt signal).
"""

import logging
import time
from typing import Callable, Optional

from .debounce import PRESS, RELEASE, Debouncer

log = logging.getLogger(__name__)


class BuzzerInput:
    def __init__(self, bcm: int, rearm_ms: int, on_press: Callable[[int], None]):
        self.bcm = bcm
        self.on_press = on_press
        self.debouncer = Debouncer(rearm_ms * 1_000_000)
        self._button = None

    def open(self) -> Optional[str]:
        """Start listening. Returns a German notice if GPIO is not available."""
        try:
            from gpiozero import Button
            button = Button(self.bcm, pull_up=True, bounce_time=None)
        except Exception as exc:  # no GPIO chip, missing lgpio, not a Pi, ...
            log.warning("buzzer unavailable: %s", exc)
            return "Buzzer nicht verfügbar – Start mit Maus oder Leertaste"
        button.when_pressed = lambda: self._edge(PRESS)
        button.when_released = lambda: self._edge(RELEASE)
        self._button = button
        log.info("buzzer on BCM %d", self.bcm)
        return None

    def _edge(self, kind: str) -> None:
        t_ns = time.monotonic_ns()
        if self.debouncer.edge(t_ns, kind):
            self.on_press(t_ns)

    def close(self) -> None:
        if self._button is not None:
            self._button.close()
            self._button = None
