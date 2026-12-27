"""usb_export.run with a fake helper script instead of sudo + mount."""

import stat

from zeitnehmung import usb_export
from zeitnehmung.export import ROOT_DIR

NAMES = {"a.wav": "A"}
LOG = "event,run_id,duration_ms,start_sound,threshold_s\nrun,1,38000,a.wav,40\n"


def fake_helper(tmp_path, mount_rc=0, unmount_rc=0, mount_point=None):
    """Shell script that mimics deploy/zeitnehmung-usb and logs its calls."""
    mount_point = mount_point or tmp_path / "stick"
    mount_point.mkdir(exist_ok=True)
    calls = tmp_path / "calls.txt"
    script = tmp_path / "helper.sh"
    script.write_text(
        "#!/bin/sh\n"
        f'echo "$1" >> "{calls}"\n'
        f'if [ "$1" = mount ]; then echo "{mount_point}"; exit {mount_rc}; fi\n'
        f"exit {unmount_rc}\n"
    )
    script.chmod(script.stat().st_mode | stat.S_IXUSR)
    return [str(script)], calls, mount_point


def data_dir(tmp_path, practices=1):
    d = tmp_path / "data"
    d.mkdir()
    for n in range(1, practices + 1):
        (d / f"uebung_{n:04d}.csv").write_text(LOG)
    return d


def test_export_mounts_writes_and_unmounts(tmp_path):
    cmd, calls, stick = fake_helper(tmp_path)
    res = usb_export.run(data_dir(tmp_path, 2), NAMES, cmd)
    assert res.ok
    assert res.message == "2 Übungen → export_001 – Stick abziehen"
    assert calls.read_text().split() == ["mount", "unmount"]
    assert (stick / ROOT_DIR / "export_001" / "uebung_0002.csv").exists()


def test_singular_message(tmp_path):
    cmd, _, _ = fake_helper(tmp_path)
    assert usb_export.run(data_dir(tmp_path, 1), NAMES, cmd).message.startswith("1 Übung →")


def test_no_stick(tmp_path):
    cmd, calls, _ = fake_helper(tmp_path, mount_rc=2)
    res = usb_export.run(data_dir(tmp_path), NAMES, cmd)
    assert not res.ok
    assert "Kein USB-Stick" in res.message
    assert calls.read_text().split() == ["mount"]


def test_mount_error(tmp_path):
    cmd, _, _ = fake_helper(tmp_path, mount_rc=1)
    res = usb_export.run(data_dir(tmp_path), NAMES, cmd)
    assert not res.ok
    assert "nicht geöffnet" in res.message


def test_missing_helper(tmp_path):
    res = usb_export.run(data_dir(tmp_path), NAMES, [str(tmp_path / "missing")])
    assert not res.ok
    assert "Helfer fehlt" in res.message


def test_unmount_failure_warns_not_to_pull(tmp_path):
    cmd, _, _ = fake_helper(tmp_path, unmount_rc=1)
    res = usb_export.run(data_dir(tmp_path), NAMES, cmd)
    assert not res.ok
    assert res.message.startswith("Stick nicht abziehen")


def test_write_error_still_unmounts(tmp_path):
    cmd, calls, _ = fake_helper(tmp_path, mount_point=tmp_path / "stick")
    (tmp_path / "stick" / ROOT_DIR).write_text("a file blocks the folder")
    res = usb_export.run(data_dir(tmp_path), NAMES, cmd)
    assert not res.ok
    assert "Export fehlgeschlagen" in res.message
    assert calls.read_text().split() == ["mount", "unmount"]


def test_export_dir_skips_helper(tmp_path):
    res = usb_export.run(data_dir(tmp_path), NAMES, None, export_dir=tmp_path / "out")
    assert res.ok
    assert (tmp_path / "out" / ROOT_DIR / "export_001").is_dir()
