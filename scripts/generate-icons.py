#!/usr/bin/env python3
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math
ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/"assets"; ASSETS.mkdir(parents=True,exist_ok=True)
emoji=next((p for p in [Path("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"),Path("/usr/share/fonts/truetype/noto/NotoEmoji-Regular.ttf")] if p.exists()),None)
if not emoji: raise SystemExit("Noto emoji font missing")
S=512
def build():
 img=Image.new("RGBA",(S,S),(12,17,25,255))
 sh=Image.new("RGBA",(S,S),(0,0,0,0)); ImageDraw.Draw(sh).ellipse((45,54,467,476),fill=(0,0,0,190))
 img=Image.alpha_composite(img,sh.filter(ImageFilter.GaussianBlur(22)))
 orb=Image.new("RGBA",(S,S),(0,0,0,0)); px=orb.load()
 for y in range(S):
  for x in range(S):
   dx=x-256;dy=y-256;dist=math.hypot(dx,dy)
   if dist<=211:
    t=dist/211; light=max(0,1-math.hypot(x-176,y-132)/245); edge=max(0,(t-.72)/.28)
    px[x,y]=(min(255,int(255-62*edge+18*light)),min(255,int(198-111*edge+34*light)),min(255,int(62-42*edge+16*light)),255)
 img=Image.alpha_composite(img,orb)
 d=ImageDraw.Draw(img);d.ellipse((45,45,467,467),outline=(255,225,145,255),width=8);d.ellipse((54,54,458,458),outline=(150,91,16,255),width=3)
 shine=Image.new("RGBA",(S,S),(0,0,0,0));sd=ImageDraw.Draw(shine);sd.arc((78,72,434,428),190,285,fill=(255,246,204,190),width=13)
 img=Image.alpha_composite(img,shine.filter(ImageFilter.GaussianBlur(2)))
 f=ImageFont.truetype(str(emoji),109); layer=Image.new("RGBA",(320,240),(0,0,0,0));ImageDraw.Draw(layer).text((0,0),"🦅",font=f,embedded_color=True)
 glyph=layer.crop(layer.getbbox());scale=min(330/glyph.width,300/glyph.height)
 glyph=glyph.resize((round(glyph.width*scale),round(glyph.height*scale)),Image.Resampling.LANCZOS)
 alpha=glyph.getchannel("A");shadow=Image.new("RGBA",glyph.size,(30,16,0,0));shadow.putalpha(alpha.filter(ImageFilter.GaussianBlur(8)))
 pos=((S-glyph.width)//2,(S-glyph.height)//2);img.alpha_composite(shadow,(pos[0]+3,pos[1]+8));img.alpha_composite(glyph,pos)
 return img
icon=build();icon.save(ASSETS/"aitos-eagle.png");icon.save(ASSETS/"aitos-eagle.ico",format="ICO",sizes=[(256,256),(128,128),(64,64),(48,48),(32,32),(16,16)])
res=ROOT/"android/app/src/main/res"
for density,size in {"mdpi":48,"hdpi":72,"xhdpi":96,"xxhdpi":144,"xxxhdpi":192}.items():
 folder=res/("mipmap-"+density);folder.mkdir(parents=True,exist_ok=True);small=icon.resize((size,size),Image.Resampling.LANCZOS);small.save(folder/"ic_launcher.png");small.save(folder/"ic_launcher_round.png")
fd=res/"drawable-nodpi";fd.mkdir(parents=True,exist_ok=True);icon.save(fd/"aitos_eagle_foreground.png")
ad=res/"mipmap-anydpi-v26";ad.mkdir(parents=True,exist_ok=True)
xml='<?xml version="1.0" encoding="utf-8"?>\\n<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">\\n<background android:drawable="@color/aitos_icon_background" />\\n<foreground android:drawable="@drawable/aitos_eagle_foreground" />\\n</adaptive-icon>\\n'
for n in ("ic_launcher.xml","ic_launcher_round.xml"):(ad/n).write_text(xml,encoding="utf-8")
v=res/"values";v.mkdir(parents=True,exist_ok=True);(v/"aitos_icon_background.xml").write_text('<?xml version="1.0" encoding="utf-8"?>\\n<resources><color name="aitos_icon_background">#0C1119</color></resources>\\n',encoding="utf-8")
print("Generated text-free 3D gold sphere and large eagle emoji.")
