import pytest

from zeitnehmung.results import (EV_DELETE, EV_PENALTY_OFF, EV_PENALTY_ON, EV_RUN, Event,
                                 Practice, PracticeStore, StorageError, check_mount, load_practice, mount_fstype,
                                 next_practice_number, parse_events, replay)


def run(i, ms):
    return Event(EV_RUN, i, ms, "a.wav", 40)


def practice_of(*durations):
    p = Practice()
    for i, ms in enumerate(durations, start=1):
        p.apply(run(i, ms))
    return p


def test_best_excludes_penalty_mean_includes_it():
    p = practice_of(38_000, 36_000, 41_000)
    p.apply(Event(EV_PENALTY_ON, 2))
    assert p.best_ms() == 38_000
    assert p.mean_ms() == (38_000 + 36_000 + 41_000) // 3


def test_all_penalty_best_is_none_mean_shown():
    p = practice_of(38_000, 40_000)
    p.apply(Event(EV_PENALTY_ON, 1))
    p.apply(Event(EV_PENALTY_ON, 2))
    assert p.best_ms() is None
    assert p.mean_ms() == 39_000


def test_penalty_off_and_delete():
    p = practice_of(38_000, 36_000)
    p.apply(Event(EV_PENALTY_ON, 2))
    p.apply(Event(EV_PENALTY_OFF, 2))
    assert p.best_ms() == 36_000
    p.apply(Event(EV_DELETE, 2))
    assert [r.run_id for r in p.runs] == [1]
    assert p.best_ms() == 38_000


def test_ids_are_not_reused_after_delete():
    p = practice_of(38_000, 36_000)
    p.apply(Event(EV_DELETE, 2))
    assert p.next_id == 3


def test_empty_practice_stats():
    p = Practice()
    assert p.best_ms() is None and p.mean_ms() is None


def test_events_that_do_not_fit_are_rejected():
    p = practice_of(38_000)
    assert not p.apply(Event(EV_DELETE, 9))
    assert not p.apply(run(1, 30_000))      # duplicate id


def test_store_creates_file_only_on_first_event(tmp_path):
    store = PracticeStore.open_new(tmp_path)
    assert store.number == 1
    assert not store.path.exists()
    store.append(run(1, 38_127))
    assert store.path.name == "uebung_0001.csv"
    assert store.path.read_text().splitlines() == [
        "event,run_id,duration_ms,start_sound,threshold_s",
        "run,1,38127,a.wav,40",
    ]


def test_write_restart_and_replay(tmp_path):
    store = PracticeStore.open_new(tmp_path)
    for ev in (run(1, 38_127), run(2, 41_070), Event(EV_PENALTY_ON, 2), Event(EV_DELETE, 1)):
        store.append(ev)
    p = load_practice(store.path)
    assert [(r.run_id, r.duration_ms, r.penalty) for r in p.runs] == [(2, 41_070, True)]
    assert PracticeStore.open_new(tmp_path).number == 2     # restart = new practice (E20)


def test_practice_number_ignores_gaps_and_other_files(tmp_path):
    for name in ("uebung_0001.csv", "uebung_0007.csv", "notes.txt", "uebung_x.csv"):
        (tmp_path / name).write_text("")
    assert next_practice_number(tmp_path) == 8


def test_missing_data_dir_is_created(tmp_path):
    store = PracticeStore.open_new(tmp_path / "data" / "zeitnehmung")
    assert store.number == 1
    store.append(run(1, 38_000))
    assert store.path.exists()


def test_torn_last_line_is_skipped():
    text = "event,run_id,duration_ms,start_sound,threshold_s\nrun,1,38127,a.wav,40\nrun,2,41"
    p = replay(parse_events(text))
    assert [r.run_id for r in p.runs] == [1]


def test_garbage_lines_are_skipped():
    text = "run,1,38127,a.wav,40\nhello\nfoo,1,,,\nrun,x,1,a,40\nrun,2,40000,none,40\n"
    assert [e.run_id for e in parse_events(text)] == [1, 2]


def test_storage_error_when_path_is_not_writable(tmp_path):
    blocker = tmp_path / "file"
    blocker.write_text("not a directory")
    store = PracticeStore(blocker, 1)
    with pytest.raises(StorageError):
        store.append(run(1, 38_000))


MOUNTS_OK = """\
/dev/mmcblk0p2 /media/root-ro ext4 ro,relatime 0 0
overlayroot / overlay rw,relatime,lowerdir=/media/root-ro 0 0
/dev/mmcblk0p3 /data ext4 rw,noatime 0 0
"""

# Seen on the case 2026-12-27: overlayroot with recurse=1 also overlays /data.
MOUNTS_DATA_OVERLAY = """\
/dev/mmcblk0p2 /media/root-ro ext4 ro,relatime 0 0
overlayroot / overlay rw,relatime,lowerdir=/media/root-ro 0 0
/dev/mmcblk0p3 /media/root-ro/data ext4 ro,noatime 0 0
/media/root-ro/data /data overlay rw,relatime,lowerdir=/media/root-ro/data 0 0
"""

MOUNTS_NO_DATA = """\
/dev/mmcblk0p2 / ext4 rw,relatime 0 0
"""


def mounts(tmp_path, text):
    f = tmp_path / "mounts"
    f.write_text(text)
    return str(f)


def test_mount_fstype_reads_the_last_entry(tmp_path):
    f = mounts(tmp_path, MOUNTS_DATA_OVERLAY)
    assert mount_fstype("/data", f) == "overlay"
    assert mount_fstype("/", f) == "overlay"
    assert mount_fstype("/nothing", f) is None


def test_mount_fstype_missing_file(tmp_path):
    assert mount_fstype("/data", str(tmp_path / "missing")) is None


def test_check_mount_disabled_when_not_configured():
    assert check_mount("", fstype_of=lambda p: None) is None


def test_check_mount_ok_on_real_partition(tmp_path):
    f = mounts(tmp_path, MOUNTS_OK)
    assert check_mount("/data", fstype_of=lambda p: mount_fstype(p, f)) is None


def test_check_mount_warns_when_partition_missing(tmp_path):
    f = mounts(tmp_path, MOUNTS_NO_DATA)
    msg = check_mount("/data", fstype_of=lambda p: mount_fstype(p, f))
    assert msg == "Datenpartition fehlt – Zeiten werden nicht dauerhaft gespeichert"


def test_check_mount_warns_when_data_is_an_overlay(tmp_path):
    f = mounts(tmp_path, MOUNTS_DATA_OVERLAY)
    msg = check_mount("/data", fstype_of=lambda p: mount_fstype(p, f))
    assert msg == "Datenpartition nur im Arbeitsspeicher – Zeiten werden nicht dauerhaft gespeichert"


def test_check_mount_warns_on_tmpfs():
    assert check_mount("/data", fstype_of=lambda p: "tmpfs") is not None
