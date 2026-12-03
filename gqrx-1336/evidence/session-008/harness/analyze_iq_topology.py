#!/usr/bin/env python3
import argparse
import cmath
import math
import pathlib
import struct

def read_complex(path):
    data=path.read_bytes()
    if len(data) % 8:
        raise SystemExit(f"unaligned complex-float file size: {len(data)}")
    vals=[]
    for i in range(0,len(data),8):
        re,im=struct.unpack_from("<ff",data,i)
        if not (math.isfinite(re) and math.isfinite(im)):
            raise SystemExit("non-finite IQ sample")
        vals.append(complex(re,im))
    return vals

def tone_power(samples, rate, hz):
    # The fixture encodes the distinguishing tone in the amplitude envelope.
    n=len(samples)
    total=0j
    for i,z in enumerate(samples):
        amp=abs(z)
        total += amp * cmath.exp(-2j*math.pi*hz*i/rate)
    return abs(total)**2 / max(1,n*n)

def classify(samples, rate):
    p1=tone_power(samples,rate,1000.0)
    p2=tone_power(samples,rate,2000.0)
    return {"p1k":p1,"p2k":p2,"dominant_hz":1000 if p1>p2 else 2000}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("recording")
    ap.add_argument("--rate",type=float,default=240000.0)
    ap.add_argument("--window-ms",type=float,default=200.0)
    a=ap.parse_args()

    path=pathlib.Path(a.recording)
    vals=read_complex(path)
    n=int(a.rate*a.window_ms/1000.0)
    if len(vals) < 4*n:
        raise SystemExit(f"recording too short: {len(vals)} samples, need at least {4*n}")

    first=classify(vals[:n],a.rate)
    last=classify(vals[-n:],a.rate)
    print(f"samples={len(vals)} first={first} last={last}")

    if not (first["p1k"] > first["p2k"]*10.0):
        raise SystemExit("first recording window is not fixture A / 1 kHz")
    if not (last["p2k"] > last["p1k"]*10.0):
        raise SystemExit("final recording window is not fixture B / 2 kHz")
    print("IQ recorder producer migrated across source/decimation changes: PASS")

if __name__=="__main__":
    main()
