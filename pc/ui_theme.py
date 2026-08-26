"""Voicing - UI design tokens.

Warm-dark palette aligned with the Android Flutter theme (app_theme.dart) so
both ends read as one product. Kept deliberately small and dependency-free.
"""
from PyQt5.QtGui import QColor, QFont, QFontDatabase


class Theme:
    # ------------------------------------------------------------------ #
    # Brand
    # ------------------------------------------------------------------ #
    PRIMARY = QColor(0xD9, 0x77, 0x57)     # #D97757 warm orange (Android primary)
    PRIMARY_HEX = "#D97757"
    SUCCESS = QColor(0x5C, 0xB8, 0x7A)     # #5CB87A success green (Android success)
    SUCCESS_HEX = "#5CB87A"

    # ------------------------------------------------------------------ #
    # Surfaces
    # ------------------------------------------------------------------ #
    # Warm charcoal menu / QR dialog background (was neutral rgb(32,32,32)).
    SURFACE_QSS = "rgba(38, 34, 30, 245)"
    SURFACE = QColor(38, 34, 30, 245)
    BORDER_QSS = "rgba(255, 255, 255, 0.08)"
    QR_PAPER = QColor("#FFFFFF")           # QR white card, unchanged

    # ------------------------------------------------------------------ #
    # Text
    # ------------------------------------------------------------------ #
    TEXT = QColor(0xEC, 0xEC, 0xEC)
    TEXT_QSS = "#ECECEC"
    TEXT_HINT = QColor(0x8A, 0x87, 0x84)

    # ------------------------------------------------------------------ #
    # Item effects
    # ------------------------------------------------------------------ #
    HOVER_BG = QColor(255, 255, 255, 16)
    PRESS_BG = QColor(255, 255, 255, 26)

    # ------------------------------------------------------------------ #
    # Toggle capsule
    # ------------------------------------------------------------------ #
    TOGGLE_TRACK_OFF = QColor(255, 255, 255, 34)
    TOGGLE_TRACK_ON = PRIMARY
    TOGGLE_KNOB = QColor(255, 255, 255, 245)


_FAMILY_CACHE: dict = {}


def _first_available_family(family_list: str):
    """Resolve the QSS-style font stack to the first family present on this OS.

    Cached per stack string: the font-database enumeration is expensive and the
    stack never changes within a process, so it must run at most once.
    """
    if family_list in _FAMILY_CACHE:
        return _FAMILY_CACHE[family_list]
    families = set(QFontDatabase().families())
    resolved = None
    for raw in family_list.split(","):
        name = raw.strip().strip("'\"").strip()
        if name and name in families:
            resolved = name
            break
    _FAMILY_CACHE[family_list] = resolved
    return resolved


def menu_label_font(family_list: str) -> QFont:
    """Menu row label: 13px medium, full-hinting for crisper text on Windows."""
    font = QFont()
    font.setPixelSize(13)
    font.setWeight(QFont.Medium)
    font.setHintingPreference(QFont.PreferFullHinting)
    resolved = _first_available_family(family_list)
    if resolved:
        font.setFamily(resolved)
    return font


def qr_title_font(family_list: str) -> QFont:
    """QR dialog title: 14px semibold with slight letter-spacing."""
    font = QFont()
    font.setPixelSize(14)
    font.setWeight(QFont.DemiBold)
    font.setHintingPreference(QFont.PreferFullHinting)
    font.setLetterSpacing(QFont.AbsoluteSpacing, 0.4)
    resolved = _first_available_family(family_list)
    if resolved:
        font.setFamily(resolved)
    return font