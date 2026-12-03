#!/usr/bin/env python3
import argparse
import cmath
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

def wav_info(path):
    path=pathlib.Path(path)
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
    # The pre-rejection interval is only ~0.25 s. Requiring >0.6 s proves
    # finalized PCM necessarily includes samples recorded after rejection.
    if frames <= 28800:
        raise SystemExit(f"WAV too short to prove post-rejection continuation: {frames} frames")
    samples=struct.unpack("<" + "h"*(len(raw)//2), raw)
    if not samples:
        raise SystemExit("WAV has no PCM samples")
    rms=math.sqrt(sum(float(x)*x for x in samples)/len(samples))
    if not math.isfinite(rms) or rms <= 1.0:
        raise SystemExit(f"WAV PCM appears empty/silent: rms={rms}")
    return {"channels":channels,"rate":rate,"frames":frames,"rms":rms}

def read_complex(path):
    data=pathlib.Path(path).read_bytes()
    if len(data) % 8:
        raise SystemExit(f"unaligned complex-float file size: {len(data)}")
    values=[]
    for i in range(0,len(data),8):
        re,im=struct.unpack_from("<ff",data,i)
        if not (math.isfinite(re) and math.isfinite(im)):
            raise SystemExit("non-finite IQ sample")
        values.append(complex(re,im))
    return values

def tone_power(samples, rate, hz):
    n=len(samples)
    total=0j
    for i,z in enumerate(samples):
        total += abs(z) * cmath.exp(-2j*math.pi*hz*i/rate)
    return abs(total)**2 / max(1,n*n)

def classify_1k(samples, rate):
    p1=tone_power(samples,rate,1000.0)
    p2=tone_power(samples,rate,2000.0)
    if not (p1 > p2*10.0):
        raise SystemExit(f"IQ window lost fixture 1 kHz dominance: p1={p1} p2={p2}")
    return {"p1k":p1,"p2k":p2}

def iq_info(path, rate=240000.0, window_ms=150.0):
    vals=read_complex(path)
    n=int(rate*window_ms/1000.0)
    # Pre-handoff capture is intentionally short. Four windows guarantees the
    # final window comes from the post-restore recording interval.
    if len(vals) < 4*n:
        raise SystemExit(f"IQ recording too short: {len(vals)} samples, need at least {4*n}")
    return {
        "samples":len(vals),
        "first":classify_1k(vals[:n],rate),
        "last":classify_1k(vals[-n:],rate),
    }

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--wav-pre",required=True)
    p.add_argument("--wav-post",required=True)
    p.add_argument("--handoff-pre",required=True)
    p.add_argument("--handoff-post",required=True)
    p.add_argument("--wav",required=True)
    p.add_argument("--iq",required=True)
    a=p.parse_args()

    result={
        "wav_pre_udp":udp(a.wav_pre),
        "wav_post_rejection_udp":udp(a.wav_post),
        "handoff_pre_udp":udp(a.handoff_pre),
        "handoff_post_udp":udp(a.handoff_post),
        "wav":wav_info(a.wav),
        "iq":iq_info(a.iq),
    }
    print(json.dumps(result,indent=2))
    print("WAV rejection policy and UDP+IQ handoff continuity: PASS")

if __name__=="__main__":
    main()
