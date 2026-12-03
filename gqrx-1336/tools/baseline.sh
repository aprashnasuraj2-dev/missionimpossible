#!/usr/bin/env bash
# Prepared, not run against Gqrx in Session 001. Run on connected, dependency-equipped host.
set -euo pipefail
if [[ $# != 3 ]]; then echo 'Usage: baseline.sh /absolute/path/to/checkout /absolute/path/to/external/evidence Qt5|Qt6' >&2; exit 2; fi
src=$(realpath "$1"); ev=$(realpath -m "$2"); qt=$3
case "$qt" in Qt5) flag=FORCE_QT5;; Qt6) flag=FORCE_QT6;; *) exit 2;; esac
case "$ev/" in "$src/"*) echo 'Evidence must be outside checkout' >&2; exit 2;; esac
mkdir -p "$ev"
run=$(mktemp -d "$ev/baseline-$qt-XXXXXXXX")
exec > >(tee "$run/commands.log") 2>&1
trap 'rc=$?; printf "exit=%s\n" "$rc"; printf "%s\n" "$rc" > "$run/exit-code.txt"' EXIT
set -x
date -u
cat /etc/os-release
cmake --version
c++ --version
git -C "$src" status --porcelain
[[ -z $(git -C "$src" status --porcelain) ]]
[[ $(git -C "$src" rev-parse HEAD) == 5f5c9afc6f4d27eabdc45dcf2d9c050781de5555 ]]
[[ $(git -C "$src" rev-parse 'HEAD^{tree}') == 71e09e4cb27cc2e036c9f1c500dcd6db136aed86 ]]
if command -v dpkg-query >/dev/null; then dpkg-query -W > "$run/packages.tsv"; fi
backend=${GQRX_AUDIO_BACKEND:-Pulseaudio}
cmake -S "$src" -B "$run/build" -D"$flag"=ON -DCMAKE_BUILD_TYPE=Release -DLINUX_AUDIO_BACKEND="$backend"
cmake --build "$run/build" --parallel "${JOBS:-2}"
ctest --test-dir "$run/build" -N | tee "$run/test-inventory.log"
# No registered tests is an explicit gap, not a successful test pass.
if grep -Eq 'Total Tests: 0$' "$run/test-inventory.log"; then
  echo 'NO REGISTERED TESTS: baseline behavior checks still required.'
else
  ctest --test-dir "$run/build" --output-on-failure --no-tests=error
fi
# A successful build alone does not satisfy the receiver behavior baseline.
