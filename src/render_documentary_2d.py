#!/usr/bin/env python3
"""Full-length, scene-matched 2D motion documentary renderer."""
import argparse
import math
import os
import random
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W, H = 1280, 720
FPS = 20
SCENE_TITLES = [
    "পৃথিবীর অজানা গভীরতা",
    "আলোর শেষ সীমার নিচে",
    "মারিয়ানা খাদ: পৃথিবীর গভীরতম স্থান",
    "সমুদ্রের নিচে লুকানো পর্বতমালা",
    "অন্ধকারে জীবনের নিজস্ব শক্তি",
    "গভীর সমুদ্র অনুসন্ধানের প্রযুক্তি",
    "আমাদের নীল গ্রহের অজানা অধ্যায়",
]
SCENE_KICKERS = [
    "THE LAST FRONTIER",
    "INTO THE DEEP",
    "CHALLENGER DEEP",
    "MID-OCEAN RIDGE",
    "LIFE WITHOUT SUNLIGHT",
    "MAPPING THE UNKNOWN",
    "ONE OCEAN, ONE PLANET",
]
CAPTIONS = [
    "চাঁদের মানচিত্র আছে, সমুদ্রের গভীরতা এখনো অজানা",
    "সূর্যালোকহীন এক বিশাল জগৎ",
    "এভারেস্ট ডুবিয়েও তলদেশ ছোঁয়া যাবে না",
    "৬৫,০০০ কিলোমিটার দীর্ঘ পানির নিচের পর্বতমালা",
    "সূর্য ছাড়াই বেঁচে থাকা এক বিস্ময়কর বাস্তুতন্ত্র",
    "সোনার ও স্বয়ংক্রিয় ডুবোজাহাজের অনুসন্ধান",
    "সমুদ্রকে জানা মানে পৃথিবীকে জানা",
]

def get_font_file():
    candidates = [
        "/usr/share/fonts/truetype/noto/NotoSansBengali-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansBengaliUI-Regular.ttf",
        "/usr/share/fonts/truetype/noto/NotoSansBengali-VF.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            return p
    p = subprocess.check_output(["fc-match","-f","%{file}","Noto Sans Bengali"],text=True).strip()
    if not p or not os.path.exists(p):
        raise RuntimeError("Noto Sans Bengali font not found")
    return p

def F(path, size):
    return ImageFont.truetype(path, size=size)

def text_center(d, xy, value, font, fill, stroke=0):
    d.text(xy, value, font=font, fill=fill, anchor="mm",
           stroke_width=stroke, stroke_fill=(0,8,20,220))

def rounded(d, box, radius, fill, outline=None, width=1):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)

def bg(t, scene):
    # Efficient vertical gradient; avoids per-pixel Python loops on every frame.
    top = (3, 16, 35)
    bottom = (3, 43 + (scene % 3)*3, 63 + (scene % 2)*8)
    im = Image.new("RGB", (W, H), top)
    d = ImageDraw.Draw(im)
    for y in range(H):
        p = y / max(1, H - 1)
        c = tuple(int(top[k] * (1-p) + bottom[k] * p) for k in range(3))
        d.line((0, y, W, y), fill=c)
    return im.convert("RGBA")

def particles(d,t,seed=22,count=70):
    rng=random.Random(seed)
    for i in range(count):
        x=(rng.random()*W + t*(7+i%5)*(-1 if i%2 else 1))%W
        y=(rng.random()*H + t*(5+i%4))%H
        r=1+(i%3)
        d.ellipse((x-r,y-r,x+r,y+r),fill=(155,220,235,65+(i%4)*18))

def light_rays(d,t):
    for i in range(6):
        x=(i*250 + math.sin(t*.15+i)*35)%1500-100
        d.polygon([(x,0),(x+48,0),(x+330,H),(x+170,H)],fill=(70,174,202,10))

