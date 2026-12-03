#!/usr/bin/env python3
"""Create an original, royalty-free ambient instrumental bed for this episode."""
import subprocess, wave
from pathlib import Path
import numpy as np

def media_seconds(path):
    out=subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(path)],text=True)
    return float(out.strip())

def main():
    audio_dir=Path("output/audio/scenes")
    files=sorted(audio_dir.glob("scene-*.mp3"))
    if len(files)!=7: raise SystemExit("Expected seven narration tracks before creating the music bed.")
    seconds=sum(media_seconds(p) for p in files)
    rate=48000
    total=int(seconds*rate)
    # Gentle original ambient progression: Am7, Fmaj7, Cmaj7, G6.
    chords=[
        [110.00,164.81,220.00,261.63],
        [87.31,130.81,174.61,220.00],
        [130.81,164.81,196.00,246.94],
        [98.00,146.83,196.00,246.94],
    ]
    out=Path("output/ambient-music.wav"); out.parent.mkdir(parents=True,exist_ok=True)
    chunk=rate*4
    with wave.open(str(out),"wb") as wav:
        wav.setnchannels(1); wav.setsampwidth(2); wav.setframerate(rate)
        for start in range(0,total,chunk):
            count=min(chunk,total-start)
            t=(np.arange(count,dtype=np.float64)+start)/rate
            chord_index=(t//16).astype(np.int64)%len(chords)
            local=t%16
            # Slow attack/release per chord, avoiding abrupt harmonic changes.
            envelope=np.minimum(1.0,np.minimum(local/2.5,(16-local)/2.5))
            envelope=np.clip(envelope,0.0,1.0)
            swell=0.72+0.28*np.sin(2*np.pi*t/19.0)
            signal=np.zeros(count,dtype=np.float64)
            for voice in range(4):
                freq=np.choose(chord_index,[chords[k][voice] for k in range(4)])
                signal += np.sin(2*np.pi*freq*t + voice*0.31)/(voice+1)
            signal *= envelope*swell*0.018
            pcm=np.clip(signal*32767,-32768,32767).astype("<i2")
            wav.writeframes(pcm.tobytes())
    print(f"ORIGINAL_AMBIENT_MUSIC_READY: {out} | {seconds:.1f}s")

if __name__=="__main__": main()
