import subprocess
from pathlib import Path

ROOT = Path(".")
WORK = ROOT / "output" / "video-work"
AUDIO = ROOT / "output" / "audio" / "scenes"
OUT = ROOT / "output" / "first-documentary.mp4"
W, H, FPS = 1280, 720, 24
FONT = "/usr/share/fonts/truetype/noto/NotoSansBengali-Regular.ttf"

# Original explanatory visuals: no third-party download, NOAA, or watermark.
SCENES = [
    {"theme": "opening", "title": "সমুদ্রের অজানা গভীরতা", "sub": "পৃথিবীর নিচে আরেক পৃথিবী"},
    {"theme": "dark", "title": "সূর্যালোকহীন এক জগৎ", "sub": "অন্ধকারেও টিকে আছে প্রাণ"},
    {"theme": "trench", "title": "মারিয়ানা খাদ", "sub": "চ্যালেঞ্জার ডিপ | প্রশান্ত মহাসাগর"},
    {"theme": "ridge", "title": "মিড-ওশেনিক রিজ", "sub": "প্রায় ৬৫,০০০ কিলোমিটার দীর্ঘ"},
    {"theme": "vent", "title": "হাইড্রোথার্মাল ভেন্ট", "sub": "অন্ধকারে জীবনের অন্য রসায়ন"},
    {"theme": "sonar", "title": "গভীর সমুদ্র অনুসন্ধান", "sub": "SONAR | AUV | সমুদ্রতল ম্যাপিং"},
    {"theme": "ending", "title": "সমুদ্রের রহস্য এখনো বাকি", "sub": "অন্বেষণ চলছে"},
]

def run(cmd):
    print("RUN:", " ".join(str(x) for x in cmd))
    subprocess.run(cmd, check=True)

def duration(path):
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        check=True, capture_output=True, text=True,
    )
    return float(result.stdout.strip())

def escaped(path):
    return str(path.resolve()).replace("\\", "\\\\").replace(":", "\\:")

def visual_filter(theme):
    base = "format=yuv420p"
    if theme == "opening":
        return "drawgrid=width=80:height=80:thickness=1:color=0x16465c@0.28," + base
    if theme == "dark":
        return "drawgrid=width=120:height=120:thickness=1:color=0x12364a@0.22,drawbox=x=0:y=480:w=1280:h=240:color=0x020a12@0.8:t=fill," + base
    if theme == "trench":
        return ("drawbox=x=0:y=0:w=420:h=720:color=0x0b3c56@0.55:t=fill,"
                "drawbox=x=420:y=0:w=440:h=720:color=0x04101d@0.85:t=fill,"
                "drawbox=x=860:y=0:w=420:h=720:color=0x0b3c56@0.55:t=fill,"
                "drawbox=x=420:y=500:w=440:h=220:color=0x01060b@0.9:t=fill," + base)
    if theme == "ridge":
        return ("drawgrid=width=90:height=90:thickness=1:color=0x1b5365@0.3,"
                "drawbox=x=0:y=500:w=1280:h=220:color=0x03111d@0.85:t=fill,"
                "drawbox=x=280:y=390:w=180:h=110:color=0x14506a@0.9:t=fill,"
                "drawbox=x=460:y=300:w=180:h=200:color=0x1b6a80@0.95:t=fill,"
                "drawbox=x=640:y=360:w=180:h=140:color=0x14506a@0.9:t=fill,"
                "drawbox=x=820:y=410:w=180:h=90:color=0x10445e@0.9:t=fill," + base)
    if theme == "vent":
        return ("drawgrid=width=100:height=100:thickness=1:color=0x153b4a@0.25,"
                "drawbox=x=0:y=570:w=1280:h=150:color=0x02070b@0.95:t=fill,"
                "drawbox=x=560:y=430:w=70:h=140:color=0x303a40@1:t=fill,"
                "drawbox=x=520:y=410:w=150:h=35:color=0x46525a@1:t=fill,"
                "drawbox=x=580:y=330:w=28:h=85:color=0x4b3030@0.9:t=fill,"
                "drawbox=x=540:y=270:w=110:h=55:color=0x1c5360@0.55:t=fill," + base)
    if theme == "sonar":
        return ("drawgrid=width=80:height=80:thickness=1:color=0x1a5264@0.65,"
                "drawbox=x=0:y=mod(t*95\\,720):w=1280:h=3:color=0x55E5FF@0.85:t=fill,"
                "drawbox=x=0:y=620:w=1280:h=100:color=0x0b3a4c@0.55:t=fill," + base)
    return "drawgrid=width=100:height=100:thickness=1:color=0x16465c@0.25," + base

