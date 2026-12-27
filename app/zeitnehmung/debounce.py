"""Buzzer debounce. Pure logic, fed with timestamped raw edges.

Rule (docs/architektur.md, section 2): the first falling edge (press) is the
timestamp. After that every edge is ignored until the line has been HIGH
(released) without interruption for rearm_ns. A fixed lockout would let a long
or chattering press count twice.
"""

import threading

PRESS = "press"
RELEASE = "release"


class Debouncer:
    def __init__(self, rearm_ns: int):
        self.rearm_ns = rearm_ns
        # Time the line went HIGH; None while it is LOW. Start as "HIGH long ago".
        self._high_since = -(1 << 62)
        self._lock = threading.Lock()  # GPIO callbacks may come from another thread

    def edge(self, t_ns: int, kind: str) -> bool:
        """Feed one raw edge; returns True if it is an accepted press."""
        with self._lock:
            if kind == RELEASE:
                if self._high_since is None:
                    self._high_since = t_ns
                return False
            accepted = self._high_since is not None and t_ns - self._high_since >= self.rearm_ns
            self._high_since = None
            return accepted
