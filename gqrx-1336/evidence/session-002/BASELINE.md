# Session 002 exact-base evidence

Pinned source: gqrx-sdr/gqrx and fork master at commit 5f5c9afc6f4d27eabdc45dcf2d9c050781de5555, tree 71e09e4cb27cc2e036c9f1c500dcd6db136aed86.

## Upstream GitHub Actions evidence
The upstream repository has successful push CI for this exact commit:
- CI run 45264932710, success, run number 1925.
- Build run 45264932692, success, run number 1127.
Observed CI jobs included Windows; Linux Ubuntu 20.04/22.04/24.04/26.04 across Pulseaudio, Portaudio and Gr-audio; and macOS combinations. Build artifacts for AppImage, macOS x86_64/arm64 and Windows were successful.
The base repository does not register an automated test suite via enable_testing/add_test/QTest searches; existing CI is primarily compile/package/metadata validation. Do not call this a behavioral test pass.

## Exact AppImage artifact
Upstream build artifact id 14861993620 was downloaded.
ZIP SHA256: 63de63af8d21f1c1f17b07b012230dcd1f65d7e5a9718dd443872031f4d3ec91 (matched GitHub artifact digest).
AppImage: Gqrx-v2.17.7-29-g5f5c9af-x86_64.AppImage
AppImage SHA256: c0cfa925f7288b72825338e0636ec52dae17bf3de0b31879830f08f385212913
Extracted binary SHA256: f5f304a9569306f3f4183332912fb4212a90aa86001c0fe31f46947b499422f2

Executed under Xvfb with APPIMAGE_EXTRACT_AND_RUN=1:
- --help exited 0 and reported Gqrx v2.17.7-29-g5f5c9af.
- -l exited 0 and listed no configs in the isolated environment.
A full receiver GUI baseline was blocked because this container does not provide a PulseAudio daemon. No RX/audio/record/UDP behavior is claimed as tested.

## Local toolchain limitation
Debian 13 container has Git/CMake/C++/Ninja/pkg-config but not GNU Radio, gr-osmosdr, Qt5/Qt6, UHD, HackRF, libiio or SoapySDR development packages. DNS/package installation was unavailable in Session 001. This remains a local build limitation, not a source failure.

## Qualification workflow
missionimpossible contains .github/workflows/gqrx-qualification.yml and gqrx-1336/TARGET_REF to check out an exact fork SHA and build a Linux matrix while storing evidence outside the production branch. Commits made through the GitHub connector did not spawn Actions, so this runner has not produced a qualification run yet. It is ready for a normal human/web push or dispatch later; do not count it as executed.
