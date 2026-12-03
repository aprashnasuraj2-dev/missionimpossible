# Qualification protocol and observed qualification results
Evidence directory per session and candidate SHA; command lines, raw stdout/stderr, exit status, tool/driver versions, fixture SHA256, test seed, platform, test count and skipped reasons. Never overwrite evidence; hash manifest. All quantitative thresholds below are to be set from specifications/reference and human agreement BEFORE running candidate tests; not measured claims.

| Test family | Oracle / evidence |
|---|---|
| Baseline | exact clean base, actual build and CTest discovery, deterministic file-backed RX captures, mode/gain/config/recording/UDP checks |
| DSP | known input, analytical reference, actual GNU Radio output, sample count, transient exclusion policy and FFT method; AM modulation depth/distortion, USB/LSB opposite-sideband and carrier, NFM deviation and occupied bandwidth |
| Ownership | fake backend records identity, acquire/release/start/stop; unsupported, ambiguous, device reordered/disconnected, injected failure at each operation; no calls to another device |
| State machine | table-driven transition coverage plus seeded long-run tests; target hundreds of PTT cycles (planned); check state/ownership invariant at each event, no false success after error |
| Buffers | distinct epochs and markers, bounded storage, no software replay; quantify starts/ends and latency, driver buffers separately |
| GUI | Qt tests or real UI smoke, PTT focus/keyboard/disabled states, event-loop responsiveness, setting round trip, capability controls |
| Remote | actual TCP loopback with Hamlib client semantics, valid/invalid commands, disconnect/contending clients, legacy replies; no external transmit |
| RX regression | same fixture and config, base vs candidate outputs, gain/mode/frequency/recording/UDP, Save As, source lifecycle and documented tolerances |
| Sanitizer | ASan/UBSan, TSan where feasible, changed paths, raw reports and exclusions |
| Physical | qualified human, conducted/shielded setup only, no OTA. USRP, HackRF One, PlutoSDR; device/firmware/driver versions, appropriate load/attenuation/filter, capture instrument and calibration, actual RF-off and identity, latency/drop/replay, spectral checks and uncertainty |

Counterexamples: successful sink construction may select wrong radio; successful stop may leave driver/RF state uncertain; no tests discovered is not green; passing mock tests cannot qualify physical transition; a crash gone after graph change does not establish root cause without baseline reproduction. Release gate requires exact candidate evidence; any change affecting a passed test invalidates affected evidence.

## Predetermined modulation acceptance thresholds

These thresholds were fixed before GNU Radio TX implementation:
- AM: depth 0.50 +/-0.01 on a deterministic full-scale 1 kHz tone; peak magnitude <=1.001; upper/lower sideband imbalance <=0.2 dB.
- USB/LSB: >=40 dB opposite-sideband suppression at 300, 1000 and 3000 Hz after transient removal; >=40 dB residual-carrier suppression. A 257-tap Hamming Hilbert design was selected because the independent filter model predicts 47.846621 dB worst-case image rejection across 300-3000 Hz; 129 taps predicts only 16.339571 dB and is rejected.
- NFM: 0.5-level 1 kHz tone with 5 kHz full-scale setting gives 2.5 kHz peak deviation +/-1%; magnitude ripple <=0.1%; 99% occupied bandwidth measured and reported, with <=20 kHz initial software compatibility guard.
- Any miss is FAIL until implementation/design is corrected. A threshold is not relaxed after seeing candidate results without a new independently justified design decision.


## Deterministic baseline fixture kit
Session 002 adds `evidence/session-002/fixtures/generate_fixture.py`, `remote_probe.py` and `udp_capture.py`. The generator emits two little-endian complex-float32 AM fixtures at 240 ksps for 2 seconds each, using gr-osmosdr repeat/throttle file-source configs:
- 1 kHz envelope: 3,840,000 bytes; SHA256 `285bdb2e258429487ea5c2e85afbfc30ad73ef050bbeed522b7c3a6f4960cc0a`
- 2 kHz envelope: 3,840,000 bytes; SHA256 `cc1b1c90187cecced6ddb74eab07f7330a3e5d1f7538ca27402345107a303ad4`

Observed fixture-only checks: `python3 -m py_compile generate_fixture.py remote_probe.py udp_capture.py` exit 0; generator exit 0. These are not Gqrx behavioral results. A real baseline run must still capture DSP on/off, frequency/mode/gain commands, WAV and IQ recording, UDP streaming, A→B→A source switching, Save As state preservation and clean shutdown. GUI-only actions remain unexecuted until a dependency-equipped GUI runner is available.


