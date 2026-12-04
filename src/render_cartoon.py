#!/usr/bin/env python3
"""Render frame-by-frame 2D character animation (not a still-image slideshow)."""
import json, math, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

W,H,FPS=1280,720,30
AUDIO=Path("output/audio/scenes")
WORK=Path("output/cartoon-work")
OUT=Path("output/cartoon.mp4")
BACKGROUND_CACHE={}

def run(cmd):
    subprocess.run(cmd,check=True)

def seconds(path):
    return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(path)],text=True).strip())

def font(size,bold=False):
    p="/usr/share/fonts/truetype/noto/NotoSansBengali-Bold.ttf" if bold else "/usr/share/fonts/truetype/noto/NotoSansBengali-Regular.ttf"
    return ImageFont.truetype(p,size)

def background(scene_idx,t):
    if scene_idx not in BACKGROUND_CACHE:
        palettes=[((76,155,210),(220,240,250)),((218,151,76),(255,224,177)),((83,155,113),(220,239,202)),((103,125,190),(225,225,250)),((193,111,126),(255,220,210)),((65,145,155),(213,239,229)),((103,155,102),(225,239,200))]
        top,bottom=palettes[scene_idx%len(palettes)]
        base=Image.new("RGB",(W,H)); px=base.load()
        for y in range(H):
            f=y/H
            c=tuple(int(top[k]*(1-f)+bottom[k]*f) for k in range(3))
            for x in range(W): px[x,y]=c
        d=ImageDraw.Draw(base)
        d.rectangle((0,535,W,H),fill=(82,155,94))
        d.ellipse((-150,470,500,760),fill=(72,143,86))
        d.ellipse((780,450,1450,760),fill=(77,149,91))
        BACKGROUND_CACHE[scene_idx]=base
    im=BACKGROUND_CACHE[scene_idx].copy()
    d=ImageDraw.Draw(im)
    for j,x0 in enumerate((150,560,1000)):
        x=x0+int(35*math.sin(t*.18+j))
        y=95+int(10*math.sin(t*.55+j))
        d.ellipse((x-70,y-20,x+5,y+35),fill=(255,255,255))
        d.ellipse((x-25,y-45,x+65,y+35),fill=(255,255,255))
    # Small birds move continuously across the sky.
    bx=(t*48+scene_idx*97)%(W+100)-50
    for k in range(2):
        xx=bx+k*34; yy=190+int(9*math.sin(t*2+k))
        d.arc((xx-15,yy-8,xx,yy+8),190,350,fill=(35,65,85),width=3)
        d.arc((xx,yy-8,xx+15,yy+8),190,350,fill=(35,65,85),width=3)
    return im

def person(d,x,ground,shirt,role,t,phase=0,gesture=0,action="walk"):
    """Draw a complete articulated character with walk cycle, arm swing, blink and lip motion."""
    cycle=t*(5.0 if action=="run" else 3.2)+phase
    bob=abs(math.sin(cycle))*(12 if action=="run" else 7)
    y=ground-bob
    skin=(245,194,150); outline=(65,48,42); dark=(45,39,35)
    # Legs alternate forward/backward; feet visibly move every cycle.
    for side in (-1,1):
        a=math.sin(cycle+(0 if side<0 else math.pi))
        hip=(x+side*24,y+115)
        knee=(x+side*27+a*17,y+160)
        foot=(x+side*28+a*34,y+202+abs(a)*2)
        d.line((hip,knee,foot),fill=(48,52,63),width=17)
        d.ellipse((foot[0]-17,foot[1]-7,foot[0]+19,foot[1]+8),fill=(38,42,53))
    # Body sway and torso
    sway=math.sin(cycle)*4
    d.rounded_rectangle((x-62+sway,y-8,x+62+sway,y+130),radius=27,fill=shirt,outline=outline,width=4)
    # Animated arms: one gestures, the other counter-swings.
    for side in (-1,1):
        shoulder=(x+side*53+sway,y+22)
        active_side=gesture%2*2-1
        if action=="point" and side==active_side:
            ang=-1.45+0.12*math.sin(t*1.8+phase)
        elif action=="think" and side==active_side:
            ang=-1.9+0.12*math.sin(t*1.4+phase)
        elif action=="surprise":
            ang=-2.0+0.18*math.sin(t*2.2+phase)
        elif side==active_side:
            ang=-0.8+0.65*math.sin(t*3.0+phase)
        else:
            ang=0.35*math.sin(cycle+(0 if side<0 else math.pi))
        elbow=(shoulder[0]+side*42+int(24*math.cos(ang)),shoulder[1]+int(48*math.sin(ang)))
        hand=(elbow[0]+side*19,elbow[1]+28+int(16*math.sin(t*2+phase)))
        d.line((shoulder,elbow,hand),fill=skin,width=19)
        d.ellipse((hand[0]-10,hand[1]-10,hand[0]+10,hand[1]+10),fill=skin,outline=outline,width=2)
    # Head and stable character features
    hx=x+int(3*math.sin(cycle)); hy=y-83
    d.ellipse((hx-48,hy-54,hx+48,hy+48),fill=skin,outline=outline,width=4)
    if role=="elder":
        d.arc((hx-48,hy-54,hx+48,hy+28),180,360,fill=(245,245,240),width=18)
        d.ellipse((hx-28,hy-6,hx-5,hy+15),outline=(35,45,55),width=3)
        d.ellipse((hx+5,hy-6,hx+28,hy+15),outline=(35,45,55),width=3)
        d.line((hx-5,hy+4,hx+5,hy+4),fill=(35,45,55),width=3)
        d.arc((hx-15,hy+10,hx+15,hy+32),5,170,fill=(120,50,45),width=3)
    else:
        d.arc((hx-45,hy-50,hx+45,hy+8),185,355,fill=(48,35,28),width=15)
        blink=(int(t*1.6+phase)%17==0)
        for ex in (-17,17):
            if blink: d.line((hx+ex-5,hy+1,hx+ex+5,hy+1),fill=dark,width=3)
            else: d.ellipse((hx+ex-4,hy-3,hx+ex+4,hy+8),fill=dark)
        # Lip movement follows narration rhythm, making the speaking character animated.
        mouth=5+int(7*abs(math.sin(t*8+phase)))
        d.ellipse((hx-7,hy+21-mouth/2,hx+7,hy+21+mouth/2),fill=(125,45,48))
    # subtle shirt detail
    d.ellipse((x-7+sway,y+12,x+7+sway,y+26),fill=(255,255,255,90))

