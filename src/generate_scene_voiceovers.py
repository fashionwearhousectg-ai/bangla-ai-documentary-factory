import argparse
import asyncio
from pathlib import Path

import edge_tts

VOICE = "bn-BD-NabanitaNeural"


def paragraphs_from_file(path: Path):
    text = path.read_text(encoding="utf-8").strip()
    return [part.strip() for part in text.split("\n\n") if part.strip()]


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="input/first-documentary-voiceover.txt")
    parser.add_argument("--output-dir", default="output/audio/scenes")
    parser.add_argument("--voice", default=VOICE)
    parser.add_argument("--rate", default="-2%")
    parser.add_argument("--pitch", default="+1Hz")
    args = parser.parse_args()

    source = Path(args.input)
    if not source.exists():
        raise SystemExit(f"Voiceover source not found: {source}")
    paragraphs = paragraphs_from_file(source)
    if len(paragraphs) != 7:
        raise SystemExit(f"Expected 7 narration paragraphs/scenes, found {len(paragraphs)}. Update the scene map before rendering.")

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    for index, paragraph in enumerate(paragraphs, start=1):
        output = output_dir / f"scene-{index:02d}.mp3"
        communicate = edge_tts.Communicate(
            text=paragraph,
            voice=args.voice,
            rate=args.rate,
            pitch=args.pitch,
        )
        await communicate.save(str(output))
        if not output.exists() or output.stat().st_size < 1000:
            raise SystemExit(f"TTS failed for scene {index}")
        print(f"Generated narration scene {index}: {output} ({output.stat().st_size} bytes)")


if __name__ == "__main__":
    asyncio.run(main())
