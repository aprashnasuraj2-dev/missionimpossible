# Human review and sign-off checklist — Gqrx #1336

> This checklist records the final engineering review criteria; unchecked items are not evidence of completion.

Candidate under review: `d0f2231dc6f358588d15ac81510b8e97e004dea2`

## A. Understand the architecture

The human reviewer should inspect the diff and be able to explain, in their own words:

- [ ] Why `receiver::stop()` alone does not release the physical SDR.
- [ ] Why stable same-device identity is required before TX sink construction.
- [ ] Why only one `osmosdr::sink::make()` site is allowed.
- [ ] Why graph wiring uses `tx_sink_session::graph_block()`.
- [ ] Why preflight happens before RX ownership mutation.
- [ ] Why post-side-effect uncertainty enters sticky FAULT.
- [ ] Why decimation=1 + active IQ recording has two direct source edges.
- [ ] Why microphone teardown is not RF-off authority.
- [ ] Why each PTT uses a fresh finite audio/DSP epoch.
- [ ] Why software drain cannot prove USB/driver/hardware RF drain.
- [ ] Why terminal shutdown cleanup must not claim RX restoration.

## B. Review supported-device policy

- [ ] UHD: stable serial or address required.
- [ ] UHD: multi-channel descriptors rejected; explicit subdevice selection preserved.
- [ ] HackRF: stable serial suffix required.
- [ ] Soapy Pluto: URI/hostname required because these are backend-honored selectors.
- [ ] Soapy serial/hw_serial-only metadata is not treated as a proven selector.
- [ ] RX-only, empty, discovery-only and mixed-backend descriptors fail closed.
- [ ] No fallback enumeration path can be reached with an unqualified descriptor.

## C. Review control surfaces

- [ ] Per-input TX opt-in defaults off.
- [ ] Session arm resets off after configuration load and is not persisted.
- [ ] GUI PTT requires both capability and session arm.
- [ ] Ctrl+Space follows the same GUI PTT path.
- [ ] Rigctl PTT cannot arm TX independently.
- [ ] Remote owner can release only its own PTT epoch.
- [ ] Remote disconnect during/after key converges toward unkey.
- [ ] Local/remote dekey races do not lose an already-requested release.
- [ ] Configuration/source-changing operations are blocked while RX is detached.
- [ ] Save/config operations do not read or mutate detached hardware.

## D. Review DSP and audio lifecycle

- [ ] AM/USB/LSB/NFM parameter validation matches graph construction.
- [ ] Invalid modulation enum fails before undefined output behavior.
- [ ] Voice passband and NFM Nyquist/Carson guard are understood.
- [ ] Bounded pre-roll capacity and overflow behavior are intentional.
- [ ] Pre-roll is attached before live RX snapshot and detached on every failed pre-acquisition path.
- [ ] Cleanup-pending microphone capture is not reported as healthy/reusable/attachable.
- [ ] Finite graph drain covers voice FIR + mode filter history + resampler history.
- [ ] Fresh graph/epoch prevents software stale-state replay between PTT cycles.

## E. Review failure and shutdown paths

- [ ] Failure before ownership mutation leaves RX authoritative.
- [ ] Definite TX not-acquired path attempts RX recovery.
- [ ] Uncertain TX acquisition does not pretend RX can safely resume.
- [ ] TX start failure performs stop/release cleanup before RX recovery when provable.
- [ ] TX stop/abort/release failure does not claim RF-off.
- [ ] RX restore failure does not claim RX restored.
- [ ] Fault denies re-key.
- [ ] Explicit shutdown attempts RF graph cleanup before microphone teardown.
- [ ] Destructor backstop preserves the same RF-before-audio ordering.

## F. Evidence review

Do not check these boxes until the exact frozen candidate has real completed evidence:

- [ ] Production CI `47088420799` inspected.
- [ ] Production Build `47088420777` inspected.
- [ ] Foundation matrix/sanitizer `47090995177` inspected.
- [ ] RX handoff runtime `47090995184` inspected.
- [ ] IQ topology runtime `47090995208` inspected.
- [ ] Receiver descriptor runtime `47092158296` inspected.
- [ ] WAV/UDP handoff runtime `47092158303` inspected.
- [ ] Every applicable log proves exact SHA `d0f2231dc6f358588d15ac81510b8e97e004dea2`.
- [ ] 11/11 CTests pass in every expected foundation cell.
- [ ] ASan/UBSan logs contain no unexplained diagnostics.
- [ ] Packaging/platform warnings are reported honestly rather than called “zero errors.”
- [ ] No result from an earlier SHA is promoted to the final candidate.

## G. Physical validation

**PHYSICAL SDR VALIDATION: PENDING / UNVERIFIED**

- [ ] At least one supported physical backend tested under conducted/shielded conditions.
- [ ] Preferably UHD + HackRF + Pluto each tested.
- [ ] RF start/off timing measured.
- [ ] First/last speech preservation measured.
- [ ] Repeated PTT stale-buffer behavior measured.
- [ ] RX state restoration verified from hardware readbacks.
- [ ] Shutdown while keyed/faulted tested.
- [ ] RF spectral limitations documented.
- [ ] No OTA transmission used as an uncontrolled test method.

## H. Final integrity

- [ ] Human reviewer understands the full change, not only the summary.
- [ ] Human reviewer has inspected the final diff.
- [ ] Human reviewer can reproduce the software evidence.
- [ ] AI assistance is represented truthfully.
- [ ] No claim of fully human authorship is made if inaccurate.
- [ ] No hardware result is claimed without actual measurement.
- [ ] Final documentation contains only results verified on the exact final SHA.
- [ ] Remaining software and hardware limitations are stated accurately.
