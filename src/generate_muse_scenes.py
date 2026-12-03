#!/usr/bin/env python3
"""Generate seven distinct Muse AI clips from today's generated documentary plan."""
import json, subprocess, sys
from pathlib import Path

def main():
    plan=json.loads(Path("output/documentary.json").read_text(encoding="utf-8"))
    scenes=plan["scenes"]
    if len(scenes)!=7: raise SystemExit("Daily documentary must contain exactly seven scenes.")
    out=Path("output/muse-scenes"); out.mkdir(parents=True,exist_ok=True)
    for i,scene in enumerate(scenes,1):
        target=out/f"scene-{i:02d}.mp4"
        prompt=scene["visual_prompt"] + " Cinematic photorealistic documentary footage, natural realistic motion, professional lighting, 16:9, no text, no captions, no logos, no watermark."
        print(f"Generating unique Muse scene {i}/7: {scene['title']}",flush=True)
        subprocess.run([sys.executable,"src/muse_video_client.py","--prompt",prompt,"--duration","10","--size","16:9","--timeout","1800","--output",str(target)],check=True)
        if not target.exists() or target.stat().st_size<10000:
            raise SystemExit(f"Muse scene {i} was not downloaded correctly.")
    print("All seven topic-specific Muse visuals generated.")
if __name__=="__main__": main()
