"""Custom-painted widgets: time display, run list, small building blocks."""

from typing import Optional

from PyQt5.QtCore import QPointF, QRectF, QSize, Qt, pyqtSignal
from PyQt5.QtGui import QColor, QFontMetricsF, QPainter, QPen, QPixmap
from PyQt5.QtWidgets import QAbstractButton, QLabel, QSizePolicy, QVBoxLayout, QWidget

from . import theme
from .theme import C
from .view_model import RunRow, format_delta, format_time

DIGITS = "0123456789"


def _fixed_cell_layout(fm: QFontMetricsF, text: str) -> list:
    """Advance per character; digits share one cell width so numbers never jump."""
    cell = max(fm.horizontalAdvance(d) for d in DIGITS)
    return [cell if ch.isdigit() else fm.horizontalAdvance(ch) for ch in text]


def draw_tabular(p: QPainter, fm: QFontMetricsF, text: str, x: float, baseline: float) -> float:
    """Draw text with tabular digits starting at x; returns the end x."""
    for ch, w in zip(text, _fixed_cell_layout(fm, text)):
        p.drawText(QPointF(x + (w - fm.horizontalAdvance(ch)) / 2, baseline), ch)
        x += w
    return x


def tabular_width(fm: QFontMetricsF, text: str) -> float:
    return sum(_fixed_cell_layout(fm, text))


class TimeDisplay(QWidget):
    """The big running/result time. Font size fits the widget, digits are tabular."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._text = "0,00"
        self._color = QColor(C.INK)
        self._cache = {}
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

    def set_time(self, text: str, color: str) -> None:
        if text != self._text or QColor(color) != self._color:
            self._text = text
            self._color = QColor(color)
            self.update()

    def _font_for(self, reference: str):
        """Largest font whose ink box (cap top to comma tail) fits; returns (font, baseline)."""
        key = (self.width(), self.height(), reference)
        if key not in self._cache:
            fm = QFontMetricsF(theme.display_font(100))
            ink = fm.tightBoundingRect(reference)
            by_height = 100 * self.height() / ink.height()
            by_width = 100 * self.width() / tabular_width(fm, reference)
            px = int(min(by_height, by_width))
            font = theme.display_font(px)
            ink = QFontMetricsF(font).tightBoundingRect(reference)
            baseline = (self.height() - ink.height()) / 2 - ink.top()
            self._cache[key] = (font, baseline)
        return self._cache[key]

    def paintEvent(self, _event):
        int_digits = max(2, len(self._text.split(",")[0]))
        font, baseline = self._font_for("8" * int_digits + ",88")
        p = QPainter(self)
        p.setRenderHint(QPainter.TextAntialiasing)
        p.setFont(font)
        p.setPen(self._color)
        draw_tabular(p, QFontMetricsF(font), self._text, 0, baseline)


class ProgressLine(QWidget):
    """Thin bar showing how much of the start command has played."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._value = 0.0
        self._visible = False
        self.setFixedHeight(6)

    def set_progress(self, value: float, visible: bool) -> None:
        self._value = max(0.0, min(1.0, value))
        self._visible = visible
        self.update()

    def paintEvent(self, _event):
        if not self._visible:
            return
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(C.RULE))
        p.fillRect(QRectF(0, 0, self.width() * self._value, self.height()), QColor(C.AMBER))


class Caption(QLabel):
    """Small uppercase, letter-spaced label."""

    def __init__(self, text: str, color: str = C.INK_3, parent=None):
        super().__init__(text.upper(), parent)
        self.setFont(theme.text_font(12, spacing=8))
        self.setStyleSheet(f"color: {color}; background: transparent;")


class StatCell(QWidget):
    """Caption above a large number."""

    def __init__(self, caption: str, parent=None):
        super().__init__(parent)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(20, 14, 12, 12)
        lay.setSpacing(2)
        lay.addWidget(Caption(caption))
        self.value = QLabel("–")
        self.value.setFont(theme.display_font(40, theme.QFont.DemiBold))
        self.value.setStyleSheet(f"color: {C.INK};")
        lay.addWidget(self.value)

    def set_value(self, text: str) -> None:
        self.value.setText(text)


