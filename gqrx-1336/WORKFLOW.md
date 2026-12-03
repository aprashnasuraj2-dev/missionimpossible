# Master workflow and exit gates
Use ACCEPTANCE.tsv for individual requirements; no progress percentages. Statuses: NOT_RUN, PARTIAL, OBSERVED_API, BLOCKED, PASS_SOFTWARE, PASS_HARDWARE, FAIL, DEFERRED. PASS requires actual artifact/log, exact candidate and environment. No empty test suite counts as pass.

## P0 eligibility and upstream
- [ ] Verify live bounty listing, amount, escrow, deadline, splits, Stripe payment and all restrictions; save reference.
- [x] Verify #1336 open and known competing PR statuses using API (2026-12-03); search returned ten, none merged, one closed.
- [ ] Complete all review threads and review submissions, including pagination; extract attributed maintainer criteria, distinguish creator feedback.
- [ ] Audit CONTRIBUTING, style, license, recent commit conventions and CI matrix at pinned tree; root listing had no top-level CONTRIBUTING/style file; check nested paths.
- [ ] Read contest-sdr repository notes and derive testable start/end/drop/replay/latency criteria.
- [ ] Human confirms eligibility and ownership of design/code decisions, logs genuine contribution; no claim until resolved.
- [ ] Recheck upstream and bounty before each implementation session; if merged/closed stop bounty work.
Exit: complete source audit, verified status, no fabricated assumptions. Research may continue with eligibility unresolved, but not claim or fully AI-generated submission.

## P1 reproducible baseline
- [x] Pin upstream/fork master SHA/tree via API.
- [x] Record failed local dependency/network preflight and syntax-only baseline script check.
- [ ] Connected host or isolated CI (not production branch): exact checkout/tree/clean status; package versions, compiler, kernel, build flags; record raw commands and exits.
- [ ] Build Qt5 and Qt6 on supported distros; PulseAudio, PortAudio, GNU Radio audio where supported; check upstream CI OS matrix; Windows/macOS compile evidence separately.
- [ ] Inventory tests and execute all present; if zero, document test gap and add external baseline behavioral harness.
- [ ] Record deterministic I/Q fixture, RX frequency/mode/filter/gain/audio reference, WAV/UDP/IQ recording, settings Save As, start/stop, device switching and shutdown; distinguish file-backed from real device.
- [ ] Reproduce candidate adjacent issues or mark not reproducible; no hardware claims from mocks.
Exit: real clean configure/build, baseline behavior evidence. No production commits until gate passes. Local environment currently lacks toolchain and DNS; hosted CI proposed, not yet configured.

## P2 architecture and scope
- [ ] Read receiver/mainwindow/remote control/audio/device discovery entire call graph and lifetimes, thread affinity, locks, teardown paths, queued events; map state mutation owner.
- [ ] Verify installed sink APIs/capabilities and exact identity semantics for UHD, HackRF, Pluto, generic Soapy wrappers; no fallback to any enumerated radio.
- [ ] Compare shared versus separate graphs, explicit RX hardware release/reacquire, continuous stream vs restart; consider half-duplex and teardown failures.
- [ ] Define RX, TO_TX, TX, TO_RX, FAULT; distinguish requested/confirmed state; on uncertainty lock out TX, no pretend RX restoration.
- [ ] Define queue bounds, cancellation, generation fencing, timeouts and GUI event-loop responsiveness; physical RF-off never inferred from software.
- [ ] Determine same-root-cause scope for #1445/#1467/#1442 against admission gates; prepare narrow commits and dependencies.
Exit: human-reviewed design, proven API compatibility, explicit failure policy, measurable criteria.

## P3 implementation (human contribution required)
- [ ] No-behavior-change ownership refactor; isolate only necessary graph operations.
- [ ] TX DSP AM/USB/LSB/NFM, rate and gain validation, deterministic fixture tests.
- [ ] Device capability/identity resolution; deny ambiguous or RX-only selection; conditional support when driver unavailable.
- [ ] Lifecycle controller, cancellation, failure cleanup, timeout, stale data isolation; state synchronization.
- [ ] GUI TX opt-in/default off, capability-aware controls and PTT, keyboard/focus behavior, gain, conditional telemetry, documentation.
- [ ] Hamlib PTT and supported levels; protocol/error handling, local/remote arbitration, disconnect, existing commands regressions.
- [ ] Admitted related fixes only; each with independent reproduction and test.
- [ ] Build and run tests after each small commit; record raw output and exact SHA, no fake history or DCO.
Exit: full mandatory scope, minimal coherent diff, independently reviewable commits.

## P4 software evidence
- [ ] Real GNU Radio block output; spectral/time-domain metrics, predetermined thresholds and reference math; AM depth/distortion, SSB wanted/unwanted/carrier, NFM deviation/occupied bandwidth.
- [ ] Model and fault injection; repeated transitions, stale audio, device selection, unsupported states, lifecycle races, UI responsiveness; deterministic seed and raw logs.
- [ ] RX baseline comparison; regression #1445 if admitted (real remote or defensible reproduction); #1467 Save As; #1442 documented frequency semantics.
- [ ] Build matrix, sanitizer ASan/UBSan/TSan if supported; report skipped cases and third-party findings, no unqualified blanket pass.
Exit: required acceptance rows PASS_SOFTWARE or documented legitimate N/A; physical checks remain separate.

## P5 hostile review
- [ ] Review all paths to enable/disable TX, all exceptional paths, identity mismatch, callback after destruction, device change, remote client contention, timeout, no UI blocking, graph locks and resource leaks.
- [ ] Review source licenses/attribution, portability, API version guards, disabled feature behavior, existing settings compatibility, warning-free changed code.
- [ ] Retest any correction at final candidate; compare exact base/tree, diff scope, clean checkout, independently buildable commits.
Exit: unresolved severe findings block handoff; record remaining risk and actual test limitations.

## P6 handoff and physical qualification
- [ ] Produce branch and patch series, evidence manifest with hashes, design note, traceability, test report, plain explanation, PR draft with AI assistance and precise untested devices.
- [ ] Human completes actual code contribution, review, personal authorship/sign-off and creator eligibility resolution.
- [ ] Qualified human validates USRP, HackRF One, PlutoSDR using conducted/shielded setup only; dummy load, appropriate attenuation/filtering; no over-the-air tests. Record versions, RF measurements, raw capture and uncertainty.
- [ ] Review combined scope and close keywords only for verified issues; if maintainer asks separation, respect it.
- [ ] No autonomous PR, issue comment or bounty claim. Human alone submits after all gates.
