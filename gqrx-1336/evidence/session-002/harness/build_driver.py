#!/usr/bin/env python3
import argparse
import json
import pathlib
import shlex
import subprocess

def run(cmd, cwd, log_path):
    with open(log_path, "w", encoding="utf-8") as log:
        log.write("$ " + shlex.join(cmd) + "\n")
        p = subprocess.run(cmd, cwd=cwd, stdout=log, stderr=subprocess.STDOUT, text=True)
        log.write(f"exit={p.returncode}\n")
    if p.returncode:
        raise SystemExit(p.returncode)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build", required=True)
    ap.add_argument("--source", required=True)
    ap.add_argument("--output", required=True)
    args = ap.parse_args()

    build = pathlib.Path(args.build).resolve()
    source = pathlib.Path(args.source).resolve()
    output = pathlib.Path(args.output).resolve()

    commands = json.loads((build / "compile_commands.json").read_text(encoding="utf-8"))
    entry = next(x for x in commands if x["file"].replace("\\", "/").endswith("/src/applications/gqrx/main.cpp"))
    compile_cmd = list(entry.get("arguments") or shlex.split(entry["command"]))
    obj = output.with_suffix(".o")

    replaced_source = False
    for i, token in enumerate(compile_cmd):
        norm = token.replace("\\", "/")
        if norm.endswith("/src/applications/gqrx/main.cpp"):
            compile_cmd[i] = str(source)
            replaced_source = True
        elif token == "-o" and i + 1 < len(compile_cmd):
            compile_cmd[i + 1] = str(obj)
    if not replaced_source:
        raise SystemExit("main.cpp token not found in compile command")

    run(compile_cmd, entry["directory"], str(output) + ".compile.log")

    link_file = build / "src" / "CMakeFiles" / "gqrx.dir" / "link.txt"
    link_cmd = shlex.split(link_file.read_text(encoding="utf-8").strip())
    replaced_obj = False
    for i, token in enumerate(link_cmd):
        norm = token.replace("\\", "/")
        if norm.endswith("/applications/gqrx/main.cpp.o"):
            link_cmd[i] = str(obj)
            replaced_obj = True
        elif token == "-o" and i + 1 < len(link_cmd):
            link_cmd[i + 1] = str(output)
    if not replaced_obj:
        raise SystemExit("main.cpp.o token not found in link command")

    run(link_cmd, build / "src", str(output) + ".link.log")
    if not output.is_file():
        raise SystemExit("driver output missing")

    pathlib.Path(str(output) + ".commands.txt").write_text(
        "compile: " + shlex.join(compile_cmd) + "\n" +
        "link: " + shlex.join(link_cmd) + "\n",
        encoding="utf-8",
    )
    print(output)

if __name__ == "__main__":
    main()