## Session 002 exact-baseline runtime qualification — run 47038060823

Hosted workflow `Gqrx pinned baseline runtime` ran against exact Gqrx commit `5f5c9afc6f4d27eabdc45dcf2d9c050781de5555`, tree `71e09e4cb27cc2e036c9f1c500dcd6db136aed86`, on Ubuntu 24.04.5 / GCC 13.3.0 / CMake 3.31.6 / GNU Radio 3.10.9 / gr-osmosdr 0.2.0.0 / Qt 6.4.2. Job `144019173659` completed successfully. Artifact `15686721605` has digest `sha256:f3806fbeb79b098e30c9150423d43d02b1d7508195b9d59183225c286dedf196`. Compact raw evidence is preserved under `evidence/session-002/runtime/run-47038060823/`.

Observed software-only results:
- exact pinned Gqrx configured and built successfully with PulseAudio; only the recorded CMake deprecation/developer-policy warnings occurred in configure output;
- deterministic file-backed RX exercised DSP enable/disable, frequency/mode/audio-gain remote controls, IQ recording, WAV recording and clean process shutdown (`gqrx_exit=0`);
- generated IQ recording SHA256 is `597b78a538e8918756e84fe4374c6c0b265b5359ac6e3312e1d505d03b5ae4a4`;
- generated WAV SHA256 is `2456898b42413668189845afd8b363c277b464f847430662ca899082d1643bac`; file inspection reports PCM16 stereo 48 kHz;
- source replacement A→B→A produced the expected 1 kHz → 2 kHz → 1 kHz FFT signatures. The wanted-bin peaks exceeded the opposite fixture's comparison bin by many orders of magnitude in all three captures;
- UDP streaming produced 138 datagrams and 138240 payload bytes. The raw capture records 135 datagrams of 1024 bytes followed by three zero-length datagrams. The zero-length datagrams are an observed teardown detail, not interpreted as a correctness guarantee;
- Save As from a current `configversion=4` profile preserved DSP=1, 100.010 MHz, USB/2700 and AF=-12.5 dB;
- the exact #1467 trigger was separately exercised: a profile missing `configversion`, then live USB/2700 selection, then Save As. After Save As, DSP, frequency and AF gain remained stable but demodulation changed from USB/2700 to OFF/0. This reproduces #1467's demod-state defect on the pinned baseline.

This run closes P1-04 only as `PASS_SOFTWARE`. It does not qualify physical SDR behavior, TX, device T/R latency, RF-off, stale hardware buffers or hardware identity. The upstream pinned tree still has no meaningful project CTest/QTest behavioral suite; zero upstream tests remains an explicit coverage gap, not a pass.

Issue-admission consequence: #1467 is reproduced, but its missing-version configuration migration/reload root is independent of #1336 TX ownership and a focused PR #1471 already exists. It remains excluded from the combined TX PR. #1445 remains unqualified on a current real SoapyRemote/RSPdx path; #1442 remains intended remote-frequency semantics.


## Session 006 GNU Radio modulation qualification — run 47043413211

Exact production candidate: `0cbb5bf8d13b2d4cdda35529cf9647ccaab61181`. The production modulation implementation itself was introduced at `2641772dbce2a117e74e7ae2d72d19fb9bdf8927`; `74105b7480461d6b4e549e73e697d1f98f9ead74` corrected portable GNU Radio vector-block test headers; `0cbb5bf8d13b2d4cdda35529cf9647ccaab61181` strengthened measurement/reporting only.

Hosted qualification passed Ubuntu 20.04/22.04/24.04/26.04 × PulseAudio/PortAudio/Gr-audio and a dedicated Ubuntu 24.04 ASan+UBSan job. Every cell required exactly four CTests and executed all four. Representative exact metrics:
- AM: depth 0.500; peak magnitude 1.000; upper/lower sideband imbalance 0 dB; measured 2nd+3rd harmonic ratio -153.339 dBc.
- USB: unwanted-sideband suppression 48.1567 / 66.3055 / 65.877 dB at 300 / 1000 / 3000 Hz; corresponding carrier suppression 59.183 / 70.406 / 309.397 dB.
- LSB: same measured suppression values within printed precision.
- NFM: 0.5-level 1 kHz tone produced 2500 Hz peak deviation; 99%-power occupied bandwidth measured 8000 Hz; complex magnitude remained within the predeclared 0.1% ripple guard.
- Sanitizer: all four tests passed; no AddressSanitizer or UndefinedBehaviorSanitizer finding appears in the inspected log.