class RunList(QWidget):
    """Run history, newest first. Click selects a run, second click deselects."""

    ROW_H = 40
    selected = pyqtSignal(object)  # run_id or None

    def __init__(self, parent=None):
        super().__init__(parent)
        self._rows = []
        self._selected: Optional[int] = None
        self._threshold_ms = 40000
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

    def set_data(self, runs: list, selected: Optional[int], threshold_s: int) -> None:
        self._rows = list(reversed(runs))
        self._selected = selected
        self._threshold_ms = threshold_s * 1000
        self.setFixedHeight(max(1, len(self._rows)) * self.ROW_H)
        self.update()

    def sizeHint(self):
        return QSize(360, max(1, len(self._rows)) * self.ROW_H)

    def mousePressEvent(self, event):
        index = int(event.y() // self.ROW_H)
        if 0 <= index < len(self._rows):
            run_id = self._rows[index].run_id
            self.selected.emit(None if run_id == self._selected else run_id)

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.TextAntialiasing)
        num_font = theme.display_font(18, theme.QFont.Medium)
        time_font = theme.display_font(26, theme.QFont.Bold)
        delta_font = theme.display_font(20, theme.QFont.Medium)
        tag_font = theme.text_font(11, theme.QFont.Bold, spacing=6)
        w = self.width()

        if not self._rows:
            p.setFont(theme.text_font(15, theme.QFont.Medium))
            p.setPen(QColor(C.INK_3))
            p.drawText(QRectF(20, 0, w - 20, self.ROW_H), Qt.AlignVCenter, "Noch kein Lauf in dieser Übung")
            return

        for i, row in enumerate(self._rows):
            top = i * self.ROW_H
            rect = QRectF(0, top, w, self.ROW_H)
            is_sel = row.run_id == self._selected
            ink = QColor(C.ON_DARK if is_sel else C.INK)
            ink_soft = QColor(C.ON_DARK_2 if is_sel else C.INK_3)
            if is_sel:
                p.fillRect(rect, QColor(C.INK))

            over = row.duration_ms > self._threshold_ms
            marker = C.BLUE if row.penalty else (C.RED if over else C.GREEN)
            p.fillRect(QRectF(0, top + 6, 4, self.ROW_H - 12), QColor(marker))

            baseline_offset = (self.ROW_H + QFontMetricsF(time_font).capHeight()) / 2
            p.setFont(num_font)
            p.setPen(ink_soft)
            fm = QFontMetricsF(num_font)
            draw_tabular(p, fm, f"{row.run_id:02d}", 20, top + baseline_offset)

            p.setFont(time_font)
            p.setPen(ink)
            draw_tabular(p, QFontMetricsF(time_font), format_time(row.duration_ms), 64, top + baseline_offset)

            delta = format_delta(row.duration_ms - self._threshold_ms)
            p.setFont(delta_font)
            fm = QFontMetricsF(delta_font)
            delta_color = ink if is_sel else QColor(C.RED if over else C.GREEN)
            p.setPen(delta_color)
            right = w - 96
            draw_tabular(p, fm, delta, right - tabular_width(fm, delta), top + baseline_offset)

            if row.penalty:
                tag = QRectF(w - 82, top + 11, 66, self.ROW_H - 22)
                p.fillRect(tag, QColor(C.BLUE))
                p.setFont(tag_font)
                p.setPen(QColor(C.ON_DARK))
                p.drawText(tag, Qt.AlignCenter, "FEHLER")

            if not is_sel:
                p.setPen(QPen(QColor(C.RULE), 1))
                p.drawLine(QPointF(0, top + self.ROW_H - 0.5), QPointF(w, top + self.ROW_H - 0.5))


class SoundSelector(QAbstractButton):
    """Crest plus start command name; a click selects the next command."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._name = ""
        self._index_text = ""
        self._pixmap: Optional[QPixmap] = None
        self._enabled_look = True
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedHeight(68)

    def set_sound(self, name: str, icon_path, index: int, count: int, active: bool) -> None:
        self._name = name
        self._index_text = f"{index + 1} / {count}" if count else ""
        self._pixmap = QPixmap(str(icon_path)) if icon_path else None
        self._enabled_look = active
        self.update()

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.SmoothPixmapTransform)
        p.setRenderHint(QPainter.TextAntialiasing)
        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        p.fillRect(r, QColor(C.SURFACE))
        p.setPen(QPen(QColor(C.INK if self.underMouse() else C.RULE), 1))
        p.drawRect(r)

        x = 12
        if self._pixmap and not self._pixmap.isNull():
            pm = self._pixmap.scaledToHeight(self.height() - 16, Qt.SmoothTransformation)
            if not self._enabled_look:
                p.setOpacity(0.3)
            p.drawPixmap(x, 8, pm)
            p.setOpacity(1.0)
            x += pm.width() + 12

        p.setPen(QColor(C.INK_3))
        p.setFont(theme.text_font(11, spacing=8))
        p.drawText(QRectF(x, 10, r.width() - x - 30, 16), Qt.AlignLeft | Qt.AlignVCenter, "STARTBEFEHL  " + self._index_text)
        p.setPen(QColor(C.INK if self._enabled_look else C.INK_3))
        p.setFont(theme.text_font(16, theme.QFont.DemiBold))
        name = p.fontMetrics().elidedText(self._name, Qt.ElideRight, int(r.width() - x - 34))
        p.drawText(QRectF(x, 28, r.width() - x - 30, 28), Qt.AlignLeft | Qt.AlignVCenter, name)

        p.setPen(QPen(QColor(C.INK_2), 2))
        cx, cy = r.right() - 18, r.center().y()
        p.drawLine(QPointF(cx - 4, cy - 7), QPointF(cx + 3, cy))
        p.drawLine(QPointF(cx + 3, cy), QPointF(cx - 4, cy + 7))
