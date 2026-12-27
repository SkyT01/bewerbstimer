#!/usr/bin/env python3
"""Zeitnehmung entry point: wires config, session, sound, buzzer and the Qt window.

Development on the Mac:
    .venv/bin/python3 app/main.py --config deploy/config.toml --data-dir tmp/data
On the Pi (systemd):
    python3 app/main.py --kiosk
"""

import argparse
import logging
import signal
import sys
import threading
import time
from pathlib import Path

from PyQt5.QtCore import QObject, Qt, QTimer, pyqtSignal
from PyQt5.QtWidgets import QApplication

from zeitnehmung import __version__, config, usb_export
from zeitnehmung.gpio_input import BuzzerInput
from zeitnehmung.rating import Rating
from zeitnehmung.results import PracticeStore
from zeitnehmung.run_controller import Kind
from zeitnehmung.session import Session
from zeitnehmung.sound import ProcessPlayer
from zeitnehmung.ui import theme
from zeitnehmung.ui.main_window import MainWindow

log = logging.getLogger("zeitnehmung")
FRAME_MS = 33   # ~30 fps; the measured time does not depend on it


def now() -> int:
    return time.monotonic_ns()


class _BuzzerBridge(QObject):
    """Moves presses from the gpiozero thread into the Qt thread (queued signal)."""
    pressed = pyqtSignal(object)   # int ns, too large for a 32-bit int signal


class _ExportBridge(QObject):
    """Delivers the export result from the worker thread to the Qt thread."""
    done = pyqtSignal(object)      # usb_export.Result


class App:
    def __init__(self, session: Session, window: MainWindow, export_dir: Path = None):
        self.session = session
        self.window = window
        self.export_dir = export_dir
        self.exporting = False
        self.export_bridge = _ExportBridge()
        self.export_bridge.done.connect(self._export_done)
        w = window
        w.start_clicked.connect(lambda: self._act(session.start))
        w.stop_clicked.connect(lambda: self._act(session.stop))
        w.toggle_key.connect(lambda: self._act(session.toggle))
        w.run_selected.connect(lambda rid: self._change(session.select_run, rid))
        w.penalty_clicked.connect(lambda rid: self._change(session.toggle_penalty, rid))
        w.delete_clicked.connect(lambda rid: self._change(session.delete, rid))
        w.threshold_changed.connect(lambda s: self._change(session.set_threshold, s))
        w.next_sound_clicked.connect(lambda: self._change(session.next_sound))
        w.start_sound_toggled.connect(lambda on: self._change(session.set_start_sound, on))
        w.export_clicked.connect(self._export)

        self.timer = QTimer()
        self.timer.setTimerType(Qt.PreciseTimer)
        self.timer.timeout.connect(self._tick)
        self.timer.start(FRAME_MS)

    def on_buzzer(self, t_ns: int) -> None:
        self.session.toggle(t_ns)
        self.refresh()

    def _act(self, fn) -> None:
        fn(now())
        self.refresh()

    def _change(self, fn, *args) -> None:
        fn(*args)
        self.refresh()

    def _export(self) -> None:
        """Runs in a worker thread; the timing keeps working meanwhile."""
        s = self.session
        if self.exporting or s.controller.busy:
            return
        self.exporting = True
        s.info = "USB-Export läuft …"
        self.refresh()
        data_dir = Path(s.cfg.storage.data_dir)
        names = {snd.wav: snd.name for snd in s.cfg.start_sounds}
        helper = ["sudo", "-n", s.cfg.export.helper]

        def work():
            try:
                res = usb_export.run(data_dir, names, helper, self.export_dir)
            except Exception:   # never leave the button dead
                log.exception("export crashed")
                res = usb_export.Result(False, "Export fehlgeschlagen")
            self.export_bridge.done.emit(res)

        threading.Thread(target=work, name="usb-export", daemon=True).start()

    def _export_done(self, res) -> None:
        self.exporting = False
        if self.session.controller.busy:
            log.info("export finished during a run: %s", res.message)
            return   # the run's result line has priority
        self.session.info = res.message
        self.refresh()

    def _tick(self) -> None:
        t = now()
        if self.session.tick(t).kind != Kind.IGNORED:
            self.refresh()
            return
        c = self.session.controller
        if c.busy:
            self.window.update_clock(c.elapsed_ms(t), c.start_progress(t), c.phase)
        else:
            self.session.sound.reap()

    def refresh(self) -> None:
        self.window.render(self.session.screen_state(now()))


def parse_args(argv):
    p = argparse.ArgumentParser(description="Zeitnehmung Bewerbsgruppe Rainbach")
    p.add_argument("--config", type=Path, help="config.toml (default: $ZEITNEHMUNG_CONFIG or /etc/zeitnehmung/config.toml)")
    p.add_argument("--data-dir", type=Path, help="override storage.data_dir")
    p.add_argument("--kiosk", action="store_true", help="fullscreen, for the Pi")
    p.add_argument("--no-gpio", action="store_true", help="do not open the buzzer input")
    p.add_argument("--export-dir", type=Path, help="export into this folder instead of a USB stick")
    p.add_argument("--debug", action="store_true")
    return p.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv if argv is not None else sys.argv[1:])
    logging.basicConfig(level=logging.DEBUG if args.debug else logging.INFO,
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    log.info("Zeitnehmung %s", __version__)

    app = QApplication(sys.argv[:1])
    theme.apply_app_style(app)

    cfg, notices = config.load(args.config)
    if args.data_dir:
        cfg.storage.data_dir = str(args.data_dir)
    store = PracticeStore.open_new(Path(cfg.storage.data_dir))
    log.info("practice %d, data in %s", store.number, cfg.storage.data_dir)

    session = Session(cfg, store, notices=notices)
    player = ProcessPlayer(
        cfg.audio.device,
        [cfg.audio_dir / s.wav for s in session.sounds],
        {Rating.GOOD: cfg.audio_dir / cfg.audio.good,
         Rating.BAD: cfg.audio_dir / cfg.audio.bad,
         Rating.BETTER_THAN_MEAN: cfg.audio_dir / cfg.audio.better_than_mean},
    )
    session.sound = player
    session.notices.extend(player.problems())

    window = MainWindow()
    controller = App(session, window, args.export_dir)

    bridge = _BuzzerBridge()
    bridge.pressed.connect(controller.on_buzzer)
    buzzer = BuzzerInput(cfg.gpio.buzzer_bcm, cfg.timing.rearm_ms, bridge.pressed.emit)
    if not args.no_gpio:
        problem = buzzer.open()
        if problem:
            session.notices.append(problem)

    for n in session.notices:
        log.warning("notice: %s", n)

    def shutdown():
        buzzer.close()
        player.close()

    app.aboutToQuit.connect(shutdown)
    signal.signal(signal.SIGTERM, lambda *_: app.quit())   # systemd stop
    signal.signal(signal.SIGINT, lambda *_: app.quit())

    controller.refresh()
    if args.kiosk:
        window.showFullScreen()
    else:
        window.show()
    window.activateWindow()
    window.setFocus()
    return app.exec_()


if __name__ == "__main__":
    sys.exit(main())
