# Strict feature-foundation qualification — run 47040154778

- Workflow: `Gqrx feature foundation qualification`
- Mission workflow head: `639d1ea97a49cdc7d8fb20a254340fbdcce0561a`
- Production repository: `aprashnasuraj2-dev/gqrx`
- Production candidate: `607a822fe230193ca7cabd2410c72deac0e330d7`
- Candidate tree: `e395847fe68ea76a6f067211a2a569423f16114c`
- Result: 12/12 Linux build/test matrix jobs successful; sanitizer job successful.
- No physical SDR validation is represented by this run.

## Matrix

All combinations completed successfully:
- Ubuntu 20.04 / Qt 5.12.8: PulseAudio, PortAudio, Gr-audio
- Ubuntu 22.04 / Qt 6.2.4: PulseAudio, PortAudio, Gr-audio
- Ubuntu 24.04 / Qt 6: PulseAudio, PortAudio, Gr-audio
- Ubuntu 26.04 / Qt 6: PulseAudio, PortAudio, Gr-audio
- Ubuntu 24.04: ASan+UBSan foundation tests

Each matrix job configured and full-built Gqrx, required exactly three discovered CTests, executed those three tests, and validated package metadata according to the workflow. Representative raw logs were manually inspected:
- Qt5 / Ubuntu 20.04 / Gr-audio, job `144026177726`: CMake 3.16.3, Qt 5.12.8, full `gqrx` target built, 3/3 tests passed.
- Qt5 / Ubuntu 20.04 / PortAudio, job `144026177690`: CMake 3.16.3, Qt 5.12.8, full `gqrx` target built, 3/3 tests passed.
- Qt6 / Ubuntu 22.04 / PulseAudio, job `144026177868`: CMake 3.22.1, Qt 6.2.4, full `gqrx` target built, 3/3 tests passed.
- ASan+UBSan / Ubuntu 24.04, job `144026177251`: actual `gqrx_tx_foundation_test`, `gqrx_tx_dsp_reference_test`, and `gqrx_tx_settings_test` targets built; exactly 3 tests discovered; 3/3 passed. No ASan/UBSan finding appeared in the inspected test output.

This is foundation qualification only. It does not validate a TX flowgraph, microphone path, PTT/RPC integration, RF-off behavior, latency, padding, physical device identity, or hardware reacquisition.

## Job manifest

| Job | ID | Result |
|---|---:|---|
| ASan+UBSan Ubuntu 24.04 | 144026177251 | success |
| Ubuntu 20.04 / PortAudio | 144026177690 | success |
| Ubuntu 20.04 / PulseAudio | 144026177717 | success |
| Ubuntu 24.04 / PortAudio | 144026177724 | success |
| Ubuntu 20.04 / Gr-audio | 144026177726 | success |
| Ubuntu 26.04 / PortAudio | 144026177752 | success |
| Ubuntu 22.04 / PortAudio | 144026177760 | success |
| Ubuntu 26.04 / PulseAudio | 144026177763 | success |
| Ubuntu 26.04 / Gr-audio | 144026177807 | success |
| Ubuntu 22.04 / Gr-audio | 144026177828 | success |
| Ubuntu 24.04 / PulseAudio | 144026177845 | success |
| Ubuntu 22.04 / PulseAudio | 144026177868 | success |
| Ubuntu 24.04 / Gr-audio | 144026177891 | success |

## Artifact manifest

| Artifact | ID | SHA-256 digest |
|---|---:|---|
| feature-foundation-0-Pulseaudio | 15687778338 | 009452ea16e1549079d56827e3700684c9a308af7cdb6bff36062f0881576550 |
| feature-foundation-1-Portaudio | 15688153801 | 084aebab4a32b74761988b4e9a6354ba409a1ed0f33ee96094c2c9d887ccb369 |
| feature-foundation-2-Gr-audio | 15687907964 | f33dfcda5f98d05f611e9f83339c8a96bf348a9f64253a35760141a839f6ca52 |
| feature-foundation-3-Pulseaudio | 15686384344 | a04e9ac0b61a5c1199f9abd0ad3b9e59f4d3d4b52e2967f31a2ef60e4b72967c |
| feature-foundation-4-Portaudio | 15687319285 | bd898c2b9b657262fc82c9141178aa52d8ecf21592ca86f05143871b27ee5ca6 |
| feature-foundation-5-Gr-audio | 15686494081 | 430e9898b568217977f9658b74bdb5c247963ea1cc5ecb815252a9c4768019f9 |
| feature-foundation-6-Pulseaudio | 15687693720 | 26413d2d0d0a44a852d95df5810f8cfb31dffc7b54138a247e194a8f63ddb6ef |
| feature-foundation-7-Portaudio | 15687438010 | 45f2d0a998b68ed6e0e93176189c812016bacb597bcf269155bcb3b3bd869aed |
| feature-foundation-8-Gr-audio | 15688094503 | f4d20ec4448332330e8846c7931b1908d742aba83b2f1036746077e230c31f9f |
| feature-foundation-9-Pulseaudio | 15687398016 | 1903fc20a406eec784656be33f9597ee2854d6279ea0979e100702e8d91a3ef5 |
| feature-foundation-10-Portaudio | 15687303247 | 4f7452305d51f5ee88c0432a3b111c3a51fb9df41deeb2472b64274a3dcd8576 |
| feature-foundation-11-Gr-audio | 15686954589 | 1656d244e4cb1c769ce717ae3991eb41b6e98b1dab88c32c9d3bd9a483fdade7 |
| feature-foundation-sanitizer | 15687353766 | f2f8502fd6802d848c44dad73971981ed341a3940090e7a5b215622f6a03d361 |

All artifacts were created 2026-12-03 and are configured to expire 2027-03-03. This manifest keeps durable identifiers/digests after artifact expiry.
