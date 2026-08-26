"""Voicing - inline vector icons and the capsule toggle.

All glyphs are painted with QPainter (no external icon assets / font files),
kept light: each menu row draws a 16px@(1x/2x/3x) monochrome glyph, and toggle
rows render a small capsule switch (warm orange when on).

Coordinate model: glyphs are authored on a 16x16 logical grid and scaled to the
destination device pixel size. DPR-aware pixmaps keep them crisp on HiDPI.
"""
import math

from PyQt5.QtCore import QPointF, QRectF, Qt
from PyQt5.QtGui import (
    QColor,
    QIcon,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QPolygonF,
)
from PyQt5.QtWidgets import QApplication

from ui_theme import Theme

# --------------------------------------------------------------------------- #
# Glyph definitions (16x16 logical grid)
# --------------------------------------------------------------------------- #
PEN = 1.3  # base stroke width on the 16-unit grid


def _pts_pair(cx, cy, r, a_deg):
    """Point on a circle in screen coords (y down); a_deg increases CCW visually."""
    rad = math.radians(a_deg)
    return QPointF(cx + r * math.cos(rad), cy - r * math.sin(rad))


def _arc_points(cx, cy, r, a0, a1, steps=24):
    """Sample an arc from a0 to a1 degrees (CCW positive, visual)."""
    pts = []
    for i in range(steps + 1):
        t = a0 + (a1 - a0) * i / steps
        pts.append(_pts_pair(cx, cy, r, t))
    return pts


def _arrowhead(painter, tip, tangent_angle, head_len):
    """Two short lines from `tip` along tangent_angle ± 150 deg."""
    for sign in (1, -1):
        pt = _pts_pair(tip.x(), tip.y(), head_len, tangent_angle + 150 * sign)
        painter.drawLine(tip, pt)


def _stroke(painter, path, color, k):
    pen = QPen(color, max(1.0, PEN * k))
    pen.setCapStyle(Qt.RoundCap)
    pen.setJoinStyle(Qt.RoundJoin)
    painter.setPen(pen)
    painter.setBrush(Qt.NoBrush)
    painter.drawPath(path)


def _fill_rect(painter, color, k, x, y, w, h, radius=0.0):
    painter.setPen(Qt.NoPen)
    painter.setBrush(color)
    painter.drawRoundedRect(QRectF(x * k, y * k, w * k, h * k), radius * k, radius * k)


# --------------------------------------------------------------------------- #
# Glyph painters (each draws on a logical 16x16 grid scaled by k)
# --------------------------------------------------------------------------- #
def _draw_qr(painter, color, k):
    path = QPainterPath()
    path.addRoundedRect(QRectF(3.0 * k, 3.0 * k, 10.0 * k, 10.0 * k), 1.5 * k, 1.5 * k)
    _stroke(painter, path, color, k)
    # Three QR finder markers, kept inside the 3..13 logical frame.
    _fill_rect(painter, color, k, 4.2, 4.2, 2.4, 2.4)
    _fill_rect(painter, color, k, 9.4, 4.2, 2.4, 2.4)
    _fill_rect(painter, color, k, 4.2, 9.4, 2.4, 2.4)


def _draw_sync(painter, color, k):
    r = 4.4 * k
    cx = cy = 8.0 * k
    for a0, a1 in ((20.0, 150.0), (200.0, 330.0)):
        pts = _arc_points(cx, cy, r, a0, a1)
        path = QPainterPath(pts[0])
        for p in pts[1:]:
            path.lineTo(p)
        _stroke(painter, path, color, k)
        # arrowhead tangent at the end (CCW direction = (-sin, -cos))
        rad = math.radians(a1)
        tip = pts[-1]
        tangent = math.degrees(math.atan2(-math.cos(rad), -math.sin(rad)))
        _arrowhead(painter, tip, tangent, 1.6 * k)


def _draw_keyboard(painter, color, k):
    path = QPainterPath()
    path.addRoundedRect(QRectF(2.2 * k, 5.6 * k, 11.6 * k, 4.9 * k), 1.2 * k, 1.2 * k)
    _stroke(painter, path, color, k)
    for gy in (7.05, 9.05):
        for gx in (4.1, 6.3, 8.5, 10.7):
            _fill_rect(painter, color, k, gx - 0.6, gy - 0.6, 1.2, 1.2, 0.6)


def _draw_power(painter, color, k):
    cx = cy = 8.0 * k
    r = 4.5 * k
    # ring with a gap across the top (60..120 deg region excluded)
    pts = _arc_points(cx, cy, r, 120.0, 420.0)
    path = QPainterPath(pts[0])
    for p in pts[1:]:
        path.lineTo(p)
    _stroke(painter, path, color, k)
    # stem rising from the gap
    stem = QPainterPath(QPointF(cx, 1.9 * k))
    stem.lineTo(cx, 4.05 * k)
    _stroke(painter, stem, color, k)


