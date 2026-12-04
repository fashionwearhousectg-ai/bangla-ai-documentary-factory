#!/usr/bin/env python3
"""Render a consistent-cast 2D cartoon episode using Pillow and FFmpeg."""
import json, math, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
W,H,FPS=1280,720,8
AUDIO=Path("output/audio/scenes")
WORK=Path("output/cartoon-work")
OUT=Path("output/cartoon.mp4")
FONT_PATH="/usr/share/fonts/truetype/noto/NotoSansBengali-Regular.ttf"
FONT_BOLD="/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf"
font=ImageFont.truetype(FONT_PATH,36)
small=ImageFont.truetype(FONT_PATH,25)
bold=ImageFont.truetype(FONT_BOLD if Path(FONT_BOLD).exists() else FONT_PATH,30)
def run(cmd): subprocess.run(cmd,check=True)
def seconds(path):
    return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(path)],text=True).strip())
def person(d,x,y,shirt,kind="boy",scale=1):
    # Friendly, reusable flat 2D character design.
    r=int(48*scale); head=(x-r,y-r*2,x+r,y)
    d.ellipse(head,fill=(245,196,151),outline=(80,53,43),width=4)
    d.arc((x-r+7,y-r*2+8,x+r-7,y-4),180,355,fill=(55,38,30),width=13)
    d.ellipse((x-17*scale,y-25*scale,x-7*scale,y-15*scale),fill=(35,35,35))
    d.ellipse((x+7*scale,y-25*scale,x+17*scale,y-15*scale),fill=(35,35,35))
    d.arc((x-18*scale,y-9*scale,x+18*scale,y+17*scale),5,175,fill=(125,45,45),width=3)
    d.rounded_rectangle((x-65*scale,y,x+65*scale,y+145*scale),radius=24,fill=shirt,outline=(65,55,50),width=4)
    d.line((x-40*scale,y+135*scale,x-52*scale,y+205*scale),fill=(45,45,55),width=max(7,int(15*scale)))
    d.line((x+40*scale,y+135*scale,x+52*scale,y+205*scale),fill=(45,45,55),width=max(7,int(15*scale)))
    d.line((x-55*scale,y+30*scale,x-100*scale,y+95*scale),fill=(245,196,151),width=max(8,int(18*scale)))
    d.line((x+55*scale,y+30*scale,x+100*scale,y+95*scale),fill=(245,196,151),width=max(8,int(18*scale)))
def background(scene_idx,t):
    palettes=[((115,190,235),(230,245,255)),((244,190,110),(255,231,190)),((120,190,145),(222,242,210)),((145,165,220),(235,230,255)),((230,155,165),(255,225,220)),((100,175,185),(220,245,235)),((135,185,135),(235,245,210))]
    top,bottom=palettes[scene_idx%7]
    im=Image.new("RGB",(W,H)); px=im.load()
    for y in range(H):
        f=y/H
        c=tuple(int(top[i]*(1-f)+bottom[i]*f) for i in range(3))
        for x in range(W): px[x,y]=c
    d=ImageDraw.Draw(im)
    # cartoon clouds, hills and a simple story location
    for x in (150,560,1000):
        yy=100+int(8*math.sin(t*.5+x))
        d.ellipse((x-65,yy-25,x+10,yy+35),fill=(255,255,255))
        d.ellipse((x-15,yy-45,x+65,yy+35),fill=(255,255,255))
    d.rectangle((0,535,W,H),fill=(100,170,105))
    d.ellipse((-150,470,500,760),fill=(82,155,95))
    d.ellipse((780,450,1450,760),fill=(85,160,100))
    return im
