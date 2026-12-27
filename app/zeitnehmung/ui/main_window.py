"""Main window, 1024x600, mouse-only. Renders a ScreenState and emits user intents."""

from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QColor, QPainter
from PyQt5.QtWidgets import (QButtonGroup, QFrame, QHBoxLayout, QLabel, QPushButton,
                             QSizePolicy, QSlider, QVBoxLayout, QWidget)

from . import theme
from .theme import C
from .view_model import Phase, Rating, ScreenState, format_delta, format_time
from .widgets import Caption, ProgressLine, RunList, SoundSelector, StatCell, TimeDisplay

SCREEN_W, SCREEN_H = 1024, 600
HEADER_H = 52
FOOTER_H = 96

# Status badge per phase: (text, background, foreground)
_BADGE = {
    Phase.IDLE: ("BEREIT", "#3A3936", C.ON_DARK),
    Phase.START_SOUND: ("ACHTUNG", C.AMBER, C.INK),
    Phase.RUNNING: ("LÄUFT", C.RED, C.ON_DARK),
}
# Result tag per rating: (text, background, foreground)
_RATING = {
    Rating.GOOD: ("GUT", C.GREEN, C.ON_DARK),
    Rating.BAD: ("ZU LANGSAM", C.RED, C.ON_DARK),
    Rating.BETTER_THAN_MEAN: ("BESSER ALS MITTEL", C.INK, C.ON_DARK),
    Rating.NEUTRAL: ("ZIELBEREICH", C.RULE, C.INK),
}


def _stylesheet() -> str:
    _, text = theme.families()
    return f"""
    QWidget#root {{ background: {C.BG}; }}
    QLabel {{ background: transparent; color: {C.INK}; }}
    QPushButton {{
        font-family: "{text}"; font-weight: 600; font-size: 15px; letter-spacing: 1px;
        color: {C.INK}; background: {C.SURFACE}; border: 1px solid {C.RULE};
        padding: 0 16px; min-height: 44px; border-radius: 0;
    }}
    QPushButton:hover {{ border-color: {C.INK}; }}
    QPushButton:disabled {{ color: {C.INK_3}; background: transparent; border-color: {C.RULE}; }}
    QPushButton:checked {{ background: {C.INK}; color: {C.ON_DARK}; border-color: {C.INK}; }}
    QPushButton#action {{ font-family: "{theme.families()[0]}"; font-size: 40px; font-weight: 700;
        letter-spacing: 6px; min-height: 88px; border: none; }}
    QPushButton#action[mode="start"] {{ background: {C.INK}; color: {C.ON_DARK}; }}
    QPushButton#action[mode="stop"] {{ background: {C.RED}; color: {C.ON_DARK}; }}
    QPushButton#action[mode="abort"] {{ background: {C.AMBER}; color: {C.INK}; }}
    QSlider::groove:horizontal {{ height: 4px; background: {C.RULE}; }}
    QSlider::sub-page:horizontal {{ background: {C.INK}; }}
    QSlider::handle:horizontal {{ width: 18px; margin: -14px 0; background: {C.INK}; }}
    QScrollArea {{ background: transparent; border: none; }}
    QScrollBar:vertical {{ width: 6px; background: transparent; margin: 0; }}
    QScrollBar::handle:vertical {{ background: {C.INK_3}; min-height: 30px; }}
    QScrollBar::add-line, QScrollBar::sub-line {{ height: 0; }}
    QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}
    """


def _rule(vertical: bool) -> QFrame:
    line = QFrame()
    line.setStyleSheet(f"background: {C.RULE};")
    if vertical:
        line.setFixedWidth(1)
    else:
        line.setFixedHeight(1)
    return line


