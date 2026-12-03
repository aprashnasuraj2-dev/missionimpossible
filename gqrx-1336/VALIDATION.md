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
