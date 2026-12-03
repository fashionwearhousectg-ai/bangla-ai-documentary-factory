#!/usr/bin/env python3
"""Render a cinematic 2D underwater documentary preview with Pillow + FFmpeg."""
import argparse
import math
import os
import random
import subprocess
import sys
from PIL import Image, ImageDraw, ImageFont

def font_path():
    try:
        p = subprocess.check_output(
            ["fc-match", "-f", "%{file}", "Noto Sans Bengali"],
            text=True
        ).strip()
        if p and os.path.exists(p):
            return p
    except Exception:
        pass
    candidates = [
        "/usr/share/fonts/truetype/noto/NotoSansBengali-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansBengaliUI-Regular.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            return p
    raise RuntimeError("Noto Sans Bengali font not found")

def centered(draw, xy, text, font, fill, stroke_width=0, stroke_fill=(0,0,0)):
    draw.text(xy, text, font=font, fill=fill, anchor="mm",
              stroke_width=stroke_width, stroke_fill=stroke_fill)

def wrapped(draw, text, font, max_width):
    words, lines, line = text.split(), [], ""
    for word in words:
        test = (line + " " + word).strip()
        if draw.textbbox((0,0), test, font=font)[2] <= max_width:
            line = test
        else:
            if line: lines.append(line)
            line = word
    if line: lines.append(line)
    return lines

def make_font(path, size):
    return ImageFont.truetype(path, size=size)

def draw_gradient(w, h):
    im = Image.new("RGB", (w,h))
    px = im.load()
    for y in range(h):
        t = y / max(1,h-1)
        c = (int(4+2*t), int(28-18*t), int(57-28*t))
        for x in range(w):
            px[x,y] = c
    return im

def draw_earth(d, cx, cy, r, t):
    # Stylized 2D globe and simplified continents
    d.ellipse((cx-r+12,cy-r+16,cx+r+12,cy+r+16), fill=(0,8,20))
    d.ellipse((cx-r,cy-r,cx+r,cy+r), fill=(24,111,158), outline=(128,222,239), width=5)
    d.arc((cx-r+12,cy-r+12,cx+r-12,cy+r-12), 205, 335, fill=(176,235,239), width=3)
    # continent silhouettes
    d.polygon([(cx-r*.52,cy-r*.55),(cx-r*.12,cy-r*.68),(cx+r*.04,cy-r*.45),
               (cx-r*.08,cy-r*.18),(cx-r*.38,cy-r*.08),(cx-r*.58,cy-r*.28)], fill=(80,157,116))
    d.polygon([(cx+r*.12,cy-r*.22),(cx+r*.48,cy-r*.3),(cx+r*.62,cy-r*.02),
               (cx+r*.38,cy+r*.14),(cx+r*.26,cy+r*.5),(cx+r*.08,cy+r*.28)], fill=(80,157,116))
    d.polygon([(cx-r*.18,cy+r*.12),(cx+r*.02,cy+r*.22),(cx+r*.04,cy+r*.62),
               (cx-r*.12,cy+r*.78),(cx-r*.28,cy+r*.42)], fill=(80,157,116))
    # orbiting dots
    for i in range(3):
        a=t*1.2+i*2.1
        x=cx+math.cos(a)*(r+24); y=cy+math.sin(a)*(r+24)*.42
        d.ellipse((x-4,y-4,x+4,y+4), fill=(177,235,244))

def draw_submarine(d, x, y, scale, t):
    # Flat-design research submersible with animated search beams
    bob=math.sin(t*2.0)*5*scale
    x=int(x); y=int(y+bob)
    # searchlight cones
    cone=(x-12*scale,y+25*scale,x+200*scale,y+180*scale)
    d.polygon([(x+20*scale,y+20*scale),(x+180*scale,y+115*scale),(x+205*scale,y+190*scale)], fill=(42,126,157,38))
    # body and shadow
    d.ellipse((x-95*scale,y-35*scale,x+105*scale,y+42*scale), fill=(4,15,28))
    d.rounded_rectangle((x-92*scale,y-42*scale,x+92*scale,y+28*scale), radius=int(34*scale),
                        fill=(226,169,73), outline=(255,225,159), width=max(1,int(3*scale)))
    d.ellipse((x-15*scale,y-32*scale,x+48*scale,y+25*scale), fill=(22,89,119), outline=(186,237,243), width=max(1,int(4*scale)))
    d.ellipse((x-4*scale,y-22*scale,x+37*scale,y+15*scale), fill=(76,177,197))
    # top antenna and stabilizers
    d.line((x-35*scale,y-38*scale,x-42*scale,y-72*scale), fill=(230,222,193), width=max(2,int(4*scale)))
    d.line((x-42*scale,y-72*scale,x-22*scale,y-72*scale), fill=(230,222,193), width=max(2,int(4*scale)))
    d.polygon([(x-60*scale,y-30*scale),(x-100*scale,y-65*scale),(x-82*scale,y-12*scale)], fill=(195,130,54))
    # thruster bubbles
    for i in range(4):
        bx=x-110*scale-i*17*scale
        by=y+math.sin(t*4+i)*7*scale
        rr=(4+i%2*2)*scale
        d.ellipse((bx-rr,by-rr,bx+rr,by+rr), outline=(143,219,231), width=max(1,int(2*scale)))

def draw_scene(frame, w, h, duration, fontfile):
    t=frame/24.0
    p=t/max(duration,.01)
    im=draw_gradient(w,h).convert("RGBA")
    d=ImageDraw.Draw(im,"RGBA")
    title=make_font(fontfile, max(26,int(w*.035)))
    subtitle=make_font(fontfile, max(18,int(w*.021)))
    small=make_font(fontfile, max(15,int(w*.016)))

    # Soft light shafts and drifting particles
    for i in range(7):
        x=(i*223 + int(t*23))%(w+260)-130
        d.polygon([(x,0),(x+65,0),(x+220,h),(x+90,h)], fill=(54,154,187,12))
    rng=random.Random(18)
    for i in range(65):
        bx=(rng.randrange(w)+int(t*(8+i%4)))%w
        by=(rng.randrange(h)+int(t*(12+i%7)))%h
        rr=1+(i%3)
        d.ellipse((bx-rr,by-rr,bx+rr,by+rr), fill=(158,224,235,100))

    if p < .27:
        # Opening: the planet, then a push toward its ocean
        scale=min(1.0,.65+p*1.8)
        draw_earth(d,w*.5,h*.48, int(min(w,h)*.24*scale),t)
        centered(d,(w*.5,h*.13),"পৃথিবীর অজানা গভীরতা",title,(245,250,250,255),2,(0,20,35,255))
        centered(d,(w*.5,h*.86),"আমরা কি আমাদের মহাসাগরকে সত্যিই চিনি?",subtitle,(191,231,237,255))
    elif p < .58:
        # Ocean cross-section: surface above, dark zones below
        d.rectangle((0,int(h*.23),w,h), fill=(3,37,65,255))
        d.rectangle((0,int(h*.23),w,int(h*.30)), fill=(13,112,151,255))
        for i in range(9):
            yy=int(h*.24+i*8)
            d.arc((-100+int(t*30)%120,yy,w+100,yy+55),180,355,fill=(110,210,220,95),width=3)
        # layered depth bands
        for i,c in enumerate([(8,63,91,100),(4,40,70,120),(2,21,43,160)]):
            y0=int(h*(.38+i*.17))
            d.rectangle((0,y0,w,y0+int(h*.18)),fill=c)
        # surface glow
        d.ellipse((w*.62,-h*.1,w*1.15,h*.52),fill=(52,158,184,24))
        draw_submarine(d,w*(.18+p*.35),h*(.50+p*.34),.78,t)
        # downward depth scale
        d.line((w*.88,h*.34,w*.88,h*.88),fill=(135,214,226,160),width=3)
        for i,label in enumerate(["সূর্যালোকের অঞ্চল","অন্ধকারের শুরু","অতল গভীরতা"]):
            yy=h*(.40+i*.20)
            d.line((w*.86,yy,w*.90,yy),fill=(180,226,232,180),width=3)
            d.text((w*.91,yy),label,font=small,fill=(199,232,235,230),anchor="lm")
        centered(d,(w*.5,h*.12),"সূর্যের আলো যেখানে পৌঁছায় না",title,(246,250,250,255),2,(0,15,30,255))
    else:
        # Deep ocean floor with layered ridges and the ROV
        horizon=int(h*.69)
        d.polygon([(0,horizon+30),(w*.13,horizon-30),(w*.25,horizon+18),(w*.39,horizon-45),
                   (w*.53,horizon+15),(w*.69,horizon-60),(w*.82,horizon+5),(w,horizon-28),(w,h),(0,h)],
                  fill=(14,47,62,255))
        d.polygon([(0,horizon+85),(w*.2,horizon+35),(w*.38,horizon+72),(w*.55,horizon+22),
                   (w*.75,horizon+65),(w,horizon+20),(w,h),(0,h)], fill=(7,28,43,255))
        # geological cracks and mineral points
        for i in range(18):
            x=(i*83+int(t*11))%w
            y=horizon+25+(i*17)%100
            d.line((x,y,x+20,y+8),fill=(75,123,127,110),width=2)
        draw_submarine(d,w*(.48+math.sin(t*.24)*.06),h*.45,.95,t)
        # stylized deep-sea life
        for i in range(5):
            x=(i*241+int(t*13))%w
            y=h*.78+(i%2)*25
            d.ellipse((x,y,x+24,y+9),fill=(91,160,155,190))
            d.polygon([(x+3,y+4),(x-12,y-5),(x-9,y+12)],fill=(91,160,155,190))
        centered(d,(w*.5,h*.12),"অজানার দিকে এক অনুসন্ধান",title,(246,250,250,255),2,(0,15,30,255))

    # Lower-third documentary caption changes with the narration timeline
    captions=[
        ("মহাকাশের চেয়েও অজানা",0.00,.27),
        ("পৃথিবীর গভীর সমুদ্র এখনো রহস্যে ঘেরা",.27,.58),
        ("অন্ধকারেও চলছে জীবনের অনুসন্ধান",.58,1.01),
    ]
    for txt,a,b in captions:
        if a <= p < b:
            d.rounded_rectangle((w*.08,h*.84,w*.92,h*.95),radius=18,fill=(0,12,25,190),outline=(94,185,202,150),width=2)
            centered(d,(w*.5,h*.895),txt,subtitle,(244,250,250,255))
            break

    # vignette-like dark edge bands for a polished editorial frame
    d.rectangle((0,0,w,8),fill=(1,10,20,120))
    d.rectangle((0,h-8,w,h),fill=(1,10,20,150))
    return im.convert("RGB")

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--audio",required=True)
    ap.add_argument("--output",required=True)
    ap.add_argument("--fps",type=int,default=24)
    ap.add_argument("--width",type=int,default=1280)
    ap.add_argument("--height",type=int,default=720)
    args=ap.parse_args()
    probe=subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration",
                                   "-of","default=noprint_wrappers=1:nokey=1",args.audio],text=True)
    duration=float(probe.strip())
    total=max(1,math.ceil(duration*args.fps))
    fontfile=font_path()
    os.makedirs(os.path.dirname(args.output) or ".",exist_ok=True)
    temp=args.output+".silent.mp4"
    cmd=["ffmpeg","-y","-f","rawvideo","-vcodec","rawvideo","-pix_fmt","rgb24",
         "-s",f"{args.width}x{args.height}","-r",str(args.fps),"-i","-","-an",
         "-c:v","libx264","-preset","ultrafast","-crf","19","-pix_fmt","yuv420p",temp]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for frame in range(total):
            im=draw_scene(frame,args.width,args.height,duration,fontfile)
            proc.stdin.write(im.tobytes())
            if frame % (args.fps*10)==0:
                print(f"Rendered {frame}/{total} frames",flush=True)
        proc.stdin.close()
        code=proc.wait()
        if code: raise RuntimeError(f"FFmpeg video encoding failed: {code}")
    except Exception:
        if proc.poll() is None: proc.kill()
        raise
    subprocess.run(["ffmpeg","-y","-i",temp,"-i",args.audio,"-map","0:v:0","-map","1:a:0",
                    "-c:v","copy","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",
                    args.output],check=True)
    os.remove(temp)
    print(f"Created 2D preview: {args.output} ({duration:.1f}s)",flush=True)

if __name__=="__main__":
    main()
