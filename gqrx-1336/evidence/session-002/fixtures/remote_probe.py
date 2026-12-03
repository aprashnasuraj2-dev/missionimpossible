#!/usr/bin/env python3
import argparse, json, socket, time

def send(f,s,cmd,n=1):
    s.sendall((cmd+"\n").encode())
    out=[]
    for _ in range(n):
        line=f.readline()
        if not line:
            raise RuntimeError(f"EOF waiting for {cmd!r}")
        out.append(line.decode(errors="replace").rstrip("\r\n"))
    return out

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--host",default="127.0.0.1")
    p.add_argument("--port",type=int,default=7356)
    p.add_argument("--out",default="remote-trace.json")
    a=p.parse_args()
    trace=[]
    with socket.create_connection((a.host,a.port),timeout=5) as s:
        f=s.makefile("rb",buffering=0)
        def record(cmd,n=1,pause=.05):
            trace.append({"cmd":cmd,"reply":send(f,s,cmd,n)})
            time.sleep(pause)

        record("f")
        record("m",2)
        record("U DSP 1")
        record("u DSP")

        # Record raw source data before any receiver retune/demod changes.
        record("U IQRECORD 1")
        record("u IQRECORD")
        time.sleep(.5)
        record("U IQRECORD 0")
        record("u IQRECORD")
        record("l STRENGTH")

        # Exercise existing remote-control receiver state.
        record("F 100010000")
        record("f")
        record("M AM 10000")
        record("m",2)
        record("L AF -12.5")
        record("l AF")
        record("F 100000000")
        record("f")
        record("M USB 2700")
        record("m",2)

        # Exercise WAV recording from the live RX chain.
        record("U RECORD 1")
        record("u RECORD")
        time.sleep(.5)
        record("U RECORD 0")
        record("u RECORD")

        record("U DSP 0")
        record("u DSP")

    with open(a.out,"w",encoding="utf-8") as out:
        json.dump(trace,out,indent=2)
    print(json.dumps(trace,indent=2))

if __name__=="__main__": main()
