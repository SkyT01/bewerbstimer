import csv
from pathlib import Path

from zeitnehmung.debounce import PRESS, RELEASE, Debouncer

MS = 1_000_000
DATA = Path(__file__).parent / "data" / "edges_hand_short_2026-12-27.csv"


def accepted(deb, edges):
    return [t for t, kind in edges if deb.edge(t, kind)]


def test_clean_press_uses_first_edge():
    deb = Debouncer(500 * MS)
    assert accepted(deb, [(1000 * MS, PRESS), (1200 * MS, RELEASE)]) == [1000 * MS]


def test_bounce_on_press_and_release_is_ignored():
    deb = Debouncer(500 * MS)
    edges = [(0, PRESS), (1 * MS, RELEASE), (2 * MS, PRESS), (3 * MS, RELEASE), (4 * MS, PRESS),
             (150 * MS, RELEASE), (152 * MS, PRESS), (153 * MS, RELEASE)]
    assert accepted(deb, edges) == [0]


def test_long_hold_with_chatter_counts_once():
    deb = Debouncer(500 * MS)
    edges = [(0, PRESS)]
    t = 0
    for _ in range(20):           # 4 s of chatter, every HIGH gap < rearm
        t += 187 * MS
        edges += [(t, RELEASE), (t + 1 * MS, PRESS)]
    assert accepted(deb, edges) == [0]


def test_next_press_after_rearm():
    deb = Debouncer(500 * MS)
    edges = [(0, PRESS), (100 * MS, RELEASE), (600 * MS, PRESS)]
    assert accepted(deb, edges) == [0, 600 * MS]


def test_press_before_rearm_is_ignored():
    deb = Debouncer(500 * MS)
    edges = [(0, PRESS), (100 * MS, RELEASE), (599 * MS, PRESS), (700 * MS, RELEASE), (1300 * MS, PRESS)]
    assert accepted(deb, edges) == [0, 1300 * MS]


def _recorded():
    with open(DATA) as f:
        return [(round(float(r["t_s"]) * 1e9), r["edge"]) for r in csv.DictReader(f)]


def test_recorded_hand_test_250ms_finds_all_ten_presses():
    edges = _recorded()
    result = accepted(Debouncer(250 * MS), edges)
    assert len(result) == 10
    assert result[0] == edges[0][0]


def test_recorded_hand_test_500ms_merges_presses_closer_than_rearm():
    # Two presses followed HIGH gaps of 331 ms and 453 ms; with 500 ms they merge.
    assert len(accepted(Debouncer(500 * MS), _recorded())) == 8
