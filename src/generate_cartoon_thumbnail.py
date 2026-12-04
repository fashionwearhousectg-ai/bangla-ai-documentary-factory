#!/usr/bin/env python3
"""Create a polished, story-specific 16:9 YouTube thumbnail."""
import json, math
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H=1280,720
doc=json.loads(Path("output/cartoon.json").read_text(encoding="utf-8"))
im=Image.new("RGB",(W,H)); px=im.load()
for y in range(H):
    for x in range(W):
        glow=max(0,1-math.sqrt(((x-930)/850)**2+((y-230)/650)**2))
        px[x,y]=(int(9+25*glow),int(20+55*glow),int(48+90*glow))
# Soft cinematic light behind the characters
glow=Image.new("RGBA",(W,H),(0,0,0,0)); gd=ImageDraw.Draw(glow)
gd.ellipse((650,25,1320,690),fill=(255,185,75,75))
glow=glow.filter(ImageFilter.GaussianBlur(55)); im=Image.alpha_composite(im.convert("RGBA"),glow)
d=ImageDraw.Draw(im)
# Dynamic diagonal accents and foreground ground
d.polygon([(0,590),(1280,460),(1280,720),(0,720)],fill=(20,75,76,255))
d.ellipse((720,520,1400,830),fill=(38,112,83,255))
# Character silhouettes and faces with clear depth
def character(x,base,shirt,scale=1):
    shadow=Image.new("RGBA",(W,H),(0,0,0,0)); sd=ImageDraw.Draw(shadow)
    sd.ellipse((x-95*scale,base-12,x+95*scale,base+20),fill=(0,0,0,100))
    shadow=shadow.filter(ImageFilter.GaussianBlur(12)); im.alpha_composite(shadow)
    q=ImageDraw.Draw(im)
    q.rounded_rectangle((x-76*scale,base-195*scale,x+76*scale,base+5),radius=int(32*scale),fill=shirt,outline=(255,255,255,220),width=4)
    q.ellipse((x-57*scale,base-315*scale,x+57*scale,base-195*scale),fill=(245,194,150),outline=(55,40,35),width=5)
    q.arc((x-56*scale,base-320*scale,x+56*scale,base-210*scale),180,355,fill=(45,35,30),width=16)
    q.ellipse((x-22*scale,base-265*scale,x-10*scale,base-248*scale),fill=(30,30,30))
    q.ellipse((x+10*scale,base-265*scale,x+22*scale,base-248*scale),fill=(30,30,30))
    q.arc((x-17*scale,base-245*scale,x+17*scale,base-220*scale),5,170,fill=(125,45,45),width=4)
character(875,635,(35,105,210),1.05)
character(1080,635,(245,190,45),.95)
# Large title typography with readable dark backing
font_path="/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf"
title_font=ImageFont.truetype(font_path,64)
small_font=ImageFont.truetype(font_path,25)
d=ImageDraw.Draw(im)
d.rounded_rectangle((48,72,745,570),radius=34,fill=(5,14,32,205),outline=(255,210,120,180),width=3)
title=doc.get("title","বাংলা কার্টুন গল্প").strip()
# Wrap the title to 2-3 lines based on character count
words=title.split(); lines=[]; line=""
for word in words:
    candidate=(line+" "+word).strip()
    if len(candidate)>17 and line: lines.append(line); line=word
    else: line=candidate
if line: lines.append(line)
lines=lines[:3]
y=180 if len(lines)==1 else 145
for part in lines:
    d.text((95,y),part,font=title_font,fill=(255,231,155),stroke_width=2,stroke_fill=(25,25,35))
    y+=88
d.rounded_rectangle((95,465,395,520),radius=22,fill=(225,91,57))
d.text((245,492),"নতুন 2D কার্টুন গল্প",font=small_font,fill=(255,255,255),anchor="mm")
Path("output/thumbnail.jpg").parent.mkdir(exist_ok=True)
im.convert("RGB").save("output/thumbnail.jpg",quality=96,optimize=True)
print("PRO_THUMBNAIL_READY output/thumbnail.jpg")