def globe(d,cx,cy,r,t):
    d.ellipse((cx-r+12,cy-r+18,cx+r+12,cy+r+18),fill=(0,5,17,180))
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(16,92,139,255),outline=(133,221,235,255),width=4)
    # latitude / longitude grid
    for q in [-.65,-.32,0,.32,.65]:
        yy=cy+q*r
        half=r*math.sqrt(1-q*q)
        d.arc((cx-half,yy-r*.22,cx+half,yy+r*.22),0,360,fill=(103,190,208,100),width=2)
    d.arc((cx-r*.58,cy-r,cx+r*.58,cy+r),70,290,fill=(120,206,221,100),width=2)
    d.polygon([(cx-r*.55,cy-r*.46),(cx-r*.16,cy-r*.63),(cx+r*.03,cy-r*.39),
               (cx-r*.08,cy-r*.13),(cx-r*.38,cy-r*.05),(cx-r*.62,cy-r*.26)],fill=(76,151,112,255))
    d.polygon([(cx+r*.08,cy-r*.22),(cx+r*.48,cy-r*.33),(cx+r*.62,cy-r*.03),
               (cx+r*.34,cy+r*.18),(cx+r*.26,cy+r*.53),(cx+r*.07,cy+r*.27)],fill=(76,151,112,255))
    d.polygon([(cx-r*.2,cy+r*.14),(cx+r*.01,cy+r*.23),(cx+r*.04,cy+r*.62),
               (cx-r*.11,cy+r*.78),(cx-r*.29,cy+r*.41)],fill=(76,151,112,255))
    # orbit
    a=t*.42
    ox=cx+math.cos(a)*(r+32); oy=cy+math.sin(a)*(r+32)*.35
    d.ellipse((ox-7,oy-7,ox+7,oy+7),fill=(244,195,107,255))

def moon_map(d,t):
    # orbital moon + cartographic contour arcs
    cx,cy=930,330
    d.ellipse((cx-126,cy-126,cx+126,cy+126),fill=(174,184,194,255),outline=(230,236,241,255),width=3)
    rng=random.Random(7)
    for i in range(26):
        x=cx+rng.randint(-105,105); y=cy+rng.randint(-105,105); r=rng.randint(7,24)
        if (x-cx)**2+(y-cy)**2 < 115**2:
            d.ellipse((x-r,y-r,x+r,y+r),fill=(140,151,165,90))
    for r in [160,195,230]:
        d.arc((cx-r,cy-r,cx+r,cy+r),190,350,fill=(104,194,219,100),width=2)
    d.line((160,500,760,500),fill=(93,174,195,120),width=2)
    for i in range(9):
        x=170+i*65
        d.line((x,490,x,510),fill=(93,174,195,150),width=2)

def ocean_cross_section(d,t):
    # bright surface and increasingly dark depth bands
    d.rectangle((0,150,W,215),fill=(16,111,150,255))
    for i in range(5):
        y=164+i*10
        d.arc((-180+int(t*24)%100,y,W+160,y+60),180,350,fill=(119,220,231,130),width=3)
    bands=[(220,340,(9,76,112,255)),(340,470,(5,48,79,255)),(470,610,(3,28,55,255)),(610,720,(2,15,33,255))]
    for y0,y1,c in bands:
        d.rectangle((0,y0,W,y1),fill=c)
    for x in range(80,1250,160):
        d.line((x,235,x+math.sin(t+x)*30,690),fill=(58,138,162,24),width=2)
    # sun rays fade with depth
    for i in range(7):
        x=80+i*190
        d.polygon([(x,145),(x+30,145),(x+180,510),(x+100,510)],fill=(126,216,224,18))
    # floating plankton
    particles(d,t,31,95)

