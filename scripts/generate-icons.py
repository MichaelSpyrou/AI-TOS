#!/usr/bin/env python3
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/"assets"; ASSETS.mkdir(parents=True,exist_ok=True)
BG=(248,243,232,255); GOLD=(190,148,65,255); LIGHT=(224,194,128,255)
fonts=[Path("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"),Path("/usr/share/fonts/truetype/noto/NotoEmoji-Regular.ttf")]
font_path=next((x for x in fonts if x.exists()),None)
if not font_path: raise SystemExit("Noto emoji font missing")
font=ImageFont.truetype(str(font_path),109)
tmp=Image.new("RGBA",(160,160),(0,0,0,0)); ImageDraw.Draw(tmp).text((8,0),"🦅",font=font,embedded_color=True)
glyph=tmp.crop(tmp.getbbox()); glyph.thumbnail((226,226),Image.Resampling.LANCZOS)
fg=Image.new("RGBA",(512,512),(0,0,0,0)); d=ImageDraw.Draw(fg)
d.rounded_rectangle((91,91,421,421),radius=76,outline=GOLD,width=11)
d.rounded_rectangle((105,105,407,407),radius=65,outline=LIGHT,width=3)
fg.alpha_composite(glyph,((512-glyph.width)//2,(512-glyph.height)//2))
icon=Image.new("RGBA",(512,512),BG); icon.alpha_composite(fg)
icon.save(ASSETS/"aitos-eagle.png")
icon.save(ASSETS/"aitos-eagle.ico",format="ICO",sizes=[(256,256),(128,128),(64,64),(48,48),(32,32),(16,16)])
res=ROOT/"android/app/src/main/res"
for density,size in {"mdpi":48,"hdpi":72,"xhdpi":96,"xxhdpi":144,"xxxhdpi":192}.items():
 folder=res/("mipmap-"+density); folder.mkdir(parents=True,exist_ok=True)
 small=icon.resize((size,size),Image.Resampling.LANCZOS)
 small.save(folder/"ic_launcher.png"); small.save(folder/"ic_launcher_round.png")
fd=res/"drawable-nodpi"; fd.mkdir(parents=True,exist_ok=True); fg.save(fd/"aitos_eagle_foreground.png")
ad=res/"mipmap-anydpi-v26"; ad.mkdir(parents=True,exist_ok=True)
xml='<?xml version="1.0" encoding="utf-8"?>\n<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n<background android:drawable="@color/aitos_icon_background" />\n<foreground android:drawable="@drawable/aitos_eagle_foreground" />\n</adaptive-icon>\n'
for name in ("ic_launcher.xml","ic_launcher_round.xml"): (ad/name).write_text(xml,encoding="utf-8")
vals=res/"values"; vals.mkdir(parents=True,exist_ok=True)
(vals/"aitos_icon_background.xml").write_text('<?xml version="1.0" encoding="utf-8"?>\n<resources><color name="aitos_icon_background">#F8F3E8</color></resources>\n',encoding="utf-8")
print("Ivory/gold eagle launcher icon generated")
