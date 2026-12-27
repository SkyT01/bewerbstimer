"""Partial repaint of the big time: the update region must cover every changed pixel."""

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
pytest.importorskip("PyQt5")

from PyQt5.QtCore import QPoint, QRect  # noqa: E402
from PyQt5.QtGui import QColor, QImage, QRegion  # noqa: E402
from PyQt5.QtWidgets import QApplication, QWidget  # noqa: E402

from zeitnehmung.ui.theme import C  # noqa: E402
from zeitnehmung.ui.view_model import format_time  # noqa: E402
from zeitnehmung.ui.widgets import TimeDisplay  # noqa: E402

NO_BG = QWidget.RenderFlags(QWidget.DrawChildren)   # background comes from the parent


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def full_image(w, text):
    w._text = text
    img = QImage(w.size(), QImage.Format_ARGB32)
    img.fill(QColor(C.BG))
    w.render(img, QPoint(0, 0), QRegion(), NO_BG)
    return img


def changed_columns(a: QImage, b: QImage):
    """x range of all differing pixels, or None if the images are equal."""
    xs = [x for x in range(a.width()) for y in range(0, a.height(), 2) if a.pixel(x, y) != b.pixel(x, y)]
    return (min(xs), max(xs)) if xs else None


def make_display():
    w = TimeDisplay()
    w.resize(596, 300)
    regions = []
    w.update = lambda *args: regions.append(args[0] if args else None)
    return w, regions


def test_update_region_covers_all_changed_pixels(qapp):
    w, regions = make_display()
    w._text = "0,00"
    steps = [format_time(ms) for ms in list(range(0, 1500, 33)) + [9_990, 10_000, 59_990, 61_230]]
    for old, new in zip(steps, steps[1:]):
        if old == new:
            continue
        before = full_image(w, old)
        after = full_image(w, new)
        w._text = old
        regions.clear()
        w.set_time(new, C.INK)
        rect = regions[-1]
        if rect is None:          # full repaint (length changed)
            continue
        cols = changed_columns(before, after)
        assert cols is not None
        assert rect.left() <= cols[0] and cols[1] <= rect.right(), f"{old} -> {new}: {cols} not in {rect}"


def test_partial_region_is_small_for_hundredths(qapp):
    w, regions = make_display()
    w.set_time("12,34", C.INK)   # length change from "0,00": full repaint
    assert regions[-1] is None
    w.set_time("12,35", C.INK)
    assert isinstance(regions[-1], QRect)
    assert regions[-1].width() < w.width() / 2


def test_colour_change_repaints_everything(qapp):
    w, regions = make_display()
    w.set_time("0,00", C.INK_3)
    assert regions[-1] is None