def _draw_log(painter, color, k):
    path = QPainterPath()
    path.moveTo(4.6 * k, 2.6 * k)
    path.lineTo(8.9 * k, 2.6 * k)
    path.lineTo(12.0 * k, 5.7 * k)
    path.lineTo(12.0 * k, 13.2 * k)
    path.lineTo(4.6 * k, 13.2 * k)
    path.closeSubpath()
    _stroke(painter, path, color, k)
    fold = QPainterPath(QPointF(8.9 * k, 2.6 * k))
    fold.lineTo(8.9 * k, 5.7 * k)
    fold.lineTo(12.0 * k, 5.7 * k)
    _stroke(painter, fold, color, k)
    for y in (8.4, 10.6):
        line = QPainterPath(QPointF(6.3 * k, y * k))
        line.lineTo(10.5 * k, y * k)
        _stroke(painter, line, color, k)


def _draw_exit(painter, color, k):
    # door + arrow exiting right
    door = QPainterPath()
    door.addRoundedRect(QRectF(3.0 * k, 3.0 * k, 5.8 * k, 10.0 * k), 1.0 * k, 1.0 * k)
    _stroke(painter, door, color, k)
    _fill_rect(painter, color, k, 6.9, 7.5, 0.9, 0.9, 0.5)  # doorknob
    shaft = QPainterPath(QPointF(8.8 * k, 8.0 * k))
    shaft.lineTo(12.4 * k, 8.0 * k)
    _stroke(painter, shaft, color, k)
    tip = QPointF(12.4 * k, 8.0 * k)
    _arrowhead(painter, tip, 180.0, 1.7 * k)


_GLYPHS = {
    "qr": _draw_qr,
    "sync": _draw_sync,
    "paste": _draw_keyboard,
    "power": _draw_power,
    "log": _draw_log,
    "exit": _draw_exit,
}

GLYPH_KEYS = tuple(_GLYPHS)


# --------------------------------------------------------------------------- #
# Public helpers
# --------------------------------------------------------------------------- #
def current_dpr(screen=None) -> float:
    if screen is not None:
        return screen.devicePixelRatio()
    app = QApplication.instance()
    if app is not None:
        screen = app.primaryScreen()
        if screen is not None:
            return screen.devicePixelRatio()
    return 1.0


def make_menu_icon(kind: str, color: QColor = None, dpr: float = None) -> QIcon:
    """Return a DPR-aware QIcon for one menu glyph (logical 16x16)."""
    color = color or Theme.TEXT
    dpr = dpr if dpr else current_dpr()
    logical = 16
    device = int(logical * max(1.0, dpr))
    pix = QPixmap(device, device)
    pix.setDevicePixelRatio(max(1.0, dpr))
    pix.fill(Qt.transparent)
    painter = QPainter(pix)
    painter.setRenderHint(QPainter.Antialiasing, True)
    k = device / 16.0
    painter.translate(0, 0)
    _GLYPHS[kind](painter, color, k)
    painter.end()
    icon = QIcon()
    icon.addPixmap(pix)
    return icon


def make_toggle_pixmap(checked: bool, color: QColor = None, dpr: float = None) -> QPixmap:
    """Draw the warm-orange capsule switch (logical 30x16)."""
    color = color or Theme.PRIMARY
    dpr = dpr if dpr else current_dpr()
    lw, lh = 30, 16
    device_w, device_h = int(lw * max(1.0, dpr)), int(lh * max(1.0, dpr))
    pix = QPixmap(device_w, device_h)
    pix.setDevicePixelRatio(max(1.0, dpr))
    pix.fill(Qt.transparent)

    painter = QPainter(pix)
    painter.setRenderHint(QPainter.Antialiasing, True)
    scale = max(1.0, dpr)
    track_y = 2.0 * scale
    track_h = 12.0 * scale

    # track
    painter.setPen(Qt.NoPen)
    if checked:
        painter.setBrush(Theme.TOGGLE_TRACK_ON)
    else:
        painter.setBrush(Theme.TOGGLE_TRACK_OFF)
    painter.drawRoundedRect(QRectF(0.0, track_y, lw * scale, track_h), track_h / 2.0, track_h / 2.0)

    # knob
    knob_r = 5.0 * scale
    center_x = ((22.0 if checked else 8.0)) * scale
    center_y = 8.0 * scale
    painter.setBrush(Theme.TOGGLE_KNOB)
    painter.drawEllipse(QPointF(center_x, center_y), knob_r, knob_r)
    painter.end()
    return pix