def submarine(d,x,y,s,t):
    y += math.sin(t*2.1)*6*s
    # lamp beam
    d.polygon([(x+42*s,y+12*s),(x+330*s,y+100*s),(x+350*s,y+220*s)],fill=(91,185,205,26))
    d.polygon([(x+42*s,y+12*s),(x+330*s,y+100*s),(x+350*s,y+220*s)],outline=(103,201,218,55))
    # stabilizers and hull
    d.polygon([(x-48*s,y-12*s),(x-115*s,y-55*s),(x-95*s,y+15*s)],fill=(168,119,54,255))
    d.rounded_rectangle((x-90*s,y-42*s,x+110*s,y+42*s),radius=int(38*s),
                        fill=(213,155,69,255),outline=(255,220,153,255),width=max(2,int(4*s)))
    d.ellipse((x-12*s,y-31*s,x+53*s,y+32*s),fill=(14,74,103,255),outline=(192,235,238,255),width=max(2,int(4*s)))
    d.ellipse((x+1*s,y-19*s,x+40*s,y+20*s),fill=(74,173,190,255))
    d.line((x-40*s,y-39*s,x-48*s,y-80*s),fill=(218,222,214,255),width=max(2,int(4*s)))
    d.line((x-48*s,y-80*s,x-23*s,y-80*s),fill=(218,222,214,255),width=max(2,int(4*s)))
    # manipulator
    d.line((x+82*s,y+24*s,x+133*s,y+72*s,x+171*s,y+54*s),fill=(197,204,202,255),width=max(3,int(6*s)))
    # bubble trail
    for i in range(6):
        bx=x-115*s-i*19*s; by=y+math.sin(t*3+i)*8*s
        d.ellipse((bx-4*s,by-4*s,bx+4*s,by+4*s),outline=(157,225,234,190),width=2)

def fish(d,x,y,t,scale=1,color=(89,172,175,220)):
    x += math.sin(t*.8+y)*14
    d.ellipse((x,y,x+55*scale,y+22*scale),fill=color)
    d.polygon([(x+6*scale,y+11*scale),(x-18*scale,y-4*scale),(x-16*scale,y+26*scale)],fill=color)
    d.ellipse((x+42*scale,y+7*scale,x+47*scale,y+12*scale),fill=(235,247,242,255))