These are software-baseband measurements at the 48 kHz modulation domain. They are not RF measurements, do not qualify any SDR sink, and do not prove device T/R latency, stale driver buffers, harmonic filtering or actual RF-off.


## Session 006 rate conversion — run 47044414830

Candidate `7fedd50bbf47c37443bae69f5cc09f4ed36d4d80` full-built on the 12-cell Linux Qt5/Qt6 × audio-backend matrix and passed five CTests plus ASan+UBSan. The rate converter preserved the 1 kHz USB reference with >40 dB opposite-sideband and carrier suppression at every tested rate: 48 kHz, 96 kHz, 480 kHz, 1.92 MHz and 2.4 MHz.

However, finite-input output counts prove that scheduler/filter completion is not an implicit burst drain. The worst observed case is 96 kHz: 16,384 actual vs 19,200 nominal output samples, 2,816 missing (14.67%). Therefore this run is positive steady-state rate-conversion evidence but negative burst-boundary evidence. It must not be cited as proof that PTT release preserves all final audio samples.

## Session 006 burst-drain closure — run 47046630892

Exact candidate 3bd22379b800f32dfa14a1afd8db66aa8198567d passed the 12-cell Linux Qt5/Qt6 x audio-backend matrix plus ASan+UBSan with five CTests. The test appends a derived zero drain after a finite USB payload, requires at least a full payload-equivalent output duration, injects an end marker into the last 16 payload samples, verifies non-zero post-boundary energy, and requires final complex magnitude <=0.001. Observed final magnitude was 0 at 48 kHz, 96 kHz, 480 kHz, 1.92 MHz and 2.4 MHz. This closes the previously observed software truncation counterexample; it does not qualify driver/device buffers or physical RF shutdown.

The failed precursor runs are retained as evidence: 47045492204 and 47045936928 failed the stronger drain conditions, with the latter showing final-tail peak 0.0027494 at 48 kHz. Thresholds were not relaxed to make the candidate pass; the implementation/scheduling contract was changed and rerun.

## Session 006 fail-closed sink boundary — run 47047402246

Exact candidate 305ff7dce3f5244abdfd0fa6e78b85e4c5063e76 passed all 12 Linux matrix cells plus ASan+UBSan with exactly five CTests. Representative Qt5 evidence is Ubuntu 20.04 / CMake 3.16.3 / Qt 5.12.8; representative Qt6 evidence is Ubuntu 22.04 / CMake 3.22.1 / Qt 6.2.4. The sanitizer job built and ran gqrx_tx_foundation_test including tx_sink_session.cpp with no inspected ASan/UBSan finding.

Run 47046958592 is retained as negative portability evidence: the first sink-boundary candidate failed on newer GNU Radio linkers with a DSO-missing-from-command-line error while Ubuntu 20.04 succeeded transitively. The explicit link dependency in 305ff7dce3f5244abdfd0fa6e78b85e4c5063e76 resolves that inconsistency.

Software acceptance proven by the final run: pre-open rejection of RX-only/empty/mixed/index-only identities without a factory call; exact normalized descriptors for UHD/HackRF/Soapy Pluto; validation of actual returned rate/frequency/gain; required manual gain mode and finite ordered gain limits; rejection of invalid normalized gain/settings; and uncertain classification for any failure after hardware may have been touched. No physical radio was opened in these tests, so DEV-01/02/03/07/08 and all RF-off claims remain unqualified.


## Session 007 TX frequency safety — run 47048271893

Exact production candidate: `f5d7132644a5654b691e8bcfdaa1d9bd881588cb`. Run `47048271893` completed successfully in all twelve Linux Qt/audio matrix cells plus the Ubuntu 24.04 ASan+UBSan job. The sink-session fake-device tests require an advertised TX frequency range before tuning and reject a returned frequency outside the allowed tuning-step tolerance as an uncertain post-open state. Gain configuration is not reached after such a mismatch. This is software-only configuration evidence and does not validate any physical tuner.

## Session 007 audio epoch isolation — runs 47048986290 and 47049444520