def draw_prop(d,scene,t):
    desc=(scene.get("visual_description","")+" "+scene.get("title","")).lower()
    if any(k in desc for k in ("গাছ","বন","tree","forest","পরিবেশ")):
        d.rectangle((1020,280,1065,555),fill=(105,73,48))
        d.ellipse((930,180,1150,390),fill=(48,139,75),outline=(37,105,58),width=5)
        for i in range(3):
            xx=960+i*75+int(5*math.sin(t*2+i)); yy=250+i*18
            d.ellipse((xx,yy,xx+18,yy+18),fill=(255,190,55))
    elif any(k in desc for k in ("বই","পড়া","শিক্ষা","book","school")):
        d.rounded_rectangle((930,360,1120,485),radius=12,fill=(245,235,205),outline=(75,55,45),width=5)
        d.line((1025,365,1025,480),fill=(130,70,55),width=4)
        for j in range(3): d.line((950,390+j*24,1005,390+j*24),fill=(90,125,150),width=3)
    elif any(k in desc for k in ("বিজ্ঞান","ল্যাব","পরীক্ষা","আবিষ্কার","science")):
        d.rounded_rectangle((975,300,1075,475),radius=25,fill=(150,220,230),outline=(55,95,120),width=5)
        d.ellipse((975,420,1075,475),fill=(80,175,195))
        for j in range(5):
            xx=1000+int(18*math.sin(t*2+j)); yy=390-j*17
            d.ellipse((xx,yy,xx+9,yy+9),fill=(255,255,255))
    elif any(k in desc for k in ("বাড়ি","ঘর","গ্রাম","house","home")):
        d.rectangle((950,365,1130,535),fill=(238,206,157),outline=(105,70,50),width=5)
        d.polygon([(930,370),(1040,270),(1150,370)],fill=(160,75,60),outline=(90,50,45))
        d.rectangle((1020,440,1060,535),fill=(110,75,50))
    else:
        # Animated glowing story object
        pulse=10+int(5*math.sin(t*3))
        d.ellipse((1010-pulse,350-pulse,1090+pulse,430+pulse),fill=(255,214,100),outline=(255,250,210),width=4)

def camera_move(im, idx, t):
    """Animated 2D camera with varied shot scale, pan, and gentle tracking."""
    shot = idx % 7
    base_zoom = [1.00, 1.16, 1.30, 1.08, 1.24, 1.12, 1.00][shot]
    zoom = base_zoom + 0.035 * math.sin(t * 0.42 + idx)
    sw, sh = int(W / zoom), int(H / zoom)
    cx = W * (0.50 + 0.10 * math.sin(t * 0.24 + idx * 0.9))
    cy = H * (0.50 + 0.035 * math.sin(t * 0.31 + idx))
    if shot in (0, 6):
        cx += 55 * math.sin(t * 0.18)
    elif shot in (1, 4):
        cx += 85 * math.sin(t * 0.28)
    else:
        cy += 35 * math.sin(t * 0.25)
    left = max(0, min(W - sw, int(cx - sw / 2)))
    top = max(0, min(H - sh, int(cy - sh / 2)))
    crop = im.crop((left, top, left + sw, top + sh))
    return crop.resize((W, H), Image.Resampling.LANCZOS)

