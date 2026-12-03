#!/usr/bin/env python3
import argparse, hashlib, json, socket, time
def main():
    p=argparse.ArgumentParser(); p.add_argument("--host",default="127.0.0.1"); p.add_argument("--port",type=int,default=7355); p.add_argument("--seconds",type=float,default=2.0); p.add_argument("--out",default="udp-capture.json"); a=p.parse_args()
    h=hashlib.sha256(); packets=total=0; sizes=[]
    s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); s.bind((a.host,a.port)); s.settimeout(.2); end=time.monotonic()+a.seconds
    while time.monotonic()<end:
        try: data,_=s.recvfrom(65535)
        except socket.timeout: continue
        packets+=1; total+=len(data); sizes.append(len(data)); h.update(data)
    result={"packets":packets,"bytes":total,"sizes":sizes,"sha256":h.hexdigest()}
    open(a.out,"w",encoding="utf-8").write(json.dumps(result,indent=2)); print(json.dumps(result,indent=2))
if __name__=="__main__": main()
