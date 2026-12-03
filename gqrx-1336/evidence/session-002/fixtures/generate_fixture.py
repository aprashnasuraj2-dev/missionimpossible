#!/usr/bin/env python3
import argparse, math, pathlib, struct

def write_iq(path, tone_hz, rate, seconds):
    n=int(rate*seconds)
    with path.open("wb") as out:
        for i in range(n):
            amp=0.55+0.30*math.sin(2.0*math.pi*tone_hz*i/rate)
            out.write(struct.pack("<ff", amp, 0.0))

def write_cfg(path, iq, rate, center, wav_dir, iq_dir, include_version=True):
    dev=f"file={iq.as_posix()},rate={rate},freq={center},repeat=true,throttle=true"
    version = "configversion=4\\n" if include_version else ""
    path.write_text(f"""[General]\n{version}crashed=false\n[input]
device="{dev}"
sample_rate={rate}
frequency={center}
[receiver]
demod=AM
filter_low_cut=-5000
filter_high_cut=5000
[audio]
gain=-60
rec_dir={wav_dir.as_posix()}
udp_host=127.0.0.1
udp_port=7355
udp_stereo=false
[baseband]
rec_dir={iq_dir.as_posix()}
rec_format=Raw
decimation=1
[remote_control]
enabled=true
port=7356
""", encoding="utf-8")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--out", default="generated")
    p.add_argument("--sample-rate", type=int, default=240000)
    p.add_argument("--seconds", type=float, default=2.0)
    p.add_argument("--center-hz", type=int, default=100000000)
    a=p.parse_args()
    out=pathlib.Path(a.out).resolve(); out.mkdir(parents=True, exist_ok=True)
    wav_dir=out/"recordings"; wav_dir.mkdir(exist_ok=True)
    iq_dir=out/"iq-recordings"; iq_dir.mkdir(exist_ok=True)
    one=out/"am_1khz.cf32"; two=out/"am_2khz.cf32"
    write_iq(one,1000.0,a.sample_rate,a.seconds)
    write_iq(two,2000.0,a.sample_rate,a.seconds)
    write_cfg(out/"baseline-a.conf",one,a.sample_rate,a.center_hz,wav_dir,iq_dir)
    write_cfg(out/"baseline-b.conf",two,a.sample_rate,a.center_hz,wav_dir,iq_dir)
    write_cfg(out/"legacy-missing-version.conf",one,a.sample_rate,a.center_hz,wav_dir,iq_dir, include_version=False)
    print(f"generated {one.stat().st_size} bytes per IQ fixture; samples={int(a.sample_rate*a.seconds)}")
if __name__=="__main__": main()