def scene_art(scene,t,d):
    if scene==0:
        globe(d,350,350,220,t)
        moon_map(d,t)
        d.line((600,340,760,340),fill=(116,206,222,180),width=2)
        d.polygon([(748,330),(765,340),(748,350)],fill=(116,206,222,180))
        rounded(d,(760,530,1150,595),16,(5,28,48,210),(87,173,193,130),2)
        text_center(d,(955,562),"মানচিত্র বনাম অজানা",F(FONT,27),(233,246,247,255))
    elif scene==1:
        ocean_cross_section(d,t)
        submarine(d,360+math.sin(t*.2)*55,450,.88,t)
        for i in range(6):
            fish(d,750+i*72,340+(i%3)*55,t+i,.7)
        # depth ruler
        d.line((1120,235,1120,635),fill=(148,217,227,190),width=3)
        for i,label in enumerate(["০ মি","২০০ মি","১,০০০ মি","৪,০০০ মি","৬,০০০ মি"]):
            y=240+i*95
            d.line((1105,y,1135,y),fill=(148,217,227,200),width=3)
            d.text((1142,y),label,font=F(FONT,19),fill=(208,236,239,230),anchor="lm")
    elif scene==2:
        # trench profile and Everest scale comparison
        d.polygon([(0,310),(160,330),(300,340),(420,590),(540,650),(680,590),(820,365),(1000,320),(1280,300),(1280,720),(0,720)],fill=(14,62,81,255))
        d.polygon([(0,385),(200,390),(360,470),(470,650),(610,690),(760,650),(900,470),(1080,390),(1280,365),(1280,720),(0,720)],fill=(4,28,49,255))
        # measurement line and Everest silhouette
        d.line((610,150,610,625),fill=(244,192,104,220),width=3)
        for yy in range(160,630,55):
            d.line((598,yy,622,yy),fill=(244,192,104,190),width=2)
        d.polygon([(940,540),(980,470),(1005,500),(1035,420),(1060,485),(1100,540)],fill=(151,175,182,255))
        d.line((1020,410,1020,280),fill=(250,221,162,200),width=2)
        rounded(d,(870,230,1190,280),12,(4,20,37,210),(241,187,93,150),2)
        text_center(d,(1030,255),"এভারেস্টের উচ্চতা",F(FONT,22),(248,224,174,255))
        submarine(d,400,420,.52,t)
        rounded(d,(70,560,420,635),15,(2,18,35,210),(92,180,197,130),2)
        text_center(d,(245,598),"প্রায় ১১ কিলোমিটার গভীর",F(FONT,25),(237,247,247,255))
    elif scene==3:
        # tectonic plates pulling apart; ridge rises in the middle
        d.rectangle((0,440,W,H),fill=(5,30,48,255))
        d.polygon([(0,470),(250,470),(430,555),(560,490),(640,410),(710,490),(850,555),(1030,470),(1280,470),(1280,720),(0,720)],fill=(28,74,85,255))
        d.polygon([(0,560),(300,555),(470,635),(610,540),(670,480),(740,540),(900,635),(1120,555),(1280,560),(1280,720),(0,720)],fill=(10,39,55,255))
        # magma seam
        d.polygon([(610,720),(625,545),(655,465),(680,545),(700,720)],fill=(194,91,55,190))
        for i in range(8):
            y=500+i*22
            d.arc((580,y,730,y+65),190,350,fill=(243,164,93,110),width=3)
        # arrows tectonic plates
        d.line((250,365,480,365),fill=(244,191,102,230),width=5)
        d.polygon([(465,350),(490,365),(465,380)],fill=(244,191,102,230))
        d.line((1030,365,800,365),fill=(244,191,102,230),width=5)
        d.polygon([(815,350),(790,365),(815,380)],fill=(244,191,102,230))
        for i in range(5):
            fish(d,120+i*220,290+(i%2)*38,t+i,.45,(105,176,176,180))
        rounded(d,(390,170,890,235),16,(2,19,35,210),(105,185,201,130),2)
        text_center(d,(640,202),"নতুন সমুদ্রতল তৈরি হচ্ছে",F(FONT,28),(244,247,243,255))
    elif scene==4:
        # black smoker chimneys + plumes + tube worms
        d.rectangle((0,510,W,H),fill=(9,33,43,255))
        d.polygon([(0,585),(220,540),(410,590),(630,530),(840,590),(1050,545),(1280,580),(1280,720),(0,720)],fill=(17,53,58,255))
        for x,y,h in [(450,535,175),(600,530,240),(770,545,165)]:
            d.polygon([(x-24,y),(x-18,y-h*.72),(x-7,y-h),(x+7,y-h),(x+20,y-h*.7),(x+28,y)],fill=(55,72,72,255),outline=(129,149,139,255))
            for i in range(9):
                px=x+math.sin(t*1.1+i)*42
                py=y-h+((i*29+int(t*18))%150)
                rr=5+(i%3)*3
                d.ellipse((px-rr,py-rr,px+rr,py+rr),fill=(80,113,119,24))
        # hydrothermal plume
        for i in range(28):
            x=600+math.sin(t*.9+i*.7)* (18+i*2)
            y=290-((i*23+int(t*35))%180)
            rr=5+(i%5)*3
            d.ellipse((x-rr,y-rr,x+rr,y+rr),fill=(161,175,174,35))
        # tube worms
        for i in range(12):
            x=330+i*45
            height=65+(i%4)*18
            d.line((x,600,x+math.sin(t+i)*5,600-height),fill=(219,133,106,255),width=8)
            d.ellipse((x-7,600-height-8,x+9,600-height+8),fill=(242,171,131,255))
        rounded(d,(70,175,450,240),14,(2,18,32,210),(115,190,198,130),2)
        text_center(d,(260,207),"৩০০°C-এরও বেশি তাপ",F(FONT,27),(249,211,162,255))
    elif scene==5:
        # sonar mapping + autonomous underwater vehicle
        d.rectangle((0,485,W,H),fill=(7,33,54,255))
        # seafloor contours
        for i in range(8):
            yy=490+i*27
            d.arc((60,yy-70,1250,yy+100),190,350,fill=(78,155,176,65),width=2)
        # sonar rings
        cx,cy=440,360
        pulse=(t*75)%260
        for r in [70+pulse*.25,135+pulse*.45,205+pulse*.7]:
            d.arc((cx-r,cy-r,cx+r,cy+r),205,335,fill=(87,216,207,125),width=3)
        # AUV
        d.rounded_rectangle((cx-85,cy-28,cx+100,cy+30),radius=24,fill=(220,162,76,255),outline=(255,221,160,255),width=3)
        d.ellipse((cx+35,cy-19,cx+73,cy+19),fill=(25,100,125,255),outline=(177,229,235,255),width=3)
        d.polygon([(cx-80,cy),(cx-125,cy-30),(cx-120,cy+30)],fill=(165,124,65,255))
        # map grid and track
        for x in range(760,1190,55):
            d.line((x,180,x,570),fill=(67,154,166,55),width=1)
        for y in range(190,570,48):
            d.line((750,y,1200,y),fill=(67,154,166,55),width=1)
        pts=[(800,470),(875,415),(950,445),(1030,335),(1130,370)]
        d.line(pts,fill=(240,188,100,230),width=4)
        for x,y in pts:
            d.ellipse((x-6,y-6,x+6,y+6),fill=(255,220,145,255))
        rounded(d,(790,125,1170,180),12,(2,18,33,215),(93,184,194,135),2)
        text_center(d,(980,152),"SONAR • AUV • 3D MAP",F(FONT,22),(224,243,240,255))
    elif scene==6:
        # closing planet, ocean arcs and horizon
        globe(d,640,365,235,t)
        for i in range(4):
            r=270+i*35
            d.arc((640-r,365-r*.55,640+r,365+r*.55),195,345,fill=(108,203,217,95-i*14),width=3)
        # rising light horizon
        d.ellipse((250,560,1030,820),fill=(18,91,117,55))
        for i in range(9):
            x=130+i*130
            d.arc((x,560,x+180,660),190,350,fill=(130,210,218,45),width=2)

