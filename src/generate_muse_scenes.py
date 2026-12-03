#!/usr/bin/env python3
"""Generate seven distinct, policy-conscious Muse AI clips for a documentary."""
import json
import re
import subprocess
import sys
from pathlib import Path

# Muse may answer with text instead of a video when a prompt requests graphic
# violence. For those scenes, switch to a non-violent visual treatment rather
# than resubmitting the same rejected prompt.
RISKY_VISUAL_TERMS = re.compile(
    r"\b(war|warfare|battle|battlefield|combat|fight|fighting|"
    r"shoot|shooting|gunfire|rifle|weapon|bomb|bombing|explosion|"
    r"blood|bloody|wound|wounded|injury|injured|kill|killed|"
    r"killing|death|dead body|corpse|massacre|attack|attacked|"
    r"execution|torture|violence|violent)\b",
    re.IGNORECASE,
)


def build_safe_prompt(scene):
    title = str(scene.get("title", "Historical documentary scene"))
    visual = str(scene.get("visual_prompt", ""))
    if RISKY_VISUAL_TERMS.search(title + " " + visual):
        print(
            "MUSE_SAFE_VISUAL_FALLBACK: replacing potentially graphic scene "
            f"with a non-violent historical treatment ({title})",
            flush=True,
        )
        return (
            "Create a respectful, historically grounded, non-violent "
            "documentary visual about an important historical period. "
            "Show period-accurate archival photographs, old newspapers and "
            "documents, historical maps, landscapes, architecture, cultural "
            "locations, memorials, and ordinary civilians in daily life. "
            "Use cinematic photorealistic documentary footage, natural "
            "camera movement, professional lighting, 16:9. Do not depict "
            "combat, weapons, firing, explosions, injuries, blood, corpses, "
            "or physical harm. No text, captions, logos, or watermark."
        )
    return (
        visual
        + " Cinematic photorealistic documentary footage, natural realistic "
        "motion, professional lighting, 16:9. Non-graphic, non-violent "
        "historical treatment; no combat, weapons, injuries, blood, or "
        "physical harm. No text, captions, logos, or watermark."
    )


def main():
    plan = json.loads(
        Path("output/documentary.json").read_text(encoding="utf-8")
    )
    scenes = plan["scenes"]
    if len(scenes) != 7:
        raise SystemExit("Daily documentary must contain exactly seven scenes.")

    out = Path("output/muse-scenes")
    out.mkdir(parents=True, exist_ok=True)

    for i, scene in enumerate(scenes, 1):
        target = out / f"scene-{i:02d}.mp4"
        prompt = build_safe_prompt(scene)
        print(
            f"Generating unique Muse scene {i}/7: {scene['title']}",
            flush=True,
        )
        try:
            subprocess.run(
                [
                    sys.executable,
                    "src/muse_video_client.py",
                    "--prompt",
                    prompt,
                    "--duration",
                    "10",
                    "--size",
                    "16:9",
                    "--timeout",
                    "1800",
                    "--output",
                    str(target),
                ],
                check=True,
            )
        except subprocess.CalledProcessError as exc:
            raise SystemExit(
                f"Muse scene {i}/7 failed. The workflow stops here rather "
                "than spending more time retrying an identical rejected prompt."
            ) from exc

        if not target.exists() or target.stat().st_size < 10000:
            raise SystemExit(
                f"Muse scene {i} was not downloaded correctly."
            )

    print("All seven topic-specific Muse visuals generated.")


if __name__ == "__main__":
    main()
