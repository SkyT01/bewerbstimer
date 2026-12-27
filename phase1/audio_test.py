#!/usr/bin/env python3
"""Phase 1 audio check.

Plays WAV files through ALSA (aplay) and compares the wall-clock playback time
with the duration from the WAV header. The difference is the playback
overhead (process start, buffering, drain). The new app computes the timer
start from the WAV duration, so this overhead tells how far the real end of
the sound can drift from the computed start.

Use --dry-run to only print the WAV header info (works without aplay).
"""

import argparse
import statistics
import subprocess
import sys
import time
import wave
from pathlib import Path


def wav_info(path):
    """Return (channels, rate_hz, bits, duration_s) or raise wave.Error."""
    with wave.open(str(path), "rb") as w:
        frames = w.getnframes()
        rate = w.getframerate()
        return w.getnchannels(), rate, w.getsampwidth() * 8, frames / rate


def collect(paths):
    files = []
    for p in map(Path, paths):
        if p.is_dir():
            files.extend(sorted(p.glob("*.wav")))
        else:
            files.append(p)
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("paths", nargs="+", help="WAV files or directories with WAV files")
    parser.add_argument("--device", default="default", help="ALSA device for aplay -D")
    parser.add_argument("--repeat", type=int, default=1, help="plays per file (default 1)")
    parser.add_argument("--dry-run", action="store_true", help="only print WAV header info")
    args = parser.parse_args()

    files = collect(args.paths)
    if not files:
        sys.exit("No WAV files found.")

    print(f"{'file':60s} {'ch':>2s} {'rate':>6s} {'bit':>3s} {'dur[s]':>7s} {'overhead[ms]':>22s}")
    worst_ms = 0.0
    for f in files:
        try:
            ch, rate, bits, dur = wav_info(f)
        except (wave.Error, EOFError) as e:
            print(f"{f.name:60s} not a plain PCM WAV: {e}")
            continue
        line = f"{f.name:60s} {ch:2d} {rate:6d} {bits:3d} {dur:7.3f}"
        if args.dry_run:
            print(line)
            continue
        overheads = []
        for _ in range(args.repeat):
            t0 = time.monotonic()
            result = subprocess.run(["aplay", "-q", "-D", args.device, str(f)])
            wall = time.monotonic() - t0
            if result.returncode != 0:
                print(f"{line}  aplay failed (exit {result.returncode})")
                break
            overheads.append((wall - dur) * 1000)
        if overheads:
            worst_ms = max(worst_ms, max(overheads))
            line += f"  min {min(overheads):6.1f} med {statistics.median(overheads):6.1f} max {max(overheads):6.1f}"
            print(line, flush=True)

    if not args.dry_run:
        print(f"\nWorst overhead: {worst_ms:.1f} ms")
        print("Also judge by ear: volume, distortion, clicks at start/end.")


if __name__ == "__main__":
    main()
