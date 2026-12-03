# Exact-base upstream CI evidence — Session 002 reconciliation

Pinned commit: `5f5c9afc6f4d27eabdc45dcf2d9c050781de5555`
Upstream CI run: `45264932710`
Packaging run: `45264932692`
Observed 2026-12-03 through GitHub API. These are exact-base upstream jobs, not candidate-build jobs.

| Job ID | Linux job | Result |
|---:|---|---|
|138009238394|ubuntu:20.04, Pulseaudio|success|
|138009238942|ubuntu:20.04, Portaudio|success|
|138009239294|ubuntu:20.04, Gr-audio|success|
|138009238881|ubuntu:22.04, Pulseaudio|success|
|138009239672|ubuntu:22.04, Portaudio|success|
|138009239002|ubuntu:22.04, Gr-audio|success|
|138009238997|ubuntu:24.04, Pulseaudio|success|
|138009239118|ubuntu:24.04, Portaudio|success|
|138009239543|ubuntu:24.04, Gr-audio|success|
|138009239055|ubuntu:26.04, Pulseaudio|success|
|138009239384|ubuntu:26.04, Portaudio|success|
|138009239170|ubuntu:26.04, Gr-audio|success|

Representative Ubuntu 20.04 packages: CMake 3.16.3, Qt 5.12.8, GNU Radio 3.8.1.0~rc1, gr-osmosdr 0.2.0, PulseAudio dev 13.99.1, PortAudio 19.6.0.
Representative Ubuntu 24.04 packages: CMake 3.28.3, Qt 6.4.2, GNU Radio 3.10.9.2, gr-osmosdr 0.2.5, PulseAudio dev 16.1, PortAudio 19.6.0. CMake identified GNU 13.3.0, Boost 1.83.0 and Python 3.12.3.

Observed configure commands:
`cmake -DLINUX_AUDIO_BACKEND:STRING=Pulseaudio ..`
`cmake -DLINUX_AUDIO_BACKEND:STRING=Portaudio ..`
`cmake -DLINUX_AUDIO_BACKEND:STRING=Gr-audio ..`
All corresponding configure and compile steps have GitHub conclusion `success` and logs end with `[100%] Built target gqrx`. The Ubuntu 24.04 configure logs contain GNU Radio GrPython.cmake CMP0148 developer warnings; they do not prevent the successful build.

Numeric shell exit codes are not printed in the retrieved log excerpts, so none is invented; the GitHub step/job conclusion is the recorded success oracle.

Non-Linux: run `45264932710` also has Windows CI plus macOS 15 Intel/arm Portaudio/Gr-audio jobs successful. Run `45264932692` has successful AppImage, Windows, macOS x86_64 and arm64 package jobs.

Pinned-tree test inventory found no tests directory, test source paths, `enable_testing()`, or `add_test()`. Upstream CI has no behavioral test step. Zero tests is therefore an explicit coverage gap.
