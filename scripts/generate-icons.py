#!/usr/bin/env python3
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)
IVORY=(248,243,232,255); NAVY=(23,33,45,255); GOLD=(224,196,126,255); GOLD_DARK=(197,166,108,255)
emoji_paths=[Path("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"),Path("/usr/share/fonts/truetype/noto/NotoEmoji-Regular.ttf")]
emoji_path=next((p for p in emoji_paths if p.exists()),None)
font_path=Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
if not emoji_path or not font_path.exists(): raise SystemExit("Required Noto emoji / DejaVu fonts missing")

def build_crest(size=512):
    scale=size/512
    img=Image.new("RGBA",(size,size),(0,0,0,0)); d=ImageDraw.Draw(img)
    def xy(box): return tuple(round(v*scale) for v in box)
    d.ellipse(xy((24,24,488,488)),fill=NAVY,outline=GOLD,width=max(2,round(5*scale)))
    d.ellipse(xy((38,38,474,474)),outline=GOLD_DARK,width=max(2,round(2*scale)))
    d.ellipse(xy((70,70,442,442)),outline=(197,166,108,150),width=max(1,round(scale)))
    ef=ImageFont.truetype(str(emoji_path),109)
    tmp=Image.new("RGBA",(420,260),(0,0,0,0)); ImageDraw.Draw(tmp).text((0,0),"🦅",font=ef,embedded_color=True)
    b=tmp.getbbox()
    if not b: raise SystemExit("Eagle glyph unavailable")
    glyph=tmp.crop(b);\n    target=(round(190*scale),round(170*scale))\n    factor=min(target[0]/glyph.width,target[1]/glyph.height)\n    glyph=glyph.resize((max(1,round(glyph.width*factor)),max(1,round(glyph.height*factor))),Image.Resampling.LANCZOS)
    img.alpha_composite(glyph,((size-glyph.width)//2,round(95*scale)))
    d=ImageDraw.Draw(img)
    def centered(label, y, px, fill, spacing=0):
        f=ImageFont.truetype(str(font_path),max(6,round(px*scale)))
        bb=d.textbbox((0,0),label,font=f); x=(size-(bb[2]-bb[0]))//2
        d.text((x,round(y*scale)),label,font=f,fill=fill,stroke_width=0)
    centered("THE EAGLE ACADEMY",300,22,GOLD)
    centered("LEARN · EVOLVE · CONQUER",342,13,GOLD_DARK)
    return img

crest=build_crest()
tile=Image.new("RGBA",(512,512),IVORY); tile.alpha_composite(crest)
tile.save(ASSETS/"aitos-eagle.png")
tile.save(ASSETS/"aitos-eagle.ico",format="ICO",sizes=[(256,256),(128,128),(64,64),(48,48),(32,32),(16,16)])
res=ROOT/"android/app/src/main/res"
for density,size in {"mdpi":48,"hdpi":72,"xhdpi":96,"xxhdpi":144,"xxxhdpi":192}.items():
    folder=res/("mipmap-"+density); folder.mkdir(parents=True,exist_ok=True)
    small=tile.resize((size,size),Image.Resampling.LANCZOS)
    small.save(folder/"ic_launcher.png"); small.save(folder/"ic_launcher_round.png")
fd=res/"drawable-nodpi"; fd.mkdir(parents=True,exist_ok=True); crest.save(fd/"aitos_eagle_foreground.png")
ad=res/"mipmap-anydpi-v26"; ad.mkdir(parents=True,exist_ok=True)
xml='<?xml version="1.0" encoding="utf-8"?>\n<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\n<background android:drawable="@color/aitos_icon_background" />\n<foreground android:drawable="@drawable/aitos_eagle_foreground" />\n</adaptive-icon>\n'
for name in ("ic_launcher.xml","ic_launcher_round.xml"): (ad/name).write_text(xml,encoding="utf-8")
vals=res/"values"; vals.mkdir(parents=True,exist_ok=True)
(vals/"aitos_icon_background.xml").write_text('<?xml version="1.0" encoding="utf-8"?>\n<resources><color name="aitos_icon_background">#F8F3E8</color></resources>\n',encoding="utf-8")
print("Generated circular THE EAGLE ACADEMY crest with motto.")
