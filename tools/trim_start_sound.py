#!/usr/bin/env python3
"""Trim the trailing silence/reverb of a start command WAV.

The timer starts at the end of the start command file, so the file must end
exactly when the command has been spoken completely. This tool finds the end
of the last audible sound and cuts the file there.

End of sound = end of the last 10 ms window whose RMS level is above
--threshold-db relative to the loudest window. A short linear fade-out is
applied to avoid a click. Leading audio is never changed.

Always listen to the result: the automatic cut point is a proposal.
"""

import argparse
import array
import math
import sys
import wave

WINDOW_S = 0.010


def find_end_frame(samples, channels, rate, threshold_db):
    """Return the frame index just after the last window above the threshold."""
    win = max(1, int(rate * WINDOW_S))
    frames = len(samples) // channels
    levels = []
    for start in range(0, frames, win):
        end = min(frames, start + win)
        acc = 0
        for i in range(start * channels, end * channels):
            acc += samples[i] * samples[i]
        levels.append((end, math.sqrt(acc / ((end - start) * channels))))
    ref = max(level for _, level in levels)
    if ref == 0:
        raise ValueError("file is silent")
    limit = ref * 10 ** (threshold_db / 20)
    return max(end for end, level in levels if level > limit)


def apply_fade_out(samples, channels, end_frame, fade_frames):
    first = max(0, end_frame - fade_frames)
    span = end_frame - first
    for f in range(first, end_frame):
        gain = (end_frame - f) / span
        for c in range(channels):
            i = f * channels + c
            samples[i] = int(samples[i] * gain)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("source", help="original WAV (16-bit PCM)")
    parser.add_argument("target", help="trimmed WAV to write")
    parser.add_argument("--threshold-db", type=float, default=-30.0,
                        help="level relative to the loudest window (default -30)")
    parser.add_argument("--fade-ms", type=float, default=10.0,
                        help="fade-out length before the cut (default 10)")
    parser.add_argument("--end-s", type=float,
                        help="manual cut position in seconds (overrides detection)")
    args = parser.parse_args()

    with wave.open(args.source, "rb") as w:
        params = w.getparams()
        if params.sampwidth != 2:
            sys.exit("only 16-bit PCM WAV is supported")
        samples = array.array("h", w.readframes(params.nframes))

    channels, rate = params.nchannels, params.framerate
    total = len(samples) // channels
    if args.end_s is not None:
        end_frame = min(total, int(round(args.end_s * rate)))
    else:
        end_frame = find_end_frame(samples, channels, rate, args.threshold_db)

    samples = samples[: end_frame * channels]
    apply_fade_out(samples, channels, end_frame, int(rate * args.fade_ms / 1000))

    with wave.open(args.target, "wb") as w:
        w.setnchannels(channels)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(samples.tobytes())

    print(f"{args.source}")
    print(f"  original: {total / rate:8.3f} s")
    print(f"  cut at:   {end_frame / rate:8.3f} s  (removed {(total - end_frame) / rate:.3f} s)")
    print(f"  written:  {args.target}")


if __name__ == "__main__":
    main()
