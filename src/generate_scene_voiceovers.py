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
    return re.sub(r"\s+", " ", str(value or "")).strip()


async def synthesize(text, output, voice, rate, pitch):
    last_error = None
    for attempt in range(1, 5):
        try:
            communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch)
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
    parser.add_argument("--story-json", default=None)
    parser.add_argument("--input", default=None, help="Legacy text input; one paragraph per scene")
    parser.add_argument("--output-dir", default="output/audio/scenes")
    parser.add_argument("--voice", default=VOICE)
    parser.add_argument("--rate", default="-2%")
    parser.add_argument("--pitch", default="+1Hz")
    args = parser.parse_args()

    if args.story_json:
        story_path = Path(args.story_json)
        if not story_path.exists():
            raise SystemExit(f"Story JSON not found: {story_path}")
        story = json.loads(story_path.read_text(encoding="utf-8"))
        raw_scenes = story.get("scenes")
        if not isinstance(raw_scenes, list) or len(raw_scenes) < 3:
            raise SystemExit("Story JSON must contain at least three scenes")
        narrations = [clean_narration(scene.get("narration", "")) for scene in raw_scenes]
        source_mode = "story-json"
    elif args.input:
        source = Path(args.input)
        if not source.exists():
            raise SystemExit(f"Voiceover source not found: {source}")
        raw = source.read_text(encoding="utf-8").strip()
        narrations = [clean_narration(part) for part in re.split(r"\n\s*\n", raw) if part.strip()]
        source_mode = "legacy-text"
    else:
        story_path = Path("output/cartoon.json")
        if not story_path.exists():
            raise SystemExit("Provide --story-json or --input")
        story = json.loads(story_path.read_text(encoding="utf-8"))
        raw_scenes = story.get("scenes")
        if not isinstance(raw_scenes, list) or len(raw_scenes) < 3:
            raise SystemExit("Story JSON must contain at least three scenes")
        narrations = [clean_narration(scene.get("narration", "")) for scene in raw_scenes]
        source_mode = "story-json-default"

    if len(narrations) < 1 or any(not text for text in narrations):
        raise SystemExit("Narration source contains an empty scene; refusing incomplete audio generation")

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    # Prevent stale tracks from a previous run being mixed into this episode.
    for old_file in output_dir.glob("scene-*.mp3"):
        old_file.unlink()

    print(f"TTS_SOURCE={source_mode} TTS_SCENE_COUNT={len(narrations)}", flush=True)
    for index, narration in enumerate(narrations, start=1):
        output = output_dir / f"scene-{index:02d}.mp3"
        await synthesize(narration, output, args.voice, args.rate, args.pitch)
        print(f"Generated narration scene {index}/{len(narrations)}: {output} ({output.stat().st_size} bytes)", flush=True)

    generated = sorted(output_dir.glob("scene-*.mp3"))
    if len(generated) != len(narrations):
        raise SystemExit(f"Narration track count mismatch: expected {len(narrations)}, generated {len(generated)}")
    print(f"TTS_COMPLETE tracks={len(generated)}", flush=True)


if __name__ == "__main__":
    asyncio.run(main())
