#!/usr/bin/env python3
"""Render the standalone 🦅 emoji as a transparent Android and Windows app icon."""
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
glyph_canvas = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
ImageDraw.Draw(glyph_canvas).text((8, 0), "🦅", font=font, embedded_color=True)
bbox = glyph_canvas.getbbox()
if not bbox:
    raise SystemExit("Eagle emoji glyph could not be rendered by the installed emoji font")
glyph = glyph_canvas.crop(bbox)

# The glyph occupies at most the 66% adaptive-icon safe zone. The canvas remains transparent.
icon = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
glyph.thumbnail((330, 330), Image.Resampling.LANCZOS)
icon.alpha_composite(glyph, ((512 - glyph.width) // 2, (512 - glyph.height) // 2))

icon.save(ASSETS / "aitos-eagle.png")
icon.save(ASSETS / "aitos-eagle.ico", format="ICO",
          sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])

android_res = ROOT / "android" / "app" / "src" / "main" / "res"
for density, size in {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}.items():
    folder = android_res / f"mipmap-{density}"
    folder.mkdir(parents=True, exist_ok=True)
    scaled = icon.resize((size, size), Image.Resampling.LANCZOS)
    scaled.save(folder / "ic_launcher.png")
    scaled.save(folder / "ic_launcher_round.png")

# Keep the adaptive foreground in drawable-nodpi. Do NOT reference @mipmap/ic_launcher
# from ic_launcher.xml: that name resolves to the adaptive icon itself and causes recursion.
foreground_dir = android_res / "drawable-nodpi"
foreground_dir.mkdir(parents=True, exist_ok=True)
icon.save(foreground_dir / "aitos_eagle_foreground.png")

adaptive = android_res / "mipmap-anydpi-v26"
adaptive.mkdir(parents=True, exist_ok=True)
adaptive_xml = (
    '<?xml version="1.0" encoding="utf-8"?>\n'
    '<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n'
    '    <background android:drawable="@android:color/transparent" />\n'
    '    <foreground android:drawable="@drawable/aitos_eagle_foreground" />\n'
    '</adaptive-icon>\n'
)
for name in ("ic_launcher.xml", "ic_launcher_round.xml"):
    (adaptive / name).write_text(adaptive_xml, encoding="utf-8")

print("Rendered transparent standalone 🦅 icon with a non-recursive adaptive-icon foreground.")
