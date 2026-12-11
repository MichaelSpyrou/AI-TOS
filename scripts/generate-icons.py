#!/usr/bin/env python3
"""Render the standalone 🦅 emoji as a transparent app icon."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)
FONT_CANDIDATES = [
    Path("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"),
    Path("/usr/share/fonts/truetype/noto/NotoEmoji-Regular.ttf"),
]
font_path = next((p for p in FONT_CANDIDATES if p.exists()), None)
if font_path is None:
    raise SystemExit("Noto Color Emoji font not found; install fonts-noto-color-emoji")
font = ImageFont.truetype(str(font_path), 109)
glyph = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
draw = ImageDraw.Draw(glyph)
draw.text((8, 0), "🦅", font=font, embedded_color=True)
bbox = glyph.getbbox()
if not bbox:
    raise SystemExit("Eagle emoji glyph could not be rendered by the installed emoji font")
glyph = glyph.crop(bbox)
# Keep the glyph inside the adaptive-icon safe zone; no tile, border, or background.
icon = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
glyph.thumbnail((390, 390), Image.Resampling.LANCZOS)
icon.alpha_composite(glyph, ((512 - glyph.width) // 2, (512 - glyph.height) // 2))
master = ASSETS / "aitos-eagle.png"
icon.save(master)
icon.save(ASSETS / "aitos-eagle.ico", format="ICO", sizes=[(256,256),(128,128),(64,64),(48,48),(32,32),(16,16)])

android_res = ROOT / "android" / "app" / "src" / "main" / "res"
for density, size in {"mdpi":48,"hdpi":72,"xhdpi":96,"xxhdpi":144,"xxxhdpi":192}.items():
    folder = android_res / f"mipmap-{density}"
    folder.mkdir(parents=True, exist_ok=True)
    scaled = icon.resize((size,size), Image.Resampling.LANCZOS)
    scaled.save(folder / "ic_launcher.png")
    scaled.save(folder / "ic_launcher_round.png")
adaptive = android_res / "mipmap-anydpi-v26"
adaptive.mkdir(parents=True, exist_ok=True)
for name in ("ic_launcher.xml", "ic_launcher_round.xml"):
    (adaptive / name).write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
        '    <background android:drawable="@android:color/transparent" />\n'
        '    <foreground android:drawable="@mipmap/ic_launcher" />\n'
        '</adaptive-icon>\n', encoding="utf-8")
print("Rendered transparent standalone 🦅 icon and Android adaptive launcher resources.")
