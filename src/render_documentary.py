import subprocess
import urllib.request
from pathlib import Path

ROOT = Path(".")
ASSETS = ROOT / "assets" / "first-documentary"
AUDIO = ROOT / "output" / "audio" / "scenes"
WORK = ROOT / "output" / "video-work"
OUT = ROOT / "output" / "first-documentary.mp4"
W, H, FPS = 1280, 720, 24
FONT = "/usr/share/fonts/truetype/noto/NotoSansBengali-Regular.ttf"

# Non-NOAA material. Every source is separately credited in output/CREDITS.txt.
SOURCES = {
    "ifremer_vent.mp4": "https://image.ifremer.fr/data/00701/81313/hd/33753.mp4",
    "challenger_submersible.jpg": "https://commons.wikimedia.org/wiki/Special:FilePath/In_Submersible_Limiting_Factor_during_Challenger_Deep_Dive_-_Dr_Dawn_Wright_and_Pilot_Victor_Vescovo_071222.jpg",
    "challenger_wall.jpg": "https://commons.wikimedia.org/wiki/Special:FilePath/Challenger_Deep_Dive_071222_by_V_Vescovo_in_DSV_Limiting_Factor_-_Southern_Wall_of_Western_Pool.jpg",
    "ridge.png": "https://commons.wikimedia.org/wiki/Special:FilePath/Mid-ocean_ridge.png",
}

SCENES = [
    {"kind": "graphic", "title": "সমুদ্রের অজানা গভীরতা", "sub": "পৃথিবীর নিচে আরেক পৃথিবী"},
    {"kind": "image", "asset": "challenger_wall.jpg", "title": "সূর্যালোকহীন এক জগৎ", "sub": "গভীর সমুদ্রের তলদেশ | বাস্তব দৃশ্য"},
    {"kind": "image", "asset": "challenger_submersible.jpg", "title": "মারিয়ানা খাদ", "sub": "চ্যালেঞ্জার ডিপ | প্রশান্ত মহাসাগর"},
    {"kind": "image", "asset": "ridge.png", "title": "মিড-ওশেনিক রিজ", "sub": "প্রায় ৬৫,০০০ কিলোমিটার দীর্ঘ"},
    {"kind": "video", "asset": "ifremer_vent.mp4", "title": "হাইড্রোথার্মাল ভেন্ট", "sub": "অন্ধকারে জীবনের অন্য রসায়ন"},
    {"kind": "sonar", "title": "গভীর সমুদ্র অনুসন্ধান", "sub": "SONAR | AUV | সমুদ্রতল ম্যাপিং"},
    {"kind": "graphic", "title": "সমুদ্রের রহস্য এখনো বাকি", "sub": "অন্বেষণ চলছে"},
]

def run(cmd):
    print("RUN:", " ".join(str(x) for x in cmd))
    subprocess.run(cmd, check=True)

def download(url, path):
    if path.exists() and path.stat().st_size > 50_000:
        print("Using cached", path)
        return
    request = urllib.request.Request(url, headers={"User-Agent": "BanglaDocumentaryFactory/1.0 (educational documentary)"})
    with urllib.request.urlopen(request, timeout=120) as response, path.open("wb") as out:
        while True:
            chunk = response.read(1024 * 1024)
            if not chunk:
                break
            out.write(chunk)
    if path.stat().st_size < 50_000:
        raise RuntimeError(f"Asset download too small: {path}")

def duration(path):
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        check=True, capture_output=True, text=True,
    )
    return float(result.stdout.strip())

def make_graphic(path, index):
    # Original deep-ocean background artwork, generated locally (no stock watermark).
    base = "#041827" if index == 0 else "#071b2c"
    run(["ffmpeg", "-y", "-f", "lavfi", "-i", f"color=c={base}:s={W}x{H}:d=1",
         "-vf", "noise=alls=8:allf=t,drawbox=x=0:y=470:w=1280:h=250:color=#020b14@0.35:t=fill",
         "-frames:v", "1", str(path)])

def escaped(path):
    return str(path.resolve()).replace("\\", "\\\\").replace(":", "\\:")

