# TX rate-conversion qualification manifest

Production candidate: `7fedd50bbf47c37443bae69f5cc09f4ed36d4d80`
Workflow commit: `9b90a0f3a40509dc68f3204d61592ed305d29928`
Workflow run: `47044414830`
Conclusion: success
Run window: 2026-12-03T05:41:29Z — 2026-12-03T05:46:50Z

## Tested matrix

Ubuntu 20.04/22.04/24.04/26.04 × PulseAudio/PortAudio/Gr-audio, plus Ubuntu 24.04 ASan+UBSan. Exactly five CTests were required and executed.

## Representative rate metrics

- 48,000 Hz: actual 9,600 / expected 9,600; count deficit 0; sideband suppression 63.9679 dB; carrier suppression 326.098 dB.
- 96,000 Hz: actual 16,384 / expected 19,200; deficit 2,816 (14.67%); sideband suppression 53.1427 dB; carrier suppression 49.8083 dB.
- 480,000 Hz: actual 94,070 / expected 96,000; deficit 1,930 (2.01%); sideband suppression 57.2955 dB; carrier suppression 60.769 dB.
- 1,920,000 Hz: actual 383,520 / expected 384,000; deficit 480 (0.125%); sideband suppression 57.9579 dB; carrier suppression 59.3617 dB.
- 2,400,000 Hz: actual 477,901 / expected 480,000; deficit 2,099 (0.437%); sideband suppression 72.861 dB; carrier suppression 57.5679 dB.

The test was green because its pre-run sample-count bound allowed up to max(4,096 samples, 2%). The 96 kHz result is nevertheless architecturally unacceptable for a burst/PTT completeness claim. The evidence is retained as a discovered defect, not reinterpreted as a pass.

## Artifact IDs / digests

- sanitizer 15690286820 — sha256:45d399ec07b662b5927c86fdf2c6279e7c2ca3fa9270c876b28fbbb4503ca608
- 20.04 PortAudio 15689894642 — sha256:3d9b509382f638a55ec36e5b5785fef1f6d35c4679995844a112b7a2f45895b7
- 24.04 PortAudio 15690116942 — sha256:4a42a1d8392d8bcb36a3962af1141314bd6a31021d7f2d7360edef986c9a0abf
- full remaining artifact IDs/digests are available on run 47044414830 and are preserved in the mission history.

No physical SDR or RF behavior is inferred.
