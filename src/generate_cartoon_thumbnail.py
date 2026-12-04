#!/usr/bin/env python3
import json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
W,H=1280,720
doc=json.loads(Path("output/cartoon.json").read_text(encoding="utf-8"))
im=Image.new("RGB",(W,H),(35,80,125)); d=ImageDraw.Draw(im)
for y in range(H):
    c=(int(35+45*y/H),int(80+30*y/H),int(125+40*y/H))
    d.line((0,y,W,y),fill=c)
# Reuse the recurring cast from the episode.
for x,shirt in [(300,(35,105,210)),(640,(245,190,45)),(980,(45,135,85))]:
    d.ellipse((x-65,190,x+65,320),fill=(245,196,151),outline=(40,40,40),width=5)
    d.rounded_rectangle((x-90,315,x+90,650),radius=35,fill=shirt,outline=(30,30,30),width=5)
    d.ellipse((x-28,240,x-10,258),fill=(20,20,20)); d.ellipse((x+10,240,x+28,258),fill=(20,20,20))
font_path="/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf"
font=ImageFont.truetype(font_path,66)
small=ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoSansBengali-Regular.ttf",30)
d.rounded_rectangle((35,25,1245,170),radius=28,fill=(8,20,38),outline=(255,220,120),width=5)
title=doc["title"][:32]
d.text((640,95),title,font=font,fill=(255,240,150),anchor="mm",stroke_width=2,stroke_fill=(0,0,0))
d.rounded_rectangle((390,585,890,690),radius=22,fill=(8,20,38),outline=(255,255,255),width=3)
d.text((640,635),"বাংলা 2D কার্টুন গল্প",font=small,fill="white",anchor="mm")
Path("output/thumbnail.jpg").parent.mkdir(exist_ok=True)
im.save("output/thumbnail.jpg",quality=94)
print("THUMBNAIL_READY output/thumbnail.jpg")
