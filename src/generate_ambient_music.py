#!/usr/bin/env python3
"""Create an original ambient music bed matched to the episode's actual scene count."""
import json
import re
import subprocess
import wave
from pathlib import Path

import numpy as np


def media_seconds(path):
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        text=True,
    )
    return float(out.strip())


def main():
    story_path = Path("output/cartoon.json")
    if not story_path.exists():
        raise SystemExit("Missing output/cartoon.json; cannot determine expected narration tracks")
    story = json.loads(story_path.read_text(encoding="utf-8"))
    scenes = story.get("scenes")
    if not isinstance(scenes, list) or len(scenes) < 3:
        raise SystemExit("Story JSON has no valid scene list (minimum 3)")

    audio_dir = Path("output/audio/scenes")
    expected = len(scenes)
    files = [audio_dir / f"scene-{i:02d}.mp3" for i in range(1, expected + 1)]
    missing = [str(path) for path in files if not path.exists() or path.stat().st_size < 1000]
    if missing:
        raise SystemExit(
            f"Narration incomplete: story has {expected} scenes, "
            f"but {len(missing)} expected audio tracks are missing/invalid: {missing}"
        )

    # Reject unexpected numbered tracks instead of silently mixing stale files.
    actual = sorted(
        p for p in audio_dir.glob("scene-*.mp3")
        if re.fullmatch(r"scene-\\d+\\.mp3", p.name)
    )
    if len(actual) != expected:
        raise SystemExit(
            f"Narration track count mismatch: story scenes={expected}, audio tracks={len(actual)}"
        )

    seconds = sum(media_seconds(p) for p in files)
    rate = 48000
    total = int(seconds * rate)
    chords = [
        [110.00, 164.81, 220.00, 261.63],
        [87.31, 130.81, 174.61, 220.00],
        [130.81, 164.81, 196.00, 246.94],
        [98.00, 146.83, 196.00, 246.94],
    ]
    out = Path("output/ambient-music.wav")
    out.parent.mkdir(parents=True, exist_ok=True)
    chunk = rate * 4
    with wave.open(str(out), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(rate)
        for start in range(0, total, chunk):
            count = min(chunk, total - start)
            t = (np.arange(count, dtype=np.float64) + start) / rate
            chord_index = (t // 16).astype(np.int64) % len(chords)
            local = t % 16
            envelope = np.minimum(1.0, np.minimum(local / 2.5, (16 - local) / 2.5))
            envelope = np.clip(envelope, 0.0, 1.0)
            swell = 0.72 + 0.28 * np.sin(2 * np.pi * t / 19.0)
            signal = np.zeros(count, dtype=np.float64)
            for voice in range(4):
                freq = np.choose(chord_index, [chords[k][voice] for k in range(4)])
                signal += np.sin(2 * np.pi * freq * t + voice * 0.31) / (voice + 1)
            signal *= envelope * swell * 0.018
            pcm = np.clip(signal * 32767, -32768, 32767).astype("<i2")
            wav.writeframes(pcm.tobytes())
    print(f"ORIGINAL_AMBIENT_MUSIC_READY: {out} | scenes={expected} | narration={seconds:.1f}s", flush=True)


if __name__ == "__main__":
    main()