def draw_frame(scene,idx,t):
    im=background(idx,t); d=ImageDraw.Draw(im)
    draw_prop(d,scene,t)
    # Deliberately vary staging and shot composition across scenes.
    layouts = [
        [(300,"boy"),(650,"girl"),(970,"elder")],
        [(390,"boy"),(820,"girl")],
        [(500,"boy"),(900,"elder")],
        [(360,"girl"),(820,"boy")],
        [(470,"elder"),(850,"girl")],
        [(640,"boy")],
        [(330,"boy"),(700,"girl"),(990,"elder")]
    ]
    palette={"boy":(35,105,210),"girl":(245,190,45),"elder":(45,135,85)}
    phases={"boy":0.0,"girl":1.7,"elder":3.1}
    actions=["walk","talk","point","run","think","surprise","walk"]
    action=actions[idx % len(actions)]
    for x,role in layouts[idx % len(layouts)]:
        phase=phases[role] + idx*0.83
        offset=int((42 if action=="run" else 26)*math.sin(t*(0.35+idx*.025)+phase))
        ground=370 if role=="elder" else 405
        person(d,x+offset,ground,palette[role],role,t,phase,idx%2,action)
    if idx % 3 != 1:
        ballx=120+int((t*105+idx*130)%(W+100)); bally=540+int(26*math.sin(t*3+idx))
        d.ellipse((ballx-16,bally-16,ballx+16,bally+16),fill=(240,105,65),outline=(255,255,255),width=3)
    return camera_move(im,idx,t)

def render_scene(scene,index,audio,speed,target):
    duration=seconds(audio)/speed
    cmd=["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",str(audio),
         "-t",f"{duration:.3f}","-map","0:v:0","-map","1:a:0",
         "-vf","format=yuv420p","-af",f"atempo={speed:.6f},loudnorm=I=-16:TP=-1.5:LRA=7",
         "-c:v","libx264","-preset","ultrafast","-crf","23","-c:a","aac","-b:a","160k","-shortest",str(target)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        frames=math.ceil(duration*FPS)
        for frame in range(frames):
            t=frame/FPS
            proc.stdin.write(draw_frame(scene,index,t).tobytes())
        proc.stdin.close()
    except Exception:
        proc.kill(); raise
    if proc.wait()!=0: raise RuntimeError(f"FFmpeg failed while rendering animated scene {index+1}")
    print(f"ANIMATED_2D_SCENE_READY {index+1}/7 frames={frames} duration={duration:.1f}s fps={FPS}")

def main():
    doc=json.loads(Path("output/cartoon.json").read_text(encoding="utf-8"))
    WORK.mkdir(parents=True,exist_ok=True); clips=[]
    audio_files=[AUDIO/f"scene-{i+1:02d}.mp3" for i in range(len(doc["scenes"]))]
    for audio in audio_files:
        if not audio.exists(): raise SystemExit(f"Missing narration {audio}")
    total_audio=sum(seconds(audio) for audio in audio_files)
    speed=max(1.0,total_audio/475.0)
    if speed>1.08: raise SystemExit(f"Narration is too long to fit safely ({total_audio:.1f}s; maximum safe source duration is about 513s); regenerate a shorter script.")
    print(f"NARRATION_TOTAL_SECONDS={total_audio:.1f} AUDIO_SPEED_FACTOR={speed:.4f}")
    for i,scene in enumerate(doc["scenes"]):
        target=WORK/f"scene-{i+1:02d}.mp4"
        render_scene(scene,i,AUDIO/f"scene-{i+1:02d}.mp3",speed,target)
        clips.append(target)
    concat=WORK/"concat.txt"
    concat.write_text("".join(f"file '{p.resolve().as_posix()}'\n" for p in clips),encoding="utf-8")
    joined=WORK/"joined.mp4"
    run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(concat),"-c","copy",str(joined)])
    music=Path("output/ambient-music.wav")
    OUT.parent.mkdir(parents=True,exist_ok=True)
    if music.exists():
        run(["ffmpeg","-y","-i",str(joined),"-i",str(music),"-filter_complex",
             "[0:a]volume=1.12[voice];[1:a]volume=0.035[music];[voice][music]amix=inputs=2:duration=first:dropout_transition=2,alimiter=limit=0.95[a]",
             "-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","192k","-shortest",str(OUT)])
    else:
        joined.replace(OUT)
    print(f"CARTOON_RENDER_SUCCESS: {OUT} duration={seconds(OUT):.1f}s")
if __name__=="__main__": main()
