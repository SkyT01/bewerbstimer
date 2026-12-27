"""Render the main window in several sample states to PNG files for design review.

Usage: .venv/bin/python3 tools/ui_mockup.py [output_dir]   (default: tmp/mockup)
Optional: --show opens the window interactively with the first state.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))

from PyQt5.QtCore import Qt  # noqa: E402
from PyQt5.QtWidgets import QApplication  # noqa: E402

from zeitnehmung.ui import theme  # noqa: E402
from zeitnehmung.ui.main_window import MainWindow  # noqa: E402
from zeitnehmung.ui.view_model import Phase, Rating, RunRow, ScreenState  # noqa: E402

IMG = ROOT / "assets" / "img"

RUNS = [
    RunRow(1, 43870), RunRow(2, 41020), RunRow(3, 39550, penalty=True),
    RunRow(4, 38740), RunRow(5, 40310), RunRow(6, 37920), RunRow(7, 36640),
]
_MANY_MS = [43870, 41020, 39550, 38740, 40310, 37920, 36640, 39980, 41450, 38120,
            37300, 42010, 38890, 35210, 40070, 39440, 37780, 38650]
MANY = [RunRow(i + 1, ms, penalty=(i + 1) in (3, 12)) for i, ms in enumerate(_MANY_MS)]


def base(**overrides) -> ScreenState:
    values = dict(
        practice_no=13, runs=RUNS, best_ms=36640, mean_ms=39721,
        sound_name="Angriffsbefehl LFLB (Bronze/Silber)", sound_icon=IMG / "OOE_klein.png",
        sound_index=0, sound_count=9,
    )
    values.update(overrides)
    runs = values["runs"]
    values.setdefault("next_run", runs[-1].run_id + 1 if runs else 1)
    if values.get("phase", Phase.IDLE) in (Phase.IDLE, Phase.FINISHED) and runs:
        values.setdefault("shown_run", runs[-1].run_id)
    return ScreenState(**values)


STATES = {
    "1_bereit_leer": base(runs=[], best_ms=None, mean_ms=None, display_ms=0),
    "2_startbefehl": base(phase=Phase.START_SOUND, start_progress=0.62, display_ms=0),
    "3_laeuft": base(phase=Phase.RUNNING, display_ms=23457),
    "4_ergebnis_gut": base(phase=Phase.FINISHED, display_ms=36640, last_rating=Rating.GOOD, last_is_best=True),
    "5_bereit_auswahl": base(display_ms=36640, last_rating=Rating.GOOD, last_is_best=True, selected_run=3),
    "6_ergebnis_langsam": base(
        phase=Phase.FINISHED, runs=RUNS + [RunRow(8, 44180)], display_ms=44180,
        mean_ms=40276, last_rating=Rating.BAD,
    ),
    "7_startton_aus": base(start_sound_on=False, display_ms=36640, last_rating=Rating.GOOD, last_is_best=True),
    "8_viele_laeufe": base(
        runs=MANY, display_ms=MANY[-1].duration_ms, last_rating=Rating.BETTER_THAN_MEAN,
        best_ms=35210, mean_ms=39180, selected_run=12,
    ),
}


def main() -> int:
    QApplication.setAttribute(Qt.AA_DisableHighDpiScaling, True)
    app = QApplication(sys.argv)
    theme.apply_app_style(app)
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    out = Path(args[0]) if args else ROOT / "tmp" / "mockup"
    out.mkdir(parents=True, exist_ok=True)
    print("fonts (display, text):", theme.families())

    win = MainWindow()
    if "--show" in sys.argv:
        win.render(next(iter(STATES.values())))
        win.show()
        return app.exec_()

    win.setAttribute(Qt.WA_DontShowOnScreen, True)
    win.show()
    for name, state in STATES.items():
        win.render(state)
        app.processEvents()
        path = out / f"{name}.png"
        win.grab().save(str(path))
        print("wrote", path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