def draw_frame(scene,local_t,duration,fontfile,global_t):
    im=bg(global_t,scene)
    d=ImageDraw.Draw(im,"RGBA")
    light_rays(d,global_t)
    scene_art(scene,global_t,d)
    # top editorial marker and animated progress line
    d.rounded_rectangle((62,48,270,88),radius=12,fill=(2,16,30,190),outline=(94,174,191,110),width=1)
    d.text((82,68),f"DEEP OCEAN  /  0{scene+1}",font=F(fontfile,17),fill=(167,220,226,255),anchor="lm")
    # Title animates in during first seconds, remains restrained
    alpha=min(1.0,local_t/1.0)
    title_font=F(fontfile,38 if scene not in (2,3) else 34)
    d.text((65,132),SCENE_TITLES[scene],font=title_font,fill=(245,248,246,int(255*alpha)),
           stroke_width=1,stroke_fill=(0,10,20,220),anchor="lm")
    d.text((67,188),SCENE_KICKERS[scene],font=F(fontfile,15),fill=(238,188,104,225),anchor="lm")
    # Bottom caption panel with subtle slide-up
    slide=(1-min(1.0,local_t/.8))*24
    rounded(d,(62,610+slide,1218,674+slide),13,(2,13,27,205),(85,162,181,125),2)
    d.text((90,642+slide),CAPTIONS[scene],font=F(fontfile,25),fill=(236,245,244,255),anchor="lm")
    # scene progress indicator
    d.rounded_rectangle((62,694,1218,700),radius=3,fill=(70,119,137,90))
    d.rounded_rectangle((62,694,62+1156*min(1,local_t/max(duration,.01)),700),radius=3,fill=(236,183,97,235))
    # fine film-frame edge and corner marks
    d.rectangle((0,0,W,5),fill=(1,9,19,170))
    d.rectangle((0,H-5,W,H),fill=(1,9,19,190))
    return im.convert("RGB")

