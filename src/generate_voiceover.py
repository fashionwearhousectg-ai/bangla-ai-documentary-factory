import argparse
from pathlib import Path

import edge_tts


async def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="input/voiceover_sample.txt")
    parser.add_argument("--output", default="output/audio/voiceover-sample.mp3")
    parser.add_argument("--voice", default="bn-BD-PradeepNeural")
    parser.add_argument("--rate", default="-8%")
    parser.add_argument("--pitch", default="-3Hz")
    args = parser.parse_args()

    text = Path(args.input).read_text(encoding="utf-8").strip()
    if not text:
        raise SystemExit("Voiceover input is empty.")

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

    print(f"Voiceover saved: {output} ({output.stat().st_size} bytes)")


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
