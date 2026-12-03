#!/usr/bin/env python3
import argparse
import json
import socket
import time

def send(file, sock, cmd, lines=1):
    sock.sendall((cmd + "\n").encode())
    out = []
    for _ in range(lines):
        line = file.readline()
        if not line:
            raise RuntimeError(f"EOF waiting for {cmd!r}")
        out.append(line.decode(errors="replace").rstrip("\r\n"))
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=7356)
    ap.add_argument("--out", required=True)
    ap.add_argument("--configure", action="store_true")
    args = ap.parse_args()

    trace = []
    with socket.create_connection((args.host, args.port), timeout=5) as sock:
        f = sock.makefile("rb", buffering=0)
        def record(cmd, n=1):
            reply = send(f, sock, cmd, n)
            trace.append({"cmd": cmd, "reply": reply})
            time.sleep(0.05)
            return reply

        if args.configure:
            assert record("U DSP 1") == ["RPRT 0"]
            assert record("F 100010000") == ["RPRT 0"]
            assert record("M USB 2700") == ["RPRT 0"]
            assert record("L AF -12.5") == ["RPRT 0"]

        record("u DSP")
        record("f")
        record("m", 2)
        record("l AF")

    with open(args.out, "w", encoding="utf-8") as out:
        json.dump(trace, out, indent=2)
    print(json.dumps(trace, indent=2))

if __name__ == "__main__":
    main()
