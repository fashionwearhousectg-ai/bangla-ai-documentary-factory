import argparse
import asyncio
from pathlib import Path

import edge_tts


async def main() -> None:
    parser = argparse.ArgumentParser(description="Create a Bengali documentary voiceover.")
    parser.add_argument("--input", default="input/first-documentary-voiceover.txt")
    parser.add_argument("--output", default="output/audio/first-documentary-voiceover.mp3")
    parser.add_argument("--voice", default="bn-BD-PradeepNeural")
    parser.add_argument("--rate", default="-8%")
    parser.add_argument("--pitch", default="-5Hz")
    args = parser.parse_args()

    source = Path(args.input)
    if not source.exists():
        raise SystemExit(f"Voiceover text not found: {source}")

    text = source.read_text(encoding="utf-8").strip()
    if not text:
        raise SystemExit("Voiceover text is empty.")

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)

    communicate = edge_tts.Communicate(
        text=text,
        voice=args.voice,
        rate=args.rate,
        pitch=args.pitch,
    )
    await communicate.save(str(output))
    if not output.exists() or output.stat().st_size < 1000:
        raise SystemExit("TTS did not produce a valid audio file.")

    print(f"Voiceover saved to {output} ({output.stat().st_size} bytes)")


if __name__ == "__main__":
    asyncio.run(main())