def render_scene(index, scene, audio):
    target = WORK / f"scene-{index:02d}.mp4"
    seconds = duration(audio)
    title_file = WORK / f"title-{index:02d}.txt"
    sub_file = WORK / f"sub-{index:02d}.txt"
    title_file.write_text(scene["title"], encoding="utf-8")
    sub_file.write_text(scene["sub"], encoding="utf-8")
    typography = (
        f"drawtext=fontfile={FONT}:textfile={escaped(title_file)}:reload=0:"
        "fontsize=58:fontcolor=white:borderw=2:bordercolor=black@0.65:"
        "shadowcolor=black@0.65:shadowx=2:shadowy=3:"
        "x=78:y=h-190-18*(1-min(t/0.7\\,1)):alpha='min(t/0.7,1)'"
        f",drawtext=fontfile={FONT}:textfile={escaped(sub_file)}:reload=0:"
        "fontsize=30:fontcolor=0xB9E8F5:borderw=1:bordercolor=black@0.5:"
        "x=82:y=h-112:alpha='min(t/1.0,1)'"
    )
    background = WORK / f"background-{index:02d}.mp4"
    run(["ffmpeg", "-y", "-f", "lavfi", "-i",
         f"color=c=#061827:s={W}x{H}:r={FPS}:d={seconds:.3f}",
         "-vf", visual_filter(scene["theme"]), "-an", "-c:v", "libx264",
         "-preset", "ultrafast", "-pix_fmt", "yuv420p", str(background)])
    run(["ffmpeg", "-y", "-i", str(background), "-i", str(audio),
         "-t", f"{seconds:.3f}", "-vf", typography,
         "-map", "0:v:0", "-map", "1:a:0",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
         "-c:a", "aac", "-b:a", "160k", "-shortest",
         "-pix_fmt", "yuv420p", str(target)])
    print(f"Scene {index} complete: {seconds:.2f}s ({scene['theme']})")
    return target

def main():
    WORK.mkdir(parents=True, exist_ok=True)
    scenes = []
    for index, scene in enumerate(SCENES, start=1):
        audio = AUDIO / f"scene-{index:02d}.mp3"
        if not audio.exists():
            raise SystemExit(f"Missing scene voiceover: {audio}")
        scenes.append(render_scene(index, scene, audio))
    concat = WORK / "scenes.txt"
    concat.write_text("".join(f"file '{p.resolve().as_posix()}'\\n" for p in scenes), encoding="utf-8")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    joined = WORK / "joined.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat), "-c", "copy", str(joined)])
    total = duration(joined)
    run(["ffmpeg", "-y", "-i", str(joined), "-f", "lavfi", "-i",
         f"anoisesrc=color=pink:amplitude=0.018:sample_rate=48000:duration={total:.3f}",
         "-filter_complex", "[1:a]lowpass=f=180,volume=0.16[bg];[0:a][bg]amix=inputs=2:duration=first:dropout_transition=3[a]",
         "-map", "0:v:0", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
         "-movflags", "+faststart", str(OUT)])
    credits = ROOT / "output" / "CREDITS.txt"
    credits.write_text(
        "Visuals: original illustrative motion graphics generated locally by Bangla AI Documentary Factory.\\n"
        "No NOAA footage, third-party stock footage, logos, or watermarks are used in this render.\\n"
        "Background ambience: original low-level audio generated locally.\\n"
        "Note: trench, ridge and hydrothermal vent visuals are explanatory illustrations, not authentic expedition footage.\\n",
        encoding="utf-8"
    )
    print(f"VIDEO READY: {OUT} ({OUT.stat().st_size} bytes), duration {total:.1f}s")

if __name__ == "__main__":
    main()
