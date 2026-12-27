import subprocess
import sys
from pathlib import Path

from zeitnehmung.sound import ProcessPlayer, wav_duration_ns

AUDIO = Path(__file__).resolve().parents[1] / "assets" / "audio"


def test_wav_duration_of_trimmed_start_command():
    ns = wav_duration_ns(AUDIO / "4.3.038_AID_FLA_Bronze_Silber_Start_Aktiv_Staffel_synchron.wav")
    assert abs(ns - 8_850_000_000) < 1_000_000


def test_wav_duration_unreadable(tmp_path):
    bad = tmp_path / "x.wav"
    bad.write_bytes(b"not a wav")
    assert wav_duration_ns(bad) is None
    assert wav_duration_ns(tmp_path / "missing.wav") is None


def test_reap_collects_finished_processes():
    player = ProcessPlayer("default", [], {})
    proc = subprocess.Popen([sys.executable, "-c", "pass"])
    proc.wait()
    player._feedback_proc = proc
    player.reap()
    assert player._feedback_proc is None
