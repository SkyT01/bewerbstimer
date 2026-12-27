#!/usr/bin/env python3
"""Phase 1 buzzer check.

Logs every raw edge of the start buzzer input (default BCM 24, physical pin 18,
pull-up, active LOW) with a monotonic timestamp. No debounce is applied, so
contact bounce becomes visible. Press Ctrl+C to stop and print a summary.

Use --mock on a machine without GPIO to simulate a few bouncy presses.
"""

import argparse
import csv
import statistics
import threading
import time

PRESS = "press"
RELEASE = "release"


def group_edges(edges, bounce_ns):
    """Group raw edges into physical transitions.

    An edge closer than bounce_ns to the previous edge belongs to the same
    transition (contact bounce). Returns a list of groups, each a list of
    (t_ns, kind) tuples.
    """
    groups = []
    last_t = None
    for t_ns, kind in edges:
        if last_t is None or t_ns - last_t > bounce_ns:
            groups.append([])
        groups[-1].append((t_ns, kind))
        last_t = t_ns
    return groups


def analyze(edges, bounce_ns):
    """Summarize raw edges: presses, bounce spans and press durations."""
    groups = group_edges(edges, bounce_ns)
    bouncy = [g for g in groups if len(g) > 1]
    spans_ms = [(g[-1][0] - g[0][0]) / 1e6 for g in bouncy]

    # A transition's direction is given by its final, settled edge.
    durations_ms = []
    press_start = None
    for g in groups:
        settled = g[-1][1]
        if settled == PRESS and press_start is None:
            press_start = g[0][0]
        elif settled == RELEASE and press_start is not None:
            durations_ms.append((g[0][0] - press_start) / 1e6)
            press_start = None

    return {
        "raw_edges": len(edges),
        "transitions": len(groups),
        "presses": sum(1 for g in groups if g[-1][1] == PRESS),
        "bouncy_transitions": len(bouncy),
        "max_bounce_span_ms": max(spans_ms) if spans_ms else 0.0,
        "press_durations_ms": durations_ms,
    }


def print_summary(stats, bounce_ms):
    print()
    print("=== Summary ===")
    print(f"raw edges:            {stats['raw_edges']}")
    print(f"transitions:          {stats['transitions']} (edges within {bounce_ms} ms merged)")
    print(f"presses:              {stats['presses']}")
    print(f"bouncy transitions:   {stats['bouncy_transitions']}")
    print(f"max bounce span:      {stats['max_bounce_span_ms']:.3f} ms")
    d = stats["press_durations_ms"]
    if d:
        print(
            "press duration [ms]:  "
            f"min {min(d):.1f}  median {statistics.median(d):.1f}  max {max(d):.1f}"
        )
    print("Hint: the app debounce must exceed the max bounce span and stay below")
    print("the shortest press duration. V1.13 used a 1000 ms lockout.")


def simulate(pin, stop):
    """Drive a mock pin with bouncy presses (active LOW)."""
    time.sleep(0.2)
    for hold_s in (0.15, 0.4, 0.08):
        for _ in range(3):
            pin.drive_low()
            time.sleep(0.002)
            pin.drive_high()
            time.sleep(0.001)
        pin.drive_low()
        time.sleep(hold_s)
        pin.drive_high()
        time.sleep(0.003)
        pin.drive_low()
        time.sleep(0.001)
        pin.drive_high()
        time.sleep(0.5)
    stop.set()


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--pin", type=int, default=24, help="BCM pin number (default 24)")
    parser.add_argument(
        "--bounce-ms", type=float, default=50.0,
        help="edges closer than this are counted as bounce (default 50)",
    )
    parser.add_argument("--csv", help="write all raw edges to this CSV file")
    parser.add_argument("--mock", action="store_true", help="simulate presses without GPIO")
    args = parser.parse_args()

    from gpiozero import Button, Device

    if args.mock:
        from gpiozero.pins.mock import MockFactory
        Device.pin_factory = MockFactory()

    edges = []
    lock = threading.Lock()
    t0 = time.monotonic_ns()
    bounce_ns = int(args.bounce_ms * 1e6)

    def on_edge(kind):
        t_ns = time.monotonic_ns()
        with lock:
            prev = edges[-1] if edges else None
            edges.append((t_ns, kind))
            n = len(edges)
        line = f"#{n:4d} {kind:7s} t={(t_ns - t0) / 1e9:10.6f} s"
        if prev is not None:
            gap_ms = (t_ns - prev[0]) / 1e6
            line += f"  gap={gap_ms:9.3f} ms"
            if kind == RELEASE and prev[1] == PRESS:
                line += f"  held={gap_ms:.1f} ms"
            if t_ns - prev[0] <= bounce_ns:
                line += "  BOUNCE?"
        print(line, flush=True)

    button = Button(args.pin, pull_up=True, bounce_time=None)
    button.when_pressed = lambda: on_edge(PRESS)
    button.when_released = lambda: on_edge(RELEASE)

    print(f"Listening on BCM {args.pin} (pull-up, active LOW, no debounce).")
    print(f"Initial state: {'PRESSED' if button.is_pressed else 'released'}")
    print("Press the buzzer several times: short taps, long holds. Ctrl+C to stop.")

    stop = threading.Event()
    if args.mock:
        threading.Thread(
            target=simulate, args=(Device.pin_factory.pin(args.pin), stop), daemon=True
        ).start()

    try:
        while not stop.wait(0.5):
            pass
    except KeyboardInterrupt:
        pass
    finally:
        button.close()

    with lock:
        recorded = list(edges)

    if args.csv:
        with open(args.csv, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["t_s", "edge"])
            for t_ns, kind in recorded:
                writer.writerow([f"{(t_ns - t0) / 1e9:.6f}", kind])
        print(f"Edges written to {args.csv}")

    print_summary(analyze(recorded, bounce_ns), args.bounce_ms)


if __name__ == "__main__":
    main()
