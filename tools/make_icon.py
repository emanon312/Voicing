"""Regenerate the Voicing app icon (warm-dark + warm-orange voice glyph).

Writes the same 1024x1024 PNG to both the PC and Android asset paths so the
two ends share one brand mark. The old icon was navy + cyan/blue; this one
matches the Android theme's warm-dark + primary #D97757.

Usage:
    .venv\\Scripts\\python tools\\make_icon.py [--dry-run]
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
OUT_PATHS = [
    ROOT / "pc" / "assets" / "icon_1024.png",
    ROOT / "android" / "voice_coding" / "assets" / "icons" / "icon_1024.png",
]
ICO_PATH = ROOT / "pc" / "assets" / "icon.ico"  # used by pyinstaller --icon for the Windows EXE

BG = "#241F1C"          # deep warm charcoal (outer canvas)
BADGE = "#2B2421"       # slightly lifted circular badge
MIC = "#D97757"         # warm orange primary
WAVE = "#F3E4D4"        # warm off-white waveform bars


def make_icon(size: int = 1024) -> Image.Image:
    img = Image.new("RGBA", (size, size), BG + "FF")
    s = size / 1024.0
    draw = ImageDraw.Draw(img)

    def box(b):
        return [v * s for v in b]

    def rr(b, radius):
        draw.rounded_rectangle(box(b), radius=radius * s, fill=fill_color)

    fill_color = MIC + "FF"

    # Circular badge
    draw.ellipse([0, 0, size, size], fill=BADGE + "FF")

    # Microphone: capsule + stem + base bar (center x ~369 on the grid)
    rr((259, 314, 479, 544), 110)
    rr((359, 544, 429, 664), 18)
    rr((299, 664, 489, 710), 23)

    # Sound-wave bars (right side, tallest in the middle)
    fill_color = WAVE + "FF"
    for bar in ((579, 424, 625, 574), (649, 314, 695, 574), (719, 504, 765, 574)):
        rr(bar, 23)

    return img


def main():
    dry = "--dry-run" in sys.argv
    icon = make_icon()
    for path in OUT_PATHS:
        if dry:
            print(f"would write: {path}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            icon.save(path, format="PNG")
            print(f"wrote: {path} ({icon.size[0]}x{icon.size[1]})")
    if dry:
        print(f"would write: {ICO_PATH}")
    else:
        ICO_PATH.parent.mkdir(parents=True, exist_ok=True)
        icon.save(
            ICO_PATH,
            format="ICO",
            sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)],
        )
        print(f"wrote: {ICO_PATH}")


if __name__ == "__main__":
    main()