Run `47048986290` tested `b29fad2a0cd8884b63e007250977287c2d020c09`. All twelve Linux matrix jobs succeeded, while sanitizer job `144055794957` failed because CTest discovered six tests but the sanitizer build list had not yet included the new `gqrx_tx_audio_epoch_test` target. This is retained as a qualification-infrastructure failure rather than hidden or misclassified as product success.

The workflow and branch were then cleaned so only the unified bounded audio epoch implementation remained. Exact candidate `e911b5d5602117f04a90e25817d7771ffce95c5e` was qualified by run `47049444520`, which completed successfully in all twelve Linux matrix cells plus sanitizer. Sanitizer job `144057348319` built the epoch target, discovered exactly six CTests, passed 6/6, and the standalone epoch test reported `tx audio epoch tests: PASS`. No AddressSanitizer or UndefinedBehaviorSanitizer finding appears in the inspected excerpt.

Software properties qualified by this run: bounded ring capacity with oldest-sample overflow policy, silence on accepting-state underflow, immutable release transition, rejection/counting of microphone samples arriving after release, preservation of already-captured payload, exact zero-tail emission, finite WORK_DONE completion, fresh epoch state with no old audio replay, and fresh DSP graph equivalence for the next epoch. Hardware/driver queues and physical RF timing are outside this proof.


## Session 008 current-head qualification checkpoint

Current production head: `379eeac99f4d815b2f49b1ade767048f727a7da3`.

New production increments since the last fully qualified head:
- `b6f71aa0e0d7f65b8915cc245f04a01fff6bd995`: deterministic audio-prefill readiness;
- `7058db4de9ee69abc56539f3987b967a2afd197a`: expose the session-owned TX sink as the connectable GNU Radio block;
- `379eeac99f4d815b2f49b1ade767048f727a7da3`: side-effect-free PTT preflight with failure/exception regression tests.

Current-head push workflows are CI `47052196596` and Build `47052196590`. At this checkpoint both were queued. Therefore no build, CTest, sanitizer, Windows, macOS or Linux result is credited for these increments yet. The six-CTest qualification at `e911b5d5602117f04a90e25817d7771ffce95c5e` remains the last complete candidate evidence.

Required qualification before promotion: inspect exact-head job logs, require the expected six-test inventory, prove the foundation test actually executes the new sink-block and preflight paths, inspect the ASan+UBSan execution for real target/test invocation and findings, and separate platform build-only evidence from Linux behavioral CTest evidence.


## Session 008 prerequisite qualification complete

Exact production head `379eeac99f4d815b2f49b1ade767048f727a7da3` is now software-qualified for its implemented component scope.

Strict run `47052718763` completed all 13 jobs successfully: the 12 Linux Qt/audio cells plus the dedicated Ubuntu 24.04 ASan+UBSan job. Raw logs for every job were checked against the exact SHA, the required six-test inventory, and `100% tests passed, 0 tests failed out of 6`. The sanitizer log contains no ASan/UBSan diagnostic.

Production Build run `47052196590` also completed successfully for AppImage, macOS arm64, macOS x86_64 and Windows. The macOS x86_64 packaging log contains non-fatal codesign verification errors for an unsigned bundle/dependency even though the job succeeds; this is recorded rather than hidden.

Qualification boundary: this promotes the current audio-prefill, owned-sink-block and side-effect-free-preflight increments. The complete RX↔TX runtime handoff, microphone capture, UI/RPC, and physical SDR behavior remain unimplemented or unverified.


## Session 008 IQ source-topology runtime evidence

Exact production candidate `dbe0bf3423063d33f24dfeba5954f675caf2b249` completed the dedicated real-receiver IQ-topology workflow successfully.

Raw provenance in the workflow log records `candidate=dbe0bf3423063d33f24dfeba5954f675caf2b249`. The deterministic file-source test ran continuous IQ recording while switching source fixture A -> fixture B and changing decimation 1 -> 2 -> 1.

The recorded raw IQ contained 501,715 complex samples. A 200 ms first window had 1 kHz envelope power `0.022500000140491593` versus approximately `1.68e-19` at 2 kHz. The final window had approximately `3.30e-33` at 1 kHz versus `0.02250000012478357` at 2 kHz. The analyzer therefore recorded:

`IQ recorder producer migrated across source/decimation changes: PASS`

This directly validates the source-edge migration that was missing from the baseline logic. It is software file-source evidence only, not physical SDR proof.
