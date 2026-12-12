#!/usr/bin/env python3
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

IVORY = (248, 243, 232, 255)
NAVY = (23, 33, 45, 255)
GOLD = (224, 196, 126, 255)
GOLD_DARK = (197, 166, 108, 255)
EMOJI_FONTS = [
    Path("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"),
    Path("/usr/share/fonts/truetype/noto/NotoEmoji-Regular.ttf"),
]
emoji_path = next((p for p in EMOJI_FONTS if p.exists()), None)
if not emoji_path:
    raise SystemExit("Noto emoji font missing")
text_font_path = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
if not text_font_path.exists():
    raise SystemExit("DejaVu Sans Bold font missing")

def make_crest(size=512):
    scale = size / 512
    fg = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(fg)
    def box(v):
        return tuple(round(x * scale) for x in v)
    # The circular academy seal follows the .academy-crest / .academy-crest-inner design.
    d.ellipse(box((66, 66, 446, 446)), fill=NAVY, outline=GOLD, width=max(2, round(3 * scale)))
    d.ellipse(box((82, 82, 430, 430)), outline=GOLD_DARK, width=max(2, round(2 * scale)))
    emoji_size = max(18, round(210 * scale))
    emoji_font = ImageFont.truetype(str(emoji_path), emoji_size)
    tmp = Image.new("RGBA", (emoji_size * 2, emoji_size * 2), (0, 0, 0, 0))
    ImageDraw.Draw(tmp).text((0, 0), "🦅", font=emoji_font, embedded_color=True)
    bbox = tmp.getbbox()
    if not bbox:
        raise SystemExit("Eagle glyph could not be rendered")
    glyph = tmp.crop(bbox)
    max_w, max_h = round(190 * scale), round(190 * scale)
    glyph.thumbnail((max_w, max_h), Image.Resampling.LANCZOS)
    fg.alpha_composite(glyph, ((size - glyph.width) // 2, round(105 * scale)))
    draw = ImageDraw.Draw(fg)
    f1 = ImageFont.truetype(str(text_font_path), max(8, round(19 * scale)))
    f2 = ImageFont.truetype(str(text_font_path), max(7, round(13 * scale)))
    for label, font, y, fill in [
        ("AI-TOS", f1, 325, GOLD),
        ("ACADEMY", f2, 355, GOLD_DARK),
    ]:
        bb = draw.textbbox((0, 0), label, font=font)
        x = (size - (bb[2] - bb[0])) // 2
        draw.text((x, round(y * scale)), label, font=font, fill=fill)
    return fg

crest = make_crest(512)
icon = Image.new("RGBA", (512, 512), IVORY)
icon.alpha_composite(crest)
icon.save(ASSETS / "aitos-eagle.png")
icon.save(ASSETS / "aitos-eagle.ico", format="ICO", sizes=[(256,256),(128,128),(64,64),(48,48),(32,32),(16,16)])

res = ROOT / "android/app/src/main/res"
for density, size in {"mdpi":48,"hdpi":72,"xhdpi":96,"xxhdpi":144,"xxxhdpi":192}.items():
    folder = res / ("mipmap-" + density)
    folder.mkdir(parents=True, exist_ok=True)
    small = icon.resize((size, size), Image.Resampling.LANCZOS)
    small.save(folder / "ic_launcher.png")
    small.save(folder / "ic_launcher_round.png")

fd = res / "drawable-nodpi"
fd.mkdir(parents=True, exist_ok=True)
crest.save(fd / "aitos_eagle_foreground.png")
ad = res / "mipmap-anydpi-v26"
ad.mkdir(parents=True, exist_ok=True)
xml = '<?xml version="1.0" encoding="utf-8"?>\\n<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\\n<background android:drawable="@color/aitos_icon_background" />\\n<foreground android:drawable="@drawable/aitos_eagle_foreground" />\\n</adaptive-icon>\\n'
for name in ("ic_launcher.xml", "ic_launcher_round.xml"):
    (ad / name).write_text(xml, encoding="utf-8")
vals = res / "values"
vals.mkdir(parents=True, exist_ok=True)
(vals / "aitos_icon_background.xml").write_text('<?xml version="1.0" encoding="utf-8"?>\\n<resources><color name="aitos_icon_background">#F8F3E8</color></resources>\\n', encoding="utf-8")
print("Generated circular AI-TOS Academy eagle crest launcher icon.")
