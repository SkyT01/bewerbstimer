import csv

from zeitnehmung.export import (ENCODING, RAW_DIR, ROOT_DIR, SUMMARY, export_all,
                                next_export_dir, practice_files, seconds)

LOG_1 = (
    "event,run_id,duration_ms,start_sound,threshold_s\n"
    "run,1,38470,lflb.wav,40\n"
    "run,2,41999,none,40\n"
    "run,3,36005,lflb.wav,40\n"
    "penalty_on,3,,,\n"
    "run,4,39000,unknown.wav,38\n"
    "delete,4,,,\n"
)
LOG_2 = (
    "event,run_id,duration_ms,start_sound,threshold_s\n"
    "run,1,45000,lflb.wav,40\n"
    "run,2,4"            # torn last line after a power loss
)
NAMES = {"lflb.wav": "Angriffsbefehl LFLB"}


def read_table(path):
    with open(path, newline="", encoding=ENCODING) as f:
        return list(csv.reader(f, delimiter=";"))


def make_data(tmp_path):
    data = tmp_path / "data"
    data.mkdir()
    (data / "uebung_0001.csv").write_text(LOG_1)
    (data / "uebung_0010.csv").write_text(LOG_2)
    (data / "notes.txt").write_text("ignored")
    return data


def test_seconds_truncates_like_the_display():
    assert seconds(38479) == "38,47"
    assert seconds(5) == "0,00"
    assert seconds(123450) == "123,45"
    assert seconds(None) == ""


def test_practice_files_sorted_numerically(tmp_path):
    data = make_data(tmp_path)
    (data / "uebung_0002.csv").write_text("")
    assert [p.name for p in practice_files(data)] == [
        "uebung_0001.csv", "uebung_0002.csv", "uebung_0010.csv"]


def test_next_export_dir_counts_up(tmp_path):
    root = tmp_path / ROOT_DIR
    assert next_export_dir(root).name == "export_001"
    (root / "export_001").mkdir(parents=True)
    (root / "export_007").mkdir()
    (root / "export_x").mkdir()
    assert next_export_dir(root).name == "export_008"


def test_export_writes_readable_tables_raw_logs_and_summary(tmp_path):
    data = make_data(tmp_path)
    stick = tmp_path / "stick"
    stick.mkdir()
    res = export_all(data, stick, NAMES)

    assert res.practices == 2
    assert res.folder == stick / ROOT_DIR / "export_001"
    assert (res.folder / RAW_DIR / "uebung_0001.csv").read_text() == LOG_1
    assert not (res.folder / "notes.txt").exists()

    assert read_table(res.folder / "uebung_0001.csv") == [
        ["Lauf", "Zeit (s)", "Fehler", "Startbefehl", "Zielzeit (s)"],
        ["1", "38,47", "", "Angriffsbefehl LFLB", "40"],
        ["2", "41,99", "", "ohne Startbefehl", "40"],
        ["3", "36,00", "ja", "Angriffsbefehl LFLB", "40"],
    ]
    assert read_table(res.folder / SUMMARY) == [
        ["Übung", "Läufe", "davon mit Fehler", "Bestzeit ohne Fehler (s)", "Mittelwert (s)"],
        ["1", "3", "1", "38,47", "38,82"],
        ["10", "1", "0", "45,00", "45,00"],
    ]


def test_excel_format_bom_and_crlf(tmp_path):
    data = make_data(tmp_path)
    res = export_all(data, tmp_path, NAMES)
    raw = (res.folder / SUMMARY).read_bytes()
    assert raw.startswith(b"\xef\xbb\xbf")
    assert b"\r\n" in raw


def test_second_export_does_not_overwrite(tmp_path):
    data = make_data(tmp_path)
    first = export_all(data, tmp_path, NAMES).folder
    second = export_all(data, tmp_path, NAMES).folder
    assert first.name == "export_001"
    assert second.name == "export_002"
    assert (first / SUMMARY).exists()


def test_export_without_practices(tmp_path):
    data = tmp_path / "empty"
    data.mkdir()
    res = export_all(data, tmp_path, NAMES)
    assert res.practices == 0
    assert len(read_table(res.folder / SUMMARY)) == 1