class _Header(QWidget):
    """Black band: group name, practice number, status badge."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(HEADER_H)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(24, 0, 0, 0)
        lay.setSpacing(0)

        group = QLabel("BEWERBSGRUPPE RAINBACH")
        group.setFont(theme.text_font(13, theme.QFont.DemiBold, spacing=12))
        group.setStyleSheet(f"color: {C.ON_DARK_2};")
        lay.addWidget(group)
        lay.addSpacing(20)

        sep = QFrame()
        sep.setFixedSize(1, 20)
        sep.setStyleSheet("background: #4A4945;")
        lay.addWidget(sep)
        lay.addSpacing(20)

        self.practice = QLabel()
        self.practice.setFont(theme.display_font(24, theme.QFont.Bold))
        self.practice.setStyleSheet(f"color: {C.ON_DARK};")
        lay.addWidget(self.practice)
        lay.addStretch(1)

        self.badge = QLabel()
        self.badge.setAlignment(Qt.AlignCenter)
        self.badge.setFixedWidth(200)
        self.badge.setFont(theme.display_font(24, theme.QFont.Bold))
        lay.addWidget(self.badge)

    def set_state(self, practice_no: int, badge: tuple) -> None:
        self.practice.setText(f"ÜBUNG {practice_no}")
        text, bg, fg = badge
        self.badge.setText(text)
        self.badge.setStyleSheet(f"background: {bg}; color: {fg}; letter-spacing: 3px;")

    def paintEvent(self, _event):
        QPainter(self).fillRect(self.rect(), QColor(C.INK))


class _ConfirmOverlay(QWidget):
    """Delete confirmation drawn inside the main window (no separate window under cage)."""

    confirmed = pyqtSignal(int)

    def __init__(self, parent: QWidget):
        super().__init__(parent)
        self._run_id = 0
        self.setGeometry(parent.rect())
        self.hide()

        panel = QWidget(self)
        panel.setObjectName("confirmPanel")
        panel.setAttribute(Qt.WA_StyledBackground, True)
        panel.setStyleSheet(f"QWidget#confirmPanel {{ background: {C.SURFACE}; border-top: 6px solid {C.RED}; }}")
        panel.setFixedSize(480, 230)
        panel.move((SCREEN_W - 480) // 2, (SCREEN_H - 230) // 2)

        lay = QVBoxLayout(panel)
        lay.setContentsMargins(32, 28, 32, 24)
        lay.setSpacing(6)
        self.title = QLabel()
        self.title.setFont(theme.display_font(34, theme.QFont.Bold))
        lay.addWidget(self.title)
        self.detail = QLabel()
        self.detail.setFont(theme.text_font(17, theme.QFont.Medium))
        self.detail.setStyleSheet(f"color: {C.INK_2};")
        lay.addWidget(self.detail)
        lay.addStretch(1)

        buttons = QHBoxLayout()
        buttons.setSpacing(12)
        cancel = QPushButton("ABBRECHEN")
        cancel.clicked.connect(self.hide)
        delete = QPushButton("LÖSCHEN")
        delete.setStyleSheet(f"background: {C.RED}; color: {C.ON_DARK}; border: none;")
        delete.clicked.connect(self._confirm)
        for b in (cancel, delete):
            b.setCursor(Qt.PointingHandCursor)
            b.setMinimumHeight(52)
            buttons.addWidget(b)
        lay.addLayout(buttons)

    def ask(self, run_id: int, time_text: str) -> None:
        self._run_id = run_id
        self.title.setText(f"LAUF {run_id:02d} LÖSCHEN?")
        self.detail.setText(f"Die Zeit {time_text} wird aus der Übung entfernt.")
        self.raise_()
        self.show()

    def _confirm(self):
        self.hide()
        self.confirmed.emit(self._run_id)

    def mousePressEvent(self, event):
        event.accept()   # clicks outside the panel must not reach the window below

    def paintEvent(self, _event):
        QPainter(self).fillRect(self.rect(), QColor(17, 17, 17, 150))


class MainWindow(QWidget):
    start_clicked = pyqtSignal()
    stop_clicked = pyqtSignal()
    toggle_key = pyqtSignal()          # space bar: same as the buzzer
    run_selected = pyqtSignal(object)
    penalty_clicked = pyqtSignal(int)
    delete_clicked = pyqtSignal(int)   # emitted after the user confirmed
    threshold_changed = pyqtSignal(int)
    next_sound_clicked = pyqtSignal()
    start_sound_toggled = pyqtSignal(bool)
    export_clicked = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("root")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setFixedSize(SCREEN_W, SCREEN_H)
        self.setStyleSheet(_stylesheet())
        self._state = ScreenState()

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        self.header = _Header()
        root.addWidget(self.header)

        self.notice = QLabel()
        self.notice.setWordWrap(True)
        self.notice.setFont(theme.text_font(14, theme.QFont.DemiBold))
        self.notice.setStyleSheet(f"background: {C.AMBER}; color: {C.INK}; padding: 4px 24px;")
        self.notice.hide()
        root.addWidget(self.notice)

        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)
        body.addWidget(self._build_time_pane(), 1)
        body.addWidget(_rule(vertical=True))
        body.addWidget(self._build_list_pane())
        root.addLayout(body, 1)

        root.addWidget(_rule(vertical=False))
        root.addWidget(self._build_footer())

        self.confirm = _ConfirmOverlay(self)
        self.confirm.confirmed.connect(self.delete_clicked)
        # Only the window takes keyboard focus: a focused button would also react to space.
        for w in self.findChildren(QWidget):
            w.setFocusPolicy(Qt.NoFocus)
        self.setFocusPolicy(Qt.StrongFocus)

    # --- layout -----------------------------------------------------------

    def _build_time_pane(self) -> QWidget:
        pane = QWidget()
        lay = QVBoxLayout(pane)
        lay.setContentsMargins(28, 18, 28, 24)
        lay.setSpacing(0)

        top = QHBoxLayout()
        top.addWidget(Caption("Laufzeit"))
        top.addStretch(1)
        self.run_caption = Caption("")
        top.addWidget(self.run_caption)
        lay.addLayout(top)
        lay.addSpacing(10)

        self.time = TimeDisplay()
        lay.addWidget(self.time, 1)
        lay.addSpacing(10)
        self.progress = ProgressLine()
        lay.addWidget(self.progress)
        lay.addSpacing(14)

        result = QHBoxLayout()
        result.setSpacing(14)
        self.rating_tag = QLabel()
        self.rating_tag.setFont(theme.text_font(14, theme.QFont.Bold, spacing=8))
        self.rating_tag.setFixedHeight(30)
        result.addWidget(self.rating_tag)
        self.result_detail = QLabel()
        self.result_detail.setFont(theme.text_font(17, theme.QFont.Medium))
        self.result_detail.setStyleSheet(f"color: {C.INK_2};")
        result.addWidget(self.result_detail)
        result.addStretch(1)
        lay.addLayout(result)
        lay.addSpacing(18)

        self.action = QPushButton()
        self.action.setObjectName("action")
        self.action.setCursor(Qt.PointingHandCursor)
        self.action.clicked.connect(self._on_action)
        lay.addWidget(self.action)
        return pane

    def _build_list_pane(self) -> QWidget:
        pane = QWidget()
        pane.setFixedWidth(372)
        lay = QVBoxLayout(pane)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        stats = QHBoxLayout()
        stats.setSpacing(0)
        self.stat_best = StatCell("Bestzeit")
        self.stat_mean = StatCell("Mittel")
        self.stat_count = StatCell("Läufe")
        stats.addWidget(self.stat_best, 4)
        stats.addWidget(_rule(vertical=True))
        stats.addWidget(self.stat_mean, 4)
        stats.addWidget(_rule(vertical=True))
        stats.addWidget(self.stat_count, 3)
        lay.addLayout(stats)
        lay.addWidget(_rule(vertical=False))

        head = QHBoxLayout()
        head.setContentsMargins(0, 10, RunList.SCROLL_W, 6)
        head.setSpacing(0)
        for _ in range(RunList.COLS):
            cell = QHBoxLayout()
            cell.setContentsMargins(16, 0, 0, 0)
            cell.setSpacing(0)
            lauf = Caption("Lauf")
            lauf.setFixedWidth(34)
            cell.addWidget(lauf)
            cell.addWidget(Caption("Zeit"))
            cell.addStretch(1)
            head.addLayout(cell, 1)
        lay.addLayout(head)

        self.list = RunList()
        self.list.selected.connect(self.run_selected)
        lay.addWidget(self.list, 1)

        actions = QHBoxLayout()
        actions.setContentsMargins(16, 10, 16, 14)
        actions.setSpacing(10)
        self.btn_penalty = QPushButton("FEHLER")
        self.btn_penalty.clicked.connect(lambda: self.penalty_clicked.emit(self._state.selected_run))
        self.btn_delete = QPushButton("LÖSCHEN")
        self.btn_delete.clicked.connect(self._ask_delete)
        actions.addWidget(self.btn_penalty)
        actions.addWidget(self.btn_delete)
        lay.addLayout(actions)
        return pane

    def _build_footer(self) -> QWidget:
        bar = QWidget()
        bar.setFixedHeight(FOOTER_H)
        lay = QHBoxLayout(bar)
        lay.setContentsMargins(16, 14, 16, 14)
        lay.setSpacing(14)

        self.sound = SoundSelector()
        self.sound.setFixedWidth(300)
        self.sound.clicked.connect(self.next_sound_clicked)
        lay.addWidget(self.sound)

        toggle = QVBoxLayout()
        toggle.setSpacing(4)
        toggle.addWidget(Caption("Startton"))
        seg = QHBoxLayout()
        seg.setSpacing(0)
        self.btn_sound_on = QPushButton("EIN")
        self.btn_sound_off = QPushButton("AUS")
        group = QButtonGroup(self)
        for b in (self.btn_sound_on, self.btn_sound_off):
            b.setCheckable(True)
            b.setFixedWidth(64)
            group.addButton(b)
            seg.addWidget(b)
        self.btn_sound_on.clicked.connect(lambda: self.start_sound_toggled.emit(True))
        self.btn_sound_off.clicked.connect(lambda: self.start_sound_toggled.emit(False))
        toggle.addLayout(seg)
        lay.addLayout(toggle)

        lay.addWidget(_rule(vertical=True))

        target = QVBoxLayout()
        target.setSpacing(2)
        row = QHBoxLayout()
        row.addWidget(Caption("Zielzeit"))
        row.addStretch(1)
        self.target_value = QLabel()
        self.target_value.setFont(theme.display_font(26, theme.QFont.Bold))
        row.addWidget(self.target_value)
        target.addLayout(row)
        self.slider = QSlider(Qt.Horizontal)
        self.slider.setFixedHeight(34)
        self.slider.setCursor(Qt.PointingHandCursor)
        self.slider.valueChanged.connect(self._on_slider)
        target.addWidget(self.slider)
        lay.addLayout(target, 1)

        lay.addWidget(_rule(vertical=True))
        self.btn_export = QPushButton("USB-EXPORT")
        self.btn_export.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Expanding)
        self.btn_export.clicked.connect(self.export_clicked)
        lay.addWidget(self.btn_export)
        return bar

    # --- events -------------------------------------------------------------

    def _on_action(self):
        if self._state.phase in (Phase.IDLE, Phase.FINISHED):
            self.start_clicked.emit()
        else:
            self.stop_clicked.emit()

    def _on_slider(self, value: int):
        self.target_value.setText(f"{value} s")
        if value != self._state.threshold_s:
            self.threshold_changed.emit(value)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Space and not event.isAutoRepeat():
            self.toggle_key.emit()
        elif event.key() == Qt.Key_Escape and self.confirm.isVisible():
            self.confirm.hide()
        else:
            super().keyPressEvent(event)

    def _ask_delete(self):
        run = next((r for r in self._state.runs if r.run_id == self._state.selected_run), None)
        if run is not None:
            self.confirm.ask(run.run_id, format_time(run.duration_ms))

    # --- rendering ----------------------------------------------------------

    def update_clock(self, display_ms: int, progress: float, phase: Phase) -> None:
        """Per-frame update while a run is active; touches only the time and progress bar."""
        self.time.set_time(format_time(display_ms), C.INK_3 if phase == Phase.START_SOUND else C.INK)
        self.progress.set_progress(progress, phase == Phase.START_SOUND)

    def render(self, s: ScreenState) -> None:
        self._state = s
        running = s.phase in (Phase.START_SOUND, Phase.RUNNING)
        if running:
            self.confirm.hide()

        if s.phase == Phase.FINISHED and s.last_rating is not None:
            badge = ("ZEIT",) + _RATING[s.last_rating][1:]
        else:
            badge = _BADGE.get(s.phase, _BADGE[Phase.IDLE])
        self.header.set_state(s.practice_no, badge)

        self.notice.setText(s.notice)
        self.notice.setVisible(bool(s.notice))

        caption_run = s.next_run if running else s.shown_run
        self.run_caption.setText(f"LAUF {caption_run:02d}" if caption_run else "")
        dim = s.phase == Phase.START_SOUND
        self.time.set_time(format_time(s.display_ms), C.INK_3 if dim else C.INK)
        self.progress.set_progress(s.start_progress, s.phase == Phase.START_SOUND)
        self._render_result(s, running)

        mode, label = {
            Phase.START_SOUND: ("abort", "ABBRECHEN"),
            Phase.RUNNING: ("stop", "STOP"),
        }.get(s.phase, ("start", "START"))
        self.action.setText(label)
        self.action.setProperty("mode", mode)
        self.action.style().unpolish(self.action)
        self.action.style().polish(self.action)

        self.stat_best.set_value(format_time(s.best_ms))
        self.stat_mean.set_value(format_time(s.mean_ms))
        self.stat_count.set_value(str(len(s.runs)))

        self.list.set_data(s.runs, s.selected_run, s.threshold_s)
        has_sel = s.selected_run is not None and not running
        self.btn_penalty.setEnabled(has_sel)
        self.btn_delete.setEnabled(has_sel)
        sel_row = next((r for r in s.runs if r.run_id == s.selected_run), None)
        self.btn_penalty.setText("FEHLER AUFHEBEN" if sel_row and sel_row.penalty else "FEHLER")

        self.sound.set_sound(s.sound_name, s.sound_icon, s.sound_index, s.sound_count, s.start_sound_on)
        self.sound.setEnabled(not running)
        self.btn_sound_on.setChecked(s.start_sound_on)
        self.btn_sound_off.setChecked(not s.start_sound_on)
        for b in (self.btn_sound_on, self.btn_sound_off, self.btn_export):
            b.setEnabled(not running)

        self.slider.blockSignals(True)
        self.slider.setRange(s.threshold_min_s, s.threshold_max_s)
        self.slider.setValue(s.threshold_s)
        self.slider.blockSignals(False)
        self.slider.setEnabled(not running)
        self.target_value.setText(f"{s.threshold_s} s")

    def _render_result(self, s: ScreenState, running: bool) -> None:
        if s.phase == Phase.START_SOUND:
            self._set_tag("STARTBEFEHL", C.AMBER, C.INK)
            self.result_detail.setText("Zeit startet nach dem letzten Wort")
            return
        if running:
            self._set_tag("", None, None)
            self.result_detail.setText(f"Zielzeit {s.threshold_s} s")
            return
        if s.info:
            self._set_tag("", None, None)
            self.result_detail.setText(s.info)
            return
        last = next((r for r in s.runs if r.run_id == s.shown_run), None)
        if last is None:
            self._set_tag("", None, None)
            self.result_detail.setText("Buzzer, START oder Leertaste")
            return
        rating = s.last_rating
        if rating is not None:
            self._set_tag(*_RATING[rating])
        else:
            self._set_tag("", None, None)
        parts = [f"{format_delta(last.duration_ms - s.threshold_s * 1000)} zur Zielzeit"]
        if s.last_is_best:
            parts.append("neue Bestzeit")
        elif s.best_ms is not None:
            parts.append(f"{format_delta(last.duration_ms - s.best_ms)} zur Bestzeit")
        self.result_detail.setText("   ·   ".join(parts))

    def _set_tag(self, text: str, bg, fg) -> None:
        self.rating_tag.setVisible(bool(text))
        self.rating_tag.setText(text)
        if text:
            self.rating_tag.setStyleSheet(f"background: {bg}; color: {fg}; padding: 0 12px;")