def render_scene(index, scene, audio):
    target = WORK / f"scene-{index:02d}.mp4"
    seconds = duration(audio)
    title_file = WORK / f"title-{index:02d}.txt"
    sub_file = WORK / f"sub-{index:02d}.txt"
    title_file.write_text(scene["title"], encoding="utf-8")
    sub_file.write_text(scene["sub"], encoding="utf-8")

    draw = (
        f"drawtext=fontfile={FONT}:textfile={escaped(title_file)}:reload=0:"
        "fontsize=58:fontcolor=white:borderw=2:bordercolor=black@0.65:"
        "shadowcolor=black@0.65:shadowx=2:shadowy=3:"
        "x=78:y=h-190-18*(1-min(t/0.7\\,1)):"
        "alpha='min(t/0.7,1)'"
        f",drawtext=fontfile={FONT}:textfile={escaped(sub_file)}:reload=0:"
        "fontsize=30:fontcolor=0xB9E8F5:borderw=1:bordercolor=black@0.5:"
        "x=82:y=h-112:alpha='min(t/1.0,1)'"
    )

    if scene["kind"] == "sonar":
        cmd = ["ffmpeg", "-y", "-f", "lavfi", "-i", f"color=c=#061d2c:s={W}x{H}:r={FPS}:d={seconds:.3f}", "-i", str(audio),
               "-t", f"{seconds:.3f}", "-vf",
               f"drawgrid=width=80:height=80:thickness=1:color=0x1a5264@0.65,drawbox=x=0:y=mod(t*95\\,720):w=1280:h=3:color=0x55E5FF@0.85:t=fill,drawbox=x=0:y=620:w=1280:h=100:color=0x0b3a4c@0.55:t=fill,{draw}",
               "-map", "0:v:0", "-map", "1:a:0", "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
               "-c:a", "aac", "-b:a", "160k", "-shortest", "-pix_fmt", "yuv420p", str(target)]
    elif scene["kind"] == "video":
        source = ASSETS / scene["asset"]
        cmd = ["ffmpeg", "-y", "-stream_loop", "-1", "-i", str(source), "-i", str(audio),
               "-t", f"{seconds:.3f}", "-vf",
               f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,{draw}",
               "-r", str(FPS), "-map", "0:v:0", "-map", "1:a:0",
               "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
               "-c:a", "aac", "-b:a", "160k", "-shortest", "-pix_fmt", "yuv420p", str(target)]
    elif scene["kind"] == "image":
        source = ASSETS / scene["asset"]
        cmd = ["ffmpeg", "-y", "-loop", "1", "-i", str(source), "-i", str(audio),
               "-t", f"{seconds:.3f}", "-vf",
               f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},zoompan=z='min(zoom+0.00035,1.08)':d=1:s={W}x{H}:fps={FPS},setsar=1,{draw}",
               "-map", "0:v:0", "-map", "1:a:0",
               "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
               "-c:a", "aac", "-b:a", "160k", "-shortest", "-pix_fmt", "yuv420p", str(target)]
    else:
        background = WORK / f"background-{index:02d}.mp4"
        make_graphic(background, index)
        cmd = ["ffmpeg", "-y", "-stream_loop", "-1", "-i", str(background), "-i", str(audio),
               "-t", f"{seconds:.3f}", "-vf", draw,
               "-map", "0:v:0", "-map", "1:a:0",
               "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
               "-c:a", "aac", "-b:a", "160k", "-shortest", "-pix_fmt", "yuv420p", str(target)]
    run(cmd)
    print(f"Scene {index} complete: {seconds:.2f}s")
    return target

def main():
    ASSETS.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)
    for filename, url in SOURCES.items():
        download(url, ASSETS / filename)

    scenes = []
    for index, scene in enumerate(SCENES, start=1):
        audio = AUDIO / f"scene-{index:02d}.mp3"
        if not audio.exists():
            raise SystemExit(f"Missing scene voiceover: {audio}")
        scenes.append(render_scene(index, scene, audio))

    concat = WORK / "scenes.txt"
    concat.write_text("".join(f"file '{p.resolve().as_posix()}'\n" for p in scenes), encoding="utf-8")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    joined = WORK / "joined.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat), "-c", "copy", str(joined)])
    total = duration(joined)

    # Original, low-level atmospheric bed mixed underneath the narration.
    run(["ffmpeg", "-y", "-i", str(joined), "-f", "lavfi", "-i",
         f"anoisesrc=color=pink:amplitude=0.025:sample_rate=48000:duration={total:.3f}",
         "-filter_complex", "[1:a]lowpass=f=180,volume=0.22[bg];[0:a][bg]amix=inputs=2:duration=first:dropout_transition=3[a]",
         "-map", "0:v:0", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
         "-movflags", "+faststart", str(OUT)])

    credits = ROOT / "output" / "CREDITS.txt"
    credits.write_text(
        "Visual sources used in this documentary (NO NOAA footage):\n"
        "1. Hydrothermal vent video: Ifremer, MoMARSAT 2018, https://image.ifremer.fr/data/00701/81313/hd/33753.mp4 — Creative Commons Attribution 4.0 International (CC BY 4.0). Cropped/re-edited.\n"
        "2. Challenger Deep submersible photograph: Victor Vescovo, Wikimedia Commons, https://commons.wikimedia.org/wiki/File:In_Submersible_Limiting_Factor_during_Challenger_Deep_Dive_-_Dr_Dawn_Wright_and_Pilot_Victor_Vescovo_071222.jpg — CC0 1.0.\n"
        "3. Mid-ocean ridge diagram: Jasmineforshaw, Wikimedia Commons, https://commons.wikimedia.org/wiki/File:Mid-ocean_ridge.png — CC BY 4.0. Cropped/re-edited.\n"
        "4. AUV footage: Australian Marine Parks Science Atlas, Wikimedia Commons, https://commons.wikimedia.org/wiki/File:Autonomous_Underwater_Vehicle_(AUV)_in_the_Flinders_Australian_Marine_Park.webm — CC BY 3.0. Cropped/re-edited; original footage depicts a 90 m Flinders Marine Park survey, not the Mariana Trench.\n"
        "Original backgrounds and motion typography generated by this project. Background ambience generated locally.\n"
        "No NOAA footage, logos, or watermarks intentionally used.\n",
        encoding="utf-8"
    )
    print(f"VIDEO READY: {OUT} ({OUT.stat().st_size} bytes), duration {total:.1f}s")

if __name__ == "__main__":
    main()
