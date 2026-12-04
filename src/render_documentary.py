import math
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(".")
WORK = ROOT / "output" / "video-work"
AUDIO = ROOT / "output" / "audio" / "scenes"
OUT = ROOT / "output" / "first-documentary.mp4"
W, H, FPS = 1280, 720, 10
FONT_PATH = "/usr/share/fonts/truetype/noto/NotoSansBengali-Regular.ttf"
FONT_BOLD_PATH = "/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf"

SCENES = []


FONT = ImageFont.truetype(FONT_PATH, 42)
FONT_SMALL = ImageFont.truetype(FONT_PATH, 25)
FONT_FACT = ImageFont.truetype(FONT_BOLD_PATH if Path(FONT_BOLD_PATH).exists() else FONT_PATH, 34)
FONT_LABEL = ImageFont.truetype(FONT_PATH, 22)

def run(cmd):
    print("RUN:", " ".join(str(x) for x in cmd))
    subprocess.run(cmd, check=True)

def duration(path):
    r = subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(path)],check=True,capture_output=True,text=True)
    return float(r.stdout.strip())

def gradient():
    im=Image.new("RGB",(W,H))
    p=im.load()
    for y in range(H):
        t=y/H
        c=(int(3+3*t),int(24-10*t),int(43-18*t))
        for x in range(W): p[x,y]=c
    return im

BASE = gradient()


