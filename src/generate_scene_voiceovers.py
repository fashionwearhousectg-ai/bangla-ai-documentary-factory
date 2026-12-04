import argparse
import asyncio
import json
import re
from pathlib import Path

import edge_tts

VOICE = "bn-BD-PradeepNeural"


def clean_narration(value):
    # A scene is one narration unit. Internal blank lines must never create
    # extra audio tracks.
    return re.sub(r"\\s+", " ", str(value or "")).strip()


async def synthesize(text, output, voice, rate, pitch):
    last_error = None
    for attempt in range(1, 5):
        try:
            communicate = edge_tts.Communicate(
                text=text,
                voice=voice,
                rate=rate,
                pitch=pitch,
            )
            await communicate.save(str(output))
            if output.exists() and output.stat().st_size >= 1000:
                return
            raise RuntimeError("TTS returned an empty or undersized audio file")
        except Exception as exc:
            last_error = exc
            if output.exists():
                output.unlink()
            if attempt < 4:
                delay = min(5 * attempt, 15)
                print(f"TTS_RETRY scene_file={output.name} attempt={attempt} wait={delay}s error={exc!r}", flush=True)
                await asyncio.sleep(delay)
    raise RuntimeError(f"TTS failed after 4 attempts for {output.name}: {last_error!r}")


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--story-json", default="output/cartoon.json")
    parser.add_argument("--output-dir", default="output/audio/scenes")
    parser.add_argument("--voice", default=VOICE)
    parser.add_argument("--rate", default="-2%")
    parser.add_argument("--pitch", default="+1Hz")
    args = parser.parse_args()

    story_path = Path(args.story_json)
    if not story_path.exists():
        raise SystemExit(f"Story JSON not found: {story_path}")
    story = json.loads(story_path.read_text(encoding="utf-8"))
    scenes = story.get("scenes")
    if not isinstance(scenes, list) or len(scenes) < 3:
        raise SystemExit("Story JSON must contain at least three scenes")

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    # Remove old numbered tracks so a retry can never mix episodes or counts.
    for old_file in output_dir.glob("scene-*.mp3"):
        old_file.unlink()

    print(f"TTS_SCENE_COUNT={len(scenes)}", flush=True)
    for index, scene in enumerate(scenes, start=1):
        narration = clean_narration(scene.get("narration", ""))
        if not narration:
            raise SystemExit(f"Scene {index} has empty narration; refusing to create an incomplete episode")
        output = output_dir / f"scene-{index:02d}.mp3"
        await synthesize(narration, output, args.voice, args.rate, args.pitch)
        print(f"Generated narration scene {index}/{len(scenes)}: {output} ({output.stat().st_size} bytes)", flush=True)

    generated = sorted(output_dir.glob("scene-*.mp3"))
    if len(generated) != len(scenes):
        raise SystemExit(f"Narration track count mismatch: expected {len(scenes)}, generated {len(generated)}")
    print(f"TTS_COMPLETE tracks={len(generated)}", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