def probe_duration(path):
    out=subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration",
      "-of","default=noprint_wrappers=1:nokey=1",str(path)],text=True)
    return float(out.strip())

def main():
    global W, H, FONT
    ap=argparse.ArgumentParser()
    ap.add_argument("--audio-dir",default="output/audio/scenes")
    ap.add_argument("--output",default="output/documentary-2d/full-documentary-2d.mp4")
    ap.add_argument("--fps",type=int,default=FPS)
    ap.add_argument("--width",type=int,default=W)
    ap.add_argument("--height",type=int,default=H)
    args=ap.parse_args()
    W,H=args.width,args.height
    FONT=get_font_file()
    audio_dir=Path(args.audio_dir)
    audios=[audio_dir/f"scene-{i:02d}.mp3" for i in range(1,8)]
    missing=[str(p) for p in audios if not p.exists() or p.stat().st_size<1000]
    if missing: raise SystemExit("Missing narration audio: "+", ".join(missing))
    durations=[probe_duration(p) for p in audios]
    total=sum(durations)
    out=Path(args.output); out.parent.mkdir(parents=True,exist_ok=True)
    concat=out.with_suffix(".audio.txt")
    concat.write_text("".join(f"file '{p.resolve()}'\n" for p in audios),encoding="utf-8")
    joined=out.with_suffix(".voice.mp3")
    subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(concat),"-c:a","libmp3lame","-q:a","3",str(joined)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    temp=out.with_suffix(".silent.mp4")
    cmd=["ffmpeg","-y","-f","rawvideo","-vcodec","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}",
         "-r",str(args.fps),"-i","-","-an","-c:v","libx264","-preset","veryfast","-crf","19",
         "-pix_fmt","yuv420p",str(temp)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    boundaries=[]; acc=0.0
    for dur in durations:
        boundaries.append((acc,acc+dur)); acc+=dur
    total_frames=math.ceil(total*args.fps)
    try:
        for frame in range(total_frames):
            now=frame/args.fps
            idx=next((i for i,(a,b) in enumerate(boundaries) if a<=now<b),6)
            start,end=boundaries[idx]
            image=draw_frame(idx,now-start,end-start,FONT,now)
            proc.stdin.write(image.tobytes())
            if frame%(args.fps*15)==0:
                print(f"Rendering scene {idx+1}/7 — {frame}/{total_frames} frames",flush=True)
        proc.stdin.close()
        code=proc.wait()
        if code: raise RuntimeError(f"FFmpeg video encoder exited {code}")
    except Exception:
        if proc.poll() is None: proc.kill()
        raise
    # Original low-volume cinematic ambient bed generated locally (no external copyrighted track).
    ambience=out.with_suffix(".ambient.wav")
    subprocess.run(["ffmpeg","-y","-f","lavfi","-i",f"anoisesrc=color=pink:sample_rate=48000:duration={total:.3f}",
      "-af","lowpass=f=180,volume=0.018","-c:a","pcm_s16le",str(ambience)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    subprocess.run(["ffmpeg","-y","-i",str(temp),"-i",str(joined),"-i",str(ambience),
      "-filter_complex","[1:a]volume=1.0[voice];[2:a]volume=0.7[bed];[voice][bed]amix=inputs=2:duration=first:dropout_transition=2[a]",
      "-map","0:v:0","-map","[a]","-c:v","copy","-c:a","aac","-b:a","160k","-shortest",
      "-movflags","+faststart",str(out)],check=True)
    for p in [temp,joined,ambience,concat]:
        if p.exists(): p.unlink()
    print(f"FULL DOCUMENTARY READY: {out} | {total:.1f}s | 7 scenes",flush=True)

if __name__=="__main__":
    main()