def draw_frame(scene,idx,t,doc):
    im=background(idx,t); d=ImageDraw.Draw(im)
    # Recurring cast, fixed outfit colours and recognizable proportions.
    person(d,350+int(8*math.sin(t*.7)),390,(35,105,210),"boy",.95)
    person(d,650+int(7*math.sin(t*.8+1)),390,(245,190,45),"girl",.95)
    person(d,970+int(5*math.sin(t*.5)),365,(45,135,85),"elder",1.05)
    # Scene-specific prop that changes with the story beat.
    prop=idx%7
    if prop in (0,3):
        d.rounded_rectangle((90,260,270,430),radius=18,fill=(235,245,250),outline=(55,90,120),width=5)
        d.rectangle((110,280,250,390),fill=(80,155,195))
        d.line((180,280,180,390),fill=(240,240,240),width=5)
    elif prop in (1,4):
        d.ellipse((520,170,760,410),fill=(255,215,90),outline=(180,125,40),width=5)
        for a in range(12):
            ang=a*math.pi/6
            x1=640+135*math.cos(ang); y1=290+135*math.sin(ang)
            x2=640+165*math.cos(ang); y2=290+165*math.sin(ang)
            d.line((x1,y1,x2,y2),fill=(255,255,255),width=5)
    else:
        d.rounded_rectangle((520,250,760,430),radius=18,fill=(120,90,65),outline=(70,50,35),width=5)
        d.rectangle((550,275,730,405),fill=(220,235,225))
        d.line((640,275,640,405),fill=(80,100,90),width=5)
    # Story label and subtitle panel.
    d.rounded_rectangle((35,25,1245,120),radius=22,fill=(18,32,55),outline=(255,255,255),width=2)
    d.text((640,72),scene["title"][:45],font=bold,fill=(255,255,255),anchor="mm")
    d.rounded_rectangle((45,575,1235,690),radius=20,fill=(12,24,42),outline=(255,220,130),width=3)
    d.text((640,615),scene["subtitle"][:70],font=small,fill=(255,235,190),anchor="mm")
    d.text((640,658),f"বাংলা কার্টুন গল্প  •  পর্ব {idx+1}/৭",font=small,fill=(220,235,245),anchor="mm")
    return im
def main():
    doc=json.loads(Path("output/cartoon.json").read_text(encoding="utf-8"))
    WORK.mkdir(parents=True,exist_ok=True); clips=[]
    audio_files=[AUDIO/f"scene-{i+1:02d}.mp3" for i in range(len(doc["scenes"]))]
    for audio in audio_files:
        if not audio.exists(): raise SystemExit(f"Missing narration {audio}")
    total_audio=sum(seconds(audio) for audio in audio_files)
    # Keep the complete narration while fitting the episode under the 9-minute upload limit.
    # A small uniform speed-up is preferable to abruptly cutting off the final scene.
    speed=max(1.0,total_audio/535.0)
    if speed>1.12:
        raise SystemExit(f"Narration is too long to fit safely ({total_audio:.1f}s); regenerate a shorter script.")
    print(f"NARRATION_TOTAL_SECONDS={total_audio:.1f} AUDIO_SPEED_FACTOR={speed:.4f}")
    for i,scene in enumerate(doc["scenes"]):
        audio=audio_files[i]
        secs=seconds(audio)/speed; target=WORK/f"scene-{i+1:02d}.mp4"
        still=WORK/f"scene-{i+1:02d}.png"
        draw_frame(scene,i,0,doc).save(still)
        # Render one reusable illustration with a gentle zoom; this keeps
        # long episodes practical on free hosted runners.
        run(["ffmpeg","-y","-loop","1","-framerate",str(FPS),"-i",str(still),"-i",str(audio),
             "-vf",f"zoompan=z='min(zoom+0.00012,1.06)':d=1:s={W}x{H}:fps={FPS},format=yuv420p",
             "-t",f"{secs:.3f}","-map","0:v:0","-map","1:a:0","-af",f"atempo={speed:.6f}","-c:v","libx264","-preset","ultrafast",
             "-crf","25","-c:a","aac","-b:a","128k","-shortest",str(target)])
        clips.append(target)
        print(f"CARTOON_SCENE_READY {i+1}/7 {secs:.1f}s")
    concat=WORK/"concat.txt"
    concat.write_text("".join(f"file '{p.resolve().as_posix()}'\n" for p in clips),encoding="utf-8")
    joined=WORK/"joined.mp4"
    run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(concat),"-c","copy",str(joined)])
    music=Path("output/ambient-music.wav")
    OUT.parent.mkdir(exist_ok=True)
    if music.exists():
        run(["ffmpeg","-y","-i",str(joined),"-i",str(music),"-filter_complex","[1:a]volume=0.12[m];[0:a][m]amix=inputs=2:duration=first:dropout_transition=2[a]","-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","-shortest",str(OUT)])
    else: joined.replace(OUT)
    print(f"CARTOON_RENDER_SUCCESS: {OUT} duration={seconds(OUT):.1f}s")
if __name__=="__main__": main()
