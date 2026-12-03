# Qualification protocol (planned; no results)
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
