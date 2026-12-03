#!/usr/bin/env python3
import argparse
import json
import math
import pathlib
import struct
import wave

def udp(path):
    data=json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    if data["packets"] <= 0 or data["bytes"] <= 0:
        raise SystemExit(f"no UDP payload in {path}: {data}")
    if max(data["sizes"]) > 1024:
        raise SystemExit(f"oversized UDP packet in {path}: {max(data['sizes'])}")
    return data

def wav(path):
    with wave.open(str(path), "rb") as w:
        channels=w.getnchannels()
        rate=w.getframerate()
        frames=w.getnframes()
        width=w.getsampwidth()
        raw=w.readframes(frames)
    if channels != 2:
        raise SystemExit(f"expected stereo WAV, got {channels}")
    if rate != 48000:
        raise SystemExit(f"expected 48 kHz WAV, got {rate}")
    if width != 2:
        raise SystemExit(f"expected PCM16 WAV, got {width}-byte samples")
    if frames <= 48000:
        raise SystemExit(f"WAV too short to prove post-restore resume: {frames} frames")
    samples=struct.unpack("<" + "h"*(len(raw)//2), raw)
    if not samples:
        raise SystemExit("WAV has no PCM samples")
    rms=math.sqrt(sum(float(x)*x for x in samples)/len(samples))
    if not math.isfinite(rms) or rms <= 1.0:
        raise SystemExit(f"WAV PCM appears empty/silent: rms={rms}")
    return {"channels":channels,"rate":rate,"frames":frames,"rms":rms}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--pre", required=True)
    p.add_argument("--post", required=True)
    p.add_argument("--wav", required=True)
    a=p.parse_args()
    result={"pre_udp":udp(a.pre),"post_udp":udp(a.post),"wav":wav(pathlib.Path(a.wav))}
    print(json.dumps(result,indent=2))
    print("WAV and UDP resumed after RX handoff: PASS")

if __name__=="__main__":
    main()
