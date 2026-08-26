"""Render the tray menu and QR dialog to PNGs for visual review.

Usage:
    QT_PLUGIN_PATH=<...> .venv\\Scripts\\python tools\\ui_preview.py [out_dir]
"""
import os
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pc"))

from PyQt5.QtCore import QRect
from PyQt5.QtWidgets import QApplication

import voice_coding

app = QApplication.instance() or QApplication([])
out_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(os.environ.get("TEMP", "."))

# --- tray menu ---
menu = voice_coding.ModernMenuWidget()
menu.adjustSize()
menu.setFixedWidth(menu.sizeHint().width())

# preview a hover highlight on the second row
for key, item in (("hover", menu.sync_btn),):
    item._hovered = True
    item.update()

menu.move(0, 0)
menu.show()
app.processEvents()
menu_png = out_dir / "ui_menu.png"
menu.grab().save(str(menu_png))
menu.hide()

# hover the QR row instead, to also see the icon brightening on a live row
menu.qr_btn._hovered = True
menu.qr_btn.update()
menu.show()
app.processEvents()
menu_hover_png = out_dir / "ui_menu_hover.png"
menu.grab().save(str(menu_hover_png))
menu.hide()

# --- QR dialog ---
dialog = voice_coding.QRCodeDialog()
dialog._populate_content()
dialog.setGeometry(QRect(0, 0, dialog.DIALOG_WIDTH, dialog.DIALOG_HEIGHT))
dialog.show()
app.processEvents()
qr_png = out_dir / "ui_qr_dialog.png"
dialog.grab().save(str(qr_png))
dialog.hide()

# --- tray icon states (as composited by ModernTrayIcon) ---
if os.environ.get("UI_SKIP_TRAY") != "1":
    tray = voice_coding.ModernTrayIcon()
    for key in ("normal", "paused"):
        try:
            tray._current_icon_key = None
            voice_coding.state.sync_enabled = key != "paused"
            tray.update_icon(None, dim=False)
            app.processEvents()
            icon_png = out_dir / f"ui_tray_{key}.png"
            tray.icon().pixmap(64, 64).save(str(icon_png))
        except Exception as exc:  # tray host may be unavailable offscreen
            print(f"tray {key} skipped: {exc}")

print("saved:", menu_png, menu_hover_png, qr_png)