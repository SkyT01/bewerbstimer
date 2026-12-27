"""Custom-painted widgets: time display, run list, small building blocks."""

from typing import Optional

from PyQt5.QtCore import QPointF, QRect, QRectF, QSize, Qt, pyqtSignal
from PyQt5.QtGui import QColor, QFontMetricsF, QPainter, QPen, QPixmap
from PyQt5.QtWidgets import QAbstractButton, QLabel, QSizePolicy, QVBoxLayout, QWidget

from . import theme
from .theme import C
from .view_model import RunRow, format_time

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
        """Repaint only the characters that changed (usually the hundredths).

        Digits share one cell width, so unchanged characters stay exactly in
        place; this keeps the per-frame paint cost low on the Pi 2B.
        """
        new_color = QColor(color)
        if text == self._text and new_color == self._color:
            return
        old = self._text
        self._text = text
        if new_color != self._color or len(old) != len(text):
            self._color = new_color
            self.update()
            return
        changed = [i for i, (a, b) in enumerate(zip(old, text)) if a != b]
        font, _ = self._layout_font(text)
        x0, x1 = self._span(text, changed[0], changed[-1])
        pad = 2 + font.pixelSize() // 25   # antialiasing and glyph overhang
        self.update(QRect(int(x0) - pad, 0, int(x1 - x0) + 2 * pad, self.height()))

    def _layout_font(self, text: str):
        int_digits = max(2, len(text.split(",")[0]))
        return self._font_for("8" * int_digits + ",88")

    def _span(self, text: str, first: int, last: int) -> tuple:
        """x range covering characters first..last."""
        font, _ = self._layout_font(text)
        widths = _fixed_cell_layout(QFontMetricsF(font), text)
        x0 = sum(widths[:first])
        return x0, x0 + sum(widths[first:last + 1])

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
        font, baseline = self._layout_font(self._text)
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
    """Run history in two columns, newest first, read left to right.

    Scrolls by whole rows (mouse wheel), so no row is ever cut off. A click selects
    a run; there is no deselect (the session keeps one run selected).
    """

    ROW_H = 34
    COLS = 2
    SCROLL_W = 8
    selected = pyqtSignal(int)  # run_id

    def __init__(self, parent=None):
        super().__init__(parent)
        self._runs = []
        self._selected: Optional[int] = None
        self._threshold_ms = 40000
        self._offset = 0  # first visible row
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

    def set_data(self, runs: list, selected: Optional[int], threshold_s: int) -> None:
        grew = len(runs) > len(self._runs)
        self._runs = list(reversed(runs))
        self._selected = selected
        self._threshold_ms = threshold_s * 1000
        if grew:
            self._offset = 0  # show the newest run
        self._clamp()
        self.update()

    def _visible_rows(self) -> int:
        return max(1, self.height() // self.ROW_H)

    def _total_rows(self) -> int:
        return (len(self._runs) + self.COLS - 1) // self.COLS

    def _clamp(self) -> None:
        self._offset = max(0, min(self._offset, self._total_rows() - self._visible_rows()))

    def _col_width(self) -> float:
        return (self.width() - self.SCROLL_W) / self.COLS

    def resizeEvent(self, event):
        self._clamp()
        super().resizeEvent(event)

    def wheelEvent(self, event):
        steps = -event.angleDelta().y() // 120 or (-1 if event.angleDelta().y() > 0 else 1)
        self._offset += steps
        self._clamp()
        self.update()

    def mousePressEvent(self, event):
        col = int(event.x() // self._col_width())
        row = int(event.y() // self.ROW_H)
        if col >= self.COLS or row >= self._visible_rows():
            return
        index = (self._offset + row) * self.COLS + col
        if index < len(self._runs):
            run_id = self._runs[index].run_id
            self.selected.emit(run_id)

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.TextAntialiasing)
        w, cw = self.width(), self._col_width()

        if not self._runs:
            p.setFont(theme.text_font(15, theme.QFont.Medium))
            p.setPen(QColor(C.INK_3))
            p.drawText(QRectF(20, 0, w - 20, self.ROW_H), Qt.AlignVCenter, "Noch kein Lauf in dieser Übung")
            return

        num_font = theme.display_font(18, theme.QFont.Medium)
        time_font = theme.display_font(25, theme.QFont.Bold)
        tag_font = theme.text_font(13, theme.QFont.Bold)
        num_fm, time_fm = QFontMetricsF(num_font), QFontMetricsF(time_font)
        baseline = (self.ROW_H + time_fm.capHeight()) / 2
        rows = self._visible_rows()
        filled = min(rows, self._total_rows() - self._offset)

        for r in range(filled):
            top = r * self.ROW_H
            for c in range(self.COLS):
                index = (self._offset + r) * self.COLS + c
                if index < len(self._runs):
                    self._paint_cell(p, self._runs[index], QRectF(c * cw, top, cw, self.ROW_H),
                                     num_font, num_fm, time_font, time_fm, tag_font, baseline)
            p.setPen(QPen(QColor(C.RULE), 1))
            p.drawLine(QPointF(0, top + self.ROW_H - 0.5), QPointF(w - self.SCROLL_W, top + self.ROW_H - 0.5))

        p.drawLine(QPointF(cw - 0.5, 0), QPointF(cw - 0.5, filled * self.ROW_H))

        total = self._total_rows()
        if total > rows:
            track = QRectF(w - 5, 0, 4, rows * self.ROW_H)
            p.fillRect(track, QColor(C.RULE))
            thumb_h = track.height() * rows / total
            thumb_y = track.height() * self._offset / total
            p.fillRect(QRectF(track.x(), thumb_y, 4, thumb_h), QColor(C.INK_2))

    def _paint_cell(self, p, run: RunRow, rect: QRectF, num_font, num_fm, time_font, time_fm,
                    tag_font, baseline) -> None:
        is_sel = run.run_id == self._selected
        if is_sel:
            p.fillRect(rect.adjusted(0, 0, -1, -1), QColor(C.INK))
        over = run.duration_ms > self._threshold_ms
        marker = C.BLUE if run.penalty else (C.RED if over else C.GREEN)
        p.fillRect(QRectF(rect.x(), rect.y() + 6, 4, rect.height() - 12), QColor(marker))

        x, y = rect.x(), rect.y() + baseline
        p.setFont(num_font)
        p.setPen(QColor(C.ON_DARK_2 if is_sel else C.INK_3))
        draw_tabular(p, num_fm, f"{run.run_id:02d}", x + 16, y)
        p.setFont(time_font)
        p.setPen(QColor(C.ON_DARK if is_sel else C.INK))
        draw_tabular(p, time_fm, format_time(run.duration_ms), x + 50, y)

        if run.penalty:
            tag = QRectF(rect.right() - 32, rect.y() + 7, 20, rect.height() - 14)
            p.fillRect(tag, QColor(C.BLUE))
            p.setFont(tag_font)
            p.setPen(QColor(C.ON_DARK))
            p.drawText(tag, Qt.AlignCenter, "F")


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