def centered(draw, text, y, font, fill, anchor="mm"):
    draw.text((W//2,y),text,font=font,fill=fill,anchor=anchor,stroke_width=1,stroke_fill=(0,10,18))

def draw_bubbles(d,t,count=24):
    for i in range(count):
        x=(i*97+int(t*(18+i%4)*8))%W
        y=H-((i*83+int(t*(35+i%5)*10))%(H+80))
        r=2+(i%4)
        d.ellipse((x-r,y-r,x+r,y+r),outline=(95,190,210),width=2)

def draw_sub(d,x,y,scale=1):
    # Compact remotely operated submersible with lamps and manipulator arms
    w=int(150*scale); h=int(54*scale)
    d.rounded_rectangle((x-w//2,y-h//2,x+w//2,y+h//2),radius=int(22*scale),fill=(166,190,194),outline=(225,244,245),width=max(2,int(3*scale)))
    d.ellipse((x-18*scale,y-18*scale,x+18*scale,y+18*scale),fill=(13,67,86),outline=(215,242,244),width=3)
    d.rectangle((x-55*scale,y-42*scale,x+55*scale,y-27*scale),fill=(90,120,128))
    d.line((x+55*scale,y+15*scale,x+95*scale,y+50*scale,x+110*scale,y+42*scale),fill=(205,220,218),width=max(2,int(4*scale)))
    d.polygon([(x-w//2,y-8*scale),(x-w//2-22*scale,y-24*scale),(x-w//2-22*scale,y+20*scale)],fill=(110,145,150))
    for dx in (-48,48):
        d.ellipse((x+dx*scale-7*scale,y-8*scale,x+dx*scale+7*scale,y+8*scale),fill=(255,224,143))
        d.polygon([(x+dx*scale,y),(x+dx*scale-42*scale,y+125*scale),(x+dx*scale+42*scale,y+125*scale)],fill=(255,220,135,35))

def draw_seafloor(d,level=570):
    d.polygon([(0,level+40),(180,level+5),(340,level+28),(520,level-8),(720,level+35),(920,level+3),(1100,level+25),(1280,level-5),(1280,H),(0,H)],fill=(15,45,54))
    for k in range(5):
        y=level+55+k*24
        d.arc((-120,y-50,420,y+110),190,350,fill=(40,87,91),width=2)
        d.arc((650,y-45,1400,y+130),190,350,fill=(40,87,91),width=2)

def render_art(theme,t,scene):
    im=BASE.copy()
    d=ImageDraw.Draw(im,"RGBA")
    # Distant shafts of light in the upper ocean
    for i in range(8):
        x=(i*190+int(math.sin(t*.22+i)*18))
        d.polygon([(x-20,0),(x+18,0),(x+115,H),(x+20,H)],fill=(45,145,175,13))
    if theme=="opening":
        # Surface, descending sub and depth beams
        d.rectangle((0,0,W,16),fill=(77,190,210,150))
        for i in range(6):
            x=(i*240+int(t*22))%W
            d.arc((x-120,20,x+120,90),180,350,fill=(120,220,230,130),width=3)
        draw_seafloor(d,590)
        draw_sub(d,650+int(math.sin(t*.8)*85),310+int(math.sin(t*.55)*28),.95)
        draw_bubbles(d,t,28)
        centered(d,"OCEAN DEPTH",145,FONT_SMALL,(140,220,232,230))
    elif theme=="dark":
        # Fading light zone and deep-sea life silhouettes
        d.rectangle((0,0,W,260),fill=(25,112,145,45))
        for i in range(5):
            x=100+i*260
            d.polygon([(x-25,0),(x+20,0),(x+100,330),(x-90,330)],fill=(90,180,195,18))
        draw_seafloor(d,600)
        # Angler fish with glowing lure
        fx=340+int(math.sin(t*.65)*90); fy=430
        d.ellipse((fx-85,fy-42,fx+85,fy+42),fill=(28,77,88),outline=(105,170,172),width=3)
        d.polygon([(fx+65,fy),(fx+115,fy-40),(fx+112,fy+42)],fill=(28,77,88))
        d.arc((fx-10,fy-120,fx+70,fy-10),180,300,fill=(145,180,172),width=4)
        d.ellipse((fx+56,fy-126,fx+76,fy-106),fill=(255,211,100))
        d.ellipse((fx+15,fy-12,fx+28,fy+1),fill=(230,240,210))
        # Jellyfish
        for i in range(4):
            x=(850+i*105+int(math.sin(t+i)*24))%W; y=330+i*42
            d.pieslice((x-28,y-24,x+28,y+28),180,360,fill=(72,126,157,170),outline=(130,205,215))
            for q in (-18,0,18):
                d.line((x+q,y+2,x+q+int(math.sin(t*2+i+q)*9),y+62),fill=(100,185,195,150),width=3)
        centered(d,"200 M  •  1,000 M  •  4,000 M",180,FONT_SMALL,(130,205,218,220))
    elif theme=="trench":
        # Dramatic cross-section of a deep ocean trench
        d.polygon([(0,490),(180,475),(360,505),(500,540),(580,670),(650,700),(720,670),(800,540),(930,505),(1100,480),(1280,500),(1280,H),(0,H)],fill=(12,48,62))
        for i in range(7):
            y=500+i*27
            d.arc((460,y-30,830,y+170),5,175,fill=(38,106,119,150),width=3)
        d.line((0,475,380,500,520,545),fill=(89,148,155),width=5)
        d.line((800,545,940,500,1280,475),fill=(89,148,155),width=5)
        draw_sub(d,645,360+int(math.sin(t*.5)*18),.65)
        d.polygon([(645,395),(600,650),(690,650)],fill=(255,220,145,20))
        centered(d,"CHALLENGER DEEP",205,FONT_SMALL,(139,216,230,240))
        # Depth scale
        d.line((1050,250,1050,600),fill=(180,220,225,170),width=3)
        for i in range(6):
            y=250+i*70
            d.line((1035,y,1065,y),fill=(180,220,225,190),width=3)
        d.text((1080,555),"১০,৯৩৫ মি",font=FONT_LABEL,fill=(255,220,140))
    elif theme=="ridge":
        # Spreading tectonic plates and undersea mountain chain
        draw_seafloor(d,535)
        peaks=[(170,500,280,320),(280,500,390,260),(390,500,500,340),(500,500,620,220),(620,500,740,300),(740,500,860,350),(860,500,980,275),(980,500,1110,360)]
        for x1,y1,x2,y2 in peaks:
            d.polygon([(x1,y1),(x2,y2),(x2+65,535),(x1-30,535)],fill=(28,95,111),outline=(89,170,177))
        d.polygon([(555,510),(625,250),(690,510)],fill=(185,91,53,180))
        d.polygon([(585,510),(625,320),(665,510)],fill=(255,150,75,150))
        # Plate arrows moving away
        for x,sgn in ((500,-1),(750,1)):
            xx=x+int(math.sin(t)*12)*sgn
            d.line((xx,175,xx+sgn*100,175),fill=(255,195,115),width=7)
            d.polygon([(xx+sgn*100,175),(xx+sgn*72,158),(xx+sgn*72,192)],fill=(255,195,115))
        centered(d,"TECTONIC PLATES",115,FONT_SMALL,(145,220,230,230))
    elif theme=="vent":
        # Black smoker chimneys with rising mineral plume and tube worms
        draw_seafloor(d,575)
        d.polygon([(500,575),(535,440),(565,420),(580,330),(610,310),(635,430),(665,575)],fill=(65,78,82),outline=(157,171,165))
        d.polygon([(580,330),(610,310),(635,430),(605,440)],fill=(44,58,64))
        for i in range(28):
            x=600+int(math.sin(t*1.3+i*2.1)*((i*13)%95))
            y=300-((i*29+int(t*38))%220)
            r=3+(i%5)
            d.ellipse((x-r,y-r,x+r,y+r),fill=(90,130,138,90))
        # Glowing hot vent mouth
        d.ellipse((570,300,635,335),fill=(255,129,61,190))
        for i in range(12):
            x=470+i*28
            h=80+(i*17)%90
            d.line((x,575,x+int(math.sin(t+i)*9),575-h),fill=(238,104,91),width=5)
            d.ellipse((x-7,575-h-9,x+7,575-h+9),fill=(242,145,120))
        centered(d,"HYDROTHERMAL VENT",175,FONT_SMALL,(143,219,227,230))
    elif theme=="sonar":
        # Autonomous underwater vehicle and animated sonar sweep
        draw_seafloor(d,565)
        draw_sub(d,650+int(math.sin(t*.4)*120),380,.85)
        cx,cy=650,380
        radius=70+(t*95)%520
        d.arc((cx-radius,cy-radius,cx+radius,cy+radius),190,350,fill=(95,232,245,210),width=5)
        for r in (130,250,370):
            d.arc((cx-r,cy-r,cx+r,cy+r),190,350,fill=(55,151,175,90),width=2)
        d.line((cx,cy,cx+int(math.cos(t*.8)*500),cy+int(math.sin(t*.8)*250)),fill=(105,235,235,170),width=3)
        for i in range(6):
            x=130+i*190; y=505-(i%3)*35
            d.rectangle((x,y,x+100,y+24),outline=(78,179,196,180),width=2)
        centered(d,"SONAR MAPPING",150,FONT_SMALL,(143,226,232,240))
    else:
        # Global ocean network / closing
        draw_seafloor(d,600)
        # Stylised globe
        cx,cy=640,330
        d.ellipse((cx-185,cy-185,cx+185,cy+185),outline=(99,198,211,210),width=5)
        d.arc((cx-125,cy-185,cx+125,cy+185),80,280,fill=(73,163,185,190),width=3)
        d.arc((cx-65,cy-185,cx+65,cy+185),80,280,fill=(73,163,185,190),width=3)
        d.arc((cx-185,cy-90,cx+185,cy+90),0,360,fill=(73,163,185,160),width=3)
        d.arc((cx-185,cy-30,cx+185,cy+150),0,360,fill=(73,163,185,120),width=3)
        d.polygon([(530,275),(575,245),(615,260),(650,300),(620,335),(590,330),(560,370),(520,340)],fill=(46,111,105,190))
        d.polygon([(675,250),(735,270),(760,320),(720,350),(690,330),(660,290)],fill=(46,111,105,190))
        for i in range(8):
            a=t*.3+i*math.pi/4
            x=cx+int(math.cos(a)*225); y=cy+int(math.sin(a)*225)
            d.ellipse((x-5,y-5,x+5,y+5),fill=(255,207,123))
        centered(d,"ONE PLANET  •  ONE OCEAN",110,FONT_SMALL,(148,222,230,235))
    draw_bubbles(d,t,12)
    # Cinematic vignette
    overlay=Image.new("RGBA",(W,H),(0,0,0,0))
    od=ImageDraw.Draw(overlay)
    od.rectangle((0,0,W,95),fill=(0,0,0,45))
    od.rectangle((0,570,W,H),fill=(0,0,0,105))
    im=Image.alpha_composite(im.convert("RGBA"),overlay)
    d=ImageDraw.Draw(im,"RGBA")
    # Animated Bengali title and fact cards
    intro=min(1.0,t/1.0)
    x=-520+int((520+72)*intro)
    d.rounded_rectangle((55,590,1225,700),radius=18,fill=(2,16,27,205),outline=(79,167,184,130),width=2)
    d.text((x,610),scene["title"],font=FONT,fill=(255,255,255,int(255*intro)),stroke_width=2,stroke_fill=(0,0,0,170))
    d.text((78,665),scene["sub"],font=FONT_SMALL,fill=(174,224,234,235))
    # Key fact slides in after title, with a short highlight bar
    fact_alpha=max(0,min(1,(t-2.0)/.7))
    if fact_alpha>0:
        d.rounded_rectangle((790,48,1220,112),radius=14,fill=(1,22,34,int(195*fact_alpha)),outline=(255,196,111,int(190*fact_alpha)),width=2)
        d.text((1005,80),scene["fact"],font=FONT_LABEL,fill=(255,222,157,int(255*fact_alpha)),anchor="mm")
    return im.convert("RGB")


def prepare_photo(image_path):
    from PIL import ImageOps
    with Image.open(image_path) as source:
        return ImageOps.fit(source.convert("RGB"),(W,H),method=Image.Resampling.LANCZOS)

def render_photo(scene,t,base):
    """Animate a sourced still with a subtle Ken Burns zoom and pan."""
    zoom=1.0+min(0.10,t/100.0)
    cw=max(1,int(W/zoom)); ch=max(1,int(H/zoom))
    left=int(max(0,W-cw)*min(1.0,t/35.0)); top=max(0,(H-ch)//2)
    im=base.crop((left,top,left+cw,top+ch)).resize((W,H),Image.Resampling.LANCZOS).convert("RGBA")
    d=ImageDraw.Draw(im,"RGBA")
    d.rectangle((0,0,W,125),fill=(0,0,0,45)); d.rectangle((0,560,W,H),fill=(0,0,0,145))
    d.rounded_rectangle((55,590,1225,700),radius=18,fill=(2,16,27,205),outline=(79,167,184,130),width=2)
    d.text((78,610),scene["title"],font=FONT,fill=(255,255,255,255),stroke_width=2,stroke_fill=(0,0,0,170))
    d.text((78,665),scene["sub"],font=FONT_SMALL,fill=(174,224,234,235))
    d.rounded_rectangle((790,48,1220,112),radius=14,fill=(1,22,34,190),outline=(255,196,111,170),width=2)
    d.text((1005,80),scene["fact"],font=FONT_LABEL,fill=(255,222,157,255),anchor="mm")
    return im.convert("RGB")

\n
def render_generic(scene,t):
    """Neutral cinematic motion background when no suitable licensed still is found."""
    im=Image.new("RGB",(W,H))
    px=im.load()
    for y in range(H):
        shade=int(8+22*y/H)
        for x in range(W):
            glow=max(0,1-abs(x-(W*(0.35+0.18*math.sin(t*0.08))))/850)
            px[x,y]=(4+int(8*glow),shade+int(22*glow),24+int(34*glow))
    d=ImageDraw.Draw(im,"RGBA")
    for k in range(12):
        x=int((k*137+t*(9+k%4)*5)%(W+80))-40
        y=130+(k*79)%430
        radius=18+(k%4)*12
        d.ellipse((x-radius,y-radius,x+radius,y+radius),outline=(100,190,205,45),width=2)
    d.rectangle((0,0,W,125),fill=(0,0,0,45))
    d.rectangle((0,560,W,H),fill=(0,0,0,145))
    d.rounded_rectangle((55,590,1225,700),radius=18,fill=(2,16,27,205),outline=(79,167,184,130),width=2)
    d.text((78,610),scene["title"],font=FONT,fill=(255,255,255,255),stroke_width=2,stroke_fill=(0,0,0,170))
    d.text((78,665),scene["sub"],font=FONT_SMALL,fill=(174,224,234,235))
    d.rounded_rectangle((790,48,1220,112),radius=14,fill=(1,22,34,190),outline=(255,196,111,170),width=2)
    d.text((1005,80),scene["fact"],font=FONT_LABEL,fill=(255,222,157,255),anchor="mm")
    return im

\ndef render_scene(index,scene,audio):
    target=WORK/f"scene-{index:02d}.mp4"
    seconds=duration(audio)

    # Prefer the scene-matched Muse AI clip when available. Loop the short clip
    # under its own narration, then add Bengali title/fact typography.
    stock_image=Path("output")/"stock-scenes"/f"scene-{index:02d}.jpg"
    if stock_image.exists():
        photo_base=prepare_photo(stock_image)
        frames=max(1,math.ceil(seconds*FPS))
        cmd=["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-c:v","libx264","-preset","fast","-crf","21","-pix_fmt","yuv420p","-movflags","+faststart",str(target)]
        proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        try:
            for n in range(frames): proc.stdin.write(render_photo(scene,n/FPS,photo_base).tobytes())
            proc.stdin.close(); code=proc.wait()
            if code: raise subprocess.CalledProcessError(code,cmd)
        except Exception:
            proc.kill(); raise
        mux=WORK/f"mux-{index:02d}.mp4"
        run(["ffmpeg","-y","-i",str(target),"-i",str(audio),"-shortest","-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-b:a","160k","-movflags","+faststart",str(mux)])
        target.unlink(); mux.replace(target)
        print(f"Scene {index}: Commons photograph with cinematic motion | {seconds:.1f}s")
        return target

    muse_clip=Path("output")/"muse-scenes"/f"scene-{index:02d}.mp4"
    if muse_clip.exists():
        overlay=WORK/f"overlay-{index:02d}.png"
        layer=Image.new("RGBA",(W,H),(0,0,0,0))
        od=ImageDraw.Draw(layer)
        od.rounded_rectangle((48,560,1232,700),radius=22,fill=(2,16,27,205),outline=(79,167,184,190),width=2)
        od.text((82,578),scene["title"],font=FONT,fill=(255,255,255,255),stroke_width=1,stroke_fill=(0,0,0,180))
        od.text((84,642),scene["sub"],font=FONT_SMALL,fill=(174,224,234,255))
        od.rounded_rectangle((760,42,1230,112),radius=14,fill=(1,22,34,205),outline=(255,196,111,210),width=2)
        od.text((995,77),scene["fact"],font=FONT_LABEL,fill=(255,222,157,255),anchor="mm")
        layer.save(overlay)
        run([
            "ffmpeg","-y","-stream_loop","-1","-i",str(muse_clip),
            "-i",str(audio),"-loop","1","-framerate",str(FPS),"-i",str(overlay),
            "-filter_complex",f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1[bg];[bg][2:v]overlay=0:0:shortest=1[v]",
            "-map","[v]","-map","1:a:0","-t",f"{seconds:.3f}",
            "-c:v","libx264","-preset","fast","-crf","20","-pix_fmt","yuv420p",
            "-c:a","aac","-b:a","160k","-movflags","+faststart",str(target)
        ])
        print(f"Scene {index}: Muse AI visual | {seconds:.1f}s narration")
        return target
    frames=max(1,math.ceil(seconds*FPS))
    cmd=["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-c:v","libx264","-preset","ultrafast","-crf","24","-pix_fmt","yuv420p","-movflags","+faststart",str(target)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for n in range(frames):
            frame=render_generic(scene,n/FPS)
            proc.stdin.write(frame.tobytes())
        proc.stdin.close()
        code=proc.wait()
        if code: raise subprocess.CalledProcessError(code,cmd)
    except Exception:
        proc.kill()
        raise
    # Attach the exact narration paragraph for this scene
    mux=WORK/f"mux-{index:02d}.mp4"
    run(["ffmpeg","-y","-i",str(target),"-i",str(audio),"-shortest","-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-b:a","160k","-movflags","+faststart",str(mux)])
    target.unlink()
    mux.replace(target)
    print(f"Scene {index}: {scene['theme']} | {seconds:.1f}s | {frames} animated frames")
    return target

def main():
    global SCENES
    plan_path=ROOT / "output" / "documentary.json"
    if not plan_path.exists():
        raise SystemExit("Missing output/documentary.json. Generate the daily topic and script first.")
    import json
    plan=json.loads(plan_path.read_text(encoding="utf-8"))
    themes=["opening","dark","trench","ridge","vent","sonar","ending"]
    SCENES=[{"theme":themes[i],"title":item["title"],"sub":item["subtitle"],"fact":item["fact"]} for i,item in enumerate(plan["scenes"])]
    WORK.mkdir(parents=True,exist_ok=True)
    scenes=[]
    for i,scene in enumerate(SCENES,1):
        audio=AUDIO/f"scene-{i:02d}.mp3"
        if not audio.exists(): raise SystemExit(f"Missing voiceover: {audio}")
        scenes.append(render_scene(i,scene,audio))
    concat=WORK/"scenes.txt"
    concat.write_text("".join(f"file '{p.resolve().as_posix()}'\n" for p in scenes),encoding="utf-8")
    joined=WORK/"joined.mp4"
    run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(concat),"-c","copy",str(joined)])
    total=duration(joined)
    OUT.parent.mkdir(parents=True,exist_ok=True)
    music=ROOT/"output"/"ambient-music.wav"
    if not music.exists():
        raise SystemExit("Missing original instrumental bed. Run src/generate_ambient_music.py before rendering.")
    run(["ffmpeg","-y","-i",str(joined),"-i",str(music),"-filter_complex","[0:a]loudnorm=I=-16:TP=-1.5:LRA=11[voice];[1:a]volume=0.75,lowpass=f=1200[bg];[voice][bg]amix=inputs=2:duration=first:dropout_transition=3:weights=1 0.25:normalize=0,alimiter=limit=0.95[a]","-map","0:v:0","-map","[a]","-c:v","copy","-c:a","aac","-b:a","160k","-movflags","+faststart",str(OUT)])
    with (ROOT/"output"/"CREDITS.txt").open("a",encoding="utf-8") as credits:\n        credits.write("\\nNarration: Bengali text-to-speech generated with Edge TTS.\\nMusic: original ambient instrumental generated for this episode.\\n")
    print(f"VIDEO READY: {OUT} | {OUT.stat().st_size} bytes | {total:.1f}s")

if __name__=="__main__":
    main()
