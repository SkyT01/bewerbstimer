"""Sound interface and WAV helpers. The player implementation is chosen in main."""

import logging
import shutil
import subprocess
import wave
from pathlib import Path
from typing import Optional

from .rating import Rating

log = logging.getLogger(__name__)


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

    def reap(self) -> None:
        pass


class ProcessPlayer(SoundPort):
    """Plays WAVs with aplay (Linux/ALSA) or afplay (macOS) as a child process.

    Same tool as the Phase 1 latency measurement (O4), so audio_latency_ms
    measured there applies unchanged. Playback never blocks the UI.
    """

    def __init__(self, device: str, start_files: list, feedback_files: dict):
        self.device = device
        self.start_files = [Path(p) for p in start_files]
        self.feedback_files = {k: Path(v) for k, v in feedback_files.items()}
        self.tool = shutil.which("aplay") or shutil.which("afplay")
        self._start_proc: Optional[subprocess.Popen] = None
        self._feedback_proc: Optional[subprocess.Popen] = None

    def problems(self) -> list:
        """Notices for the UI banner (German)."""
        notes = []
        if self.tool is None:
            notes.append("Kein Audio-Programm (aplay) gefunden – ohne Ton")
        missing = [p.name for p in self.feedback_files.values() if not p.is_file()]
        if missing:
            notes.append("Ton fehlt: " + ", ".join(missing))
        return notes

    def _command(self, path: Path) -> list:
        if Path(self.tool).name == "aplay":
            return [self.tool, "-q", "-D", self.device, str(path)]
        return [self.tool, str(path)]

    def _spawn(self, path: Path) -> Optional[subprocess.Popen]:
        if self.tool is None or not path.is_file():
            return None
        try:
            return subprocess.Popen(self._command(path), stdin=subprocess.DEVNULL,
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except OSError as exc:
            log.error("cannot play %s: %s", path, exc)
            return None

    @staticmethod
    def _kill(proc: Optional[subprocess.Popen]) -> None:
        if proc is not None and proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=0.5)
            except subprocess.TimeoutExpired:
                proc.kill()

    def play_start(self, index: int) -> None:
        self._kill(self._feedback_proc)    # a new run silences the last feedback
        self._kill(self._start_proc)
        if 0 <= index < len(self.start_files):
            self._start_proc = self._spawn(self.start_files[index])

    def stop_start(self) -> None:
        self._kill(self._start_proc)
        self._start_proc = None

    def play_feedback(self, rating: Rating) -> None:
        path = self.feedback_files.get(rating)
        if path is not None:
            self._kill(self._feedback_proc)
            self._feedback_proc = self._spawn(path)

    def reap(self) -> None:
        """Collect finished playback processes so no zombies remain."""
        for attr in ("_start_proc", "_feedback_proc"):
            proc = getattr(self, attr)
            if proc is not None and proc.poll() is not None:
                setattr(self, attr, None)

    def close(self) -> None:
        self._kill(self._start_proc)
        self._kill(self._feedback_proc)
