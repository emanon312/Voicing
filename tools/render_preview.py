"""Render a contact sheet of all menu glyphs + toggle states for visual review.
"""
import os
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pc"))

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor, QPainter, QPixmap
from PyQt5.QtWidgets import QApplication

import ui_icons
from ui_theme import Theme

app = QApplication.instance() or QApplication([])

keys = ui_icons.GLYPH_KEYS
labels = ["toggle OFF", "toggle ON"] + list(keys)
toggles = [False, True]

cell = 48
cols = 4
rows = (len(labels) + cols - 1) // cols
sheet = QPixmap(cell * cols, cell * rows)
sheet.fill(QColor(38, 34, 30))

painter = QPainter(sheet)
painter.setRenderHint(QPainter.Antialiasing, True)

for i, label in enumerate(labels):
    x = (i % cols) * cell
    y = (i // cols) * cell
    if label.startswith("toggle"):
        checked = toggles[i]
        pix = ui_icons.make_toggle_pixmap(checked)
        painter.drawPixmap(
            int(x + (cell - 60) // 2),
            int(y + (cell - 32) // 2),
            pix,
        )
    else:
        icon = ui_icons.make_menu_icon(label)
        out = icon.pixmap(32, 32)
        painter.drawPixmap(int(x + (cell - 32) // 2), int(y + (cell - 32) // 2), out)

painter.end()
out_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.environ.get("TEMP", "."), "icons_preview.png")
sheet.save(out_path)
print("saved:", out_path, sheet.width(), "x", sheet.height())