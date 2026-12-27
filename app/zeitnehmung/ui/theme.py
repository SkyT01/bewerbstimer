"""Visual constants: light, high-contrast theme for outdoor use in sunlight.

Design rules: flat surfaces, hairline rules instead of cards, square corners,
colour only where it carries meaning (rating, state). No gradients or shadows
(they cost CPU on the Pi 2B and add nothing).
"""

from pathlib import Path

from PyQt5.QtGui import QFont, QFontDatabase

FONT_DIR = Path(__file__).resolve().parents[3] / "assets" / "fonts"


class C:
    """Colour palette (hex strings, usable in QSS and QColor)."""

    BG = "#F3F2EE"        # warm off-white, less glare than pure white
    SURFACE = "#FFFFFF"
    INK = "#111111"
    INK_2 = "#4F4D48"
    INK_3 = "#8A8780"
    RULE = "#D3D1CA"
    RULE_STRONG = "#111111"
    RED = "#C8102E"       # signal red: stop, over target, live
    GREEN = "#0A7A3C"
    BLUE = "#1B4FC4"      # penalty marking
    AMBER = "#F2A900"     # start command playing
    ON_DARK = "#FFFFFF"
    ON_DARK_2 = "#A9A7A0"


# Family preference: bundled Barlow first, then Mac preview fallbacks, then Pi defaults.
_DISPLAY_FAMILIES = ["Barlow Semi Condensed", "DIN Condensed", "DejaVu Sans Condensed"]
_TEXT_FAMILIES = ["Barlow", "DIN Alternate", "DejaVu Sans"]

_loaded = False
_display_family = "Sans Serif"
_text_family = "Sans Serif"


def load_fonts() -> None:
    """Register bundled fonts once and pick the best available families."""
    global _loaded, _display_family, _text_family
    if _loaded:
        return
    if FONT_DIR.is_dir():
        for path in sorted(FONT_DIR.glob("*.ttf")):
            QFontDatabase.addApplicationFont(str(path))
    available = set(QFontDatabase().families())
    _display_family = next((f for f in _DISPLAY_FAMILIES if f in available), "Sans Serif")
    _text_family = next((f for f in _TEXT_FAMILIES if f in available), "Sans Serif")
    _loaded = True


def display_font(px: int, weight: int = QFont.Bold) -> QFont:
    """Condensed face for numbers and big labels."""
    load_fonts()
    font = QFont(_display_family)
    font.setPixelSize(px)
    font.setWeight(weight)
    return font


def text_font(px: int, weight: int = QFont.DemiBold, spacing: float = 0.0) -> QFont:
    """Face for captions and buttons; spacing in percent letter-spacing."""
    load_fonts()
    font = QFont(_text_family)
    font.setPixelSize(px)
    font.setWeight(weight)
    if spacing:
        font.setLetterSpacing(QFont.PercentageSpacing, 100.0 + spacing)
    return font


def families() -> tuple:
    load_fonts()
    return _display_family, _text_family


def apply_app_style(app) -> None:
    """Fusion style with a fixed light palette, so the OS theme (e.g. macOS dark mode) cannot leak in."""
    from PyQt5.QtGui import QColor, QPalette
    app.setStyle("Fusion")
    pal = QPalette()
    for role, value in (
        (QPalette.Window, C.BG), (QPalette.Base, C.SURFACE), (QPalette.WindowText, C.INK),
        (QPalette.Text, C.INK), (QPalette.ButtonText, C.INK), (QPalette.Button, C.SURFACE),
        (QPalette.Highlight, C.INK), (QPalette.HighlightedText, C.ON_DARK),
    ):
        pal.setColor(role, QColor(value))
    app.setPalette(pal)
