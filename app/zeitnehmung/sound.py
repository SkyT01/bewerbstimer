"""Sound interface and WAV helpers. The player implementation is chosen in main."""

import wave
from pathlib import Path
from typing import Optional

from .rating import Rating


def wav_duration_ns(path: Path) -> Optional[int]:
    """Length of a PCM WAV file in ns, None if it cannot be read."""
    try:
        with wave.open(str(path), "rb") as w:
            rate = w.getframerate()
            return w.getnframes() * 1_000_000_000 // rate if rate else None
    except (OSError, EOFError, wave.Error):
        return None


class SoundPort:
    """What the session needs from audio. Default implementation is silent."""

    def play_start(self, index: int) -> None:
        pass

    def stop_start(self) -> None:
        pass

    def play_feedback(self, rating: Rating) -> None:
        pass
