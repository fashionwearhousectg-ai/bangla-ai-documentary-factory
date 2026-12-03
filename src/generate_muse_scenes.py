#!/usr/bin/env python3
"""Generate one short Muse AI visual for each fixed documentary scene."""
import subprocess
import sys
from pathlib import Path

SCENE_PROMPTS = [
    "Cinematic deep ocean documentary footage, photorealistic underwater wide shot, blue ocean surface seen from below with sunlight rays fading into dark abyss, slow descending camera, scientifically plausible, premium BBC nature documentary, 16:9, no text, no captions, no logos, no watermark.",
    "Cinematic photorealistic deep sea zone, rare bioluminescent jellyfish and an anglerfish drifting in near-total darkness, subtle blue bioluminescence, slow smooth camera movement, premium natural history documentary, 16:9, no text, no captions, no logos, no watermark.",
    "Photorealistic underwater exploration of the Mariana Trench Challenger Deep, tiny research submersible with powerful lights descending beside a vast dark trench wall, immense scale, cinematic slow camera, scientific documentary, 16:9, no text, no captions, no logos, no watermark.",
    "Photorealistic aerial-to-underwater cinematic view of the mid-ocean ridge, enormous underwater mountain chain, tectonic plates slowly separating with subtle volcanic glow, scientifically grounded documentary visualization, 16:9, no text, no captions, no logos, no watermark.",
    "Photorealistic hydrothermal vents on the deep ocean floor, black smoker chimneys releasing dark mineral plumes, tube worms and small crustaceans nearby, dramatic but scientifically plausible, slow camera, premium documentary, 16:9, no text, no captions, no logos, no watermark.",
    "Cinematic underwater mapping mission, autonomous underwater vehicle gliding above rugged seafloor while sonar-like scanning beams sweep across terrain, realistic research technology, premium science documentary, 16:9, no text, no captions, no logos, no watermark.",
    "Cinematic closing shot of the blue planet seen from space, ocean currents subtly visible as elegant natural patterns, slow pullback, inspiring premium science documentary ending, photorealistic, 16:9, no text, no captions, no logos, no watermark.",
]

def main():
    out = Path("output/muse-scenes")
    out.mkdir(parents=True, exist_ok=True)
    for i, prompt in enumerate(SCENE_PROMPTS, 1):
        target = out / f"scene-{i:02d}.mp4"
        print(f"Generating Muse scene {i}/{len(SCENE_PROMPTS)}", flush=True)
        subprocess.run([
            sys.executable, "src/muse_video_client.py",
            "--prompt", prompt, "--duration", "10",
            "--size", "16:9", "--timeout", "1800",
            "--output", str(target),
        ], check=True)
        if not target.exists() or target.stat().st_size < 10000:
            raise SystemExit(f"Muse scene {i} was not downloaded correctly.")
    print(f"All {len(SCENE_PROMPTS)} Muse scenes generated.")

if __name__ == "__main__":
    main()
