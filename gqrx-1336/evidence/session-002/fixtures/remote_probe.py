#!/usr/bin/env python3
import argparse, json, socket, time
def send(f,s,cmd,n=1):
    s.sendall((cmd+"\n").encode()); out=[]
    for _ in range(n):
        line=f.readline()
        if not line: raise RuntimeError(f"EOF waiting for {cmd!r}")
        out.append(line.decode(errors="replace").rstrip("\r\n"))
    return out
def main():
    p=argparse.ArgumentParser(); p.add_argument("--host",default="127.0.0.1"); p.add_argument("--port",type=int,default=7356); p.add_argument("--out",default="remote-trace.json"); a=p.parse_args()
    trace=[]
    with socket.create_connection((a.host,a.port),timeout=5) as s:
        f=s.makefile("rb",buffering=0)
        cases=[("f",1),("m",2),("U DSP 1",1),("u DSP",1),("F 100010000",1),("f",1),("M AM 10000",1),("m",2),("L AF -12.5",1),("l AF",1),("F 100000000",1),("f",1),("M USB 2700",1),("m",2),("U RECORD 1",1),("u RECORD",1)]
        for cmd,n in cases: trace.append({"cmd":cmd,"reply":send(f,s,cmd,n)}); time.sleep(.05)
        time.sleep(.5)
        for cmd,n in [("U RECORD 0",1),("u RECORD",1),("U DSP 0",1),("u DSP",1)]: trace.append({"cmd":cmd,"reply":send(f,s,cmd,n)}); time.sleep(.05)
    open(a.out,"w",encoding="utf-8").write(json.dumps(trace,indent=2)); print(json.dumps(trace,indent=2))
if __name__=="__main__": main()
