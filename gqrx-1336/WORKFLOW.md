# Engineering workflow and exit gates

Use `ACCEPTANCE.tsv` for requirement state. Valid states include `NOT_RUN`, `PARTIAL`, `OBSERVED_API`, `BLOCKED`, `PASS_SOFTWARE`, `PASS_HARDWARE`, `FAIL`, and `DEFERRED`. A pass requires actual evidence tied to an exact candidate.

## P1 — reproducible baseline
- Pin upstream base SHA/tree.
- Record toolchain, dependency and runner environment.
- Build supported configurations where available.
- Inventory and run the existing test surface.
- Keep hardware-dependent claims separate from software evidence.

## P2 — architecture and scope
- Map receiver, MainWindow, remote-control, audio and device lifetimes.
- Define stable device identity policy for supported TX backends.
- Define explicit `RX -> TO_TX -> TX -> TO_RX -> RX` ownership with sticky fault behavior.
- Bound queues, cancellation and generation/epoch state.
- Define source-topology restoration for I/Q recording.

## P3 — implementation
- Keep ownership transitions explicit and fail-closed.
- Implement AM/USB/LSB/NFM DSP with validated parameters and rate conversion.
- Deny ambiguous or RX-only device descriptors.
- Keep TX opt-in default-off and session arming non-persistent.
- Route GUI, keyboard and rigctl PTT through the same lifecycle controller.
- Keep RF cleanup independent from microphone backend teardown.

## P4 — software evidence
- Test modulation and rate-conversion math.
- Test transition failures and uncertain ownership.
- Test repeated epochs and stale-state isolation.
- Test descriptor normalization and sink acquisition policy.
- Test RX handoff, I/Q topology migration, WAV policy, UDP/IQ continuity and shutdown.
- Run the Linux audio-backend matrix and sanitizer qualification.
- Record exact SHA, raw logs, warnings and skipped cases.

## P5 — hostile review
- Audit every TX enable/disable path.
- Audit pre-effect versus post-effect failures.
- Audit remote dekey/disconnect races.
- Audit source mutation while RX is detached.
- Confirm exactly one production `osmosdr::sink::make()` site.
- Confirm session-only arming and unsupported-device rejection.
- Confirm WAV recording is protected before RX mutation.
- Distinguish software drain from backend/device buffering.

## P6 — final review
- Verify the clean review tree matches the engineering tree.
- Inspect final exact-candidate evidence.
- Record unresolved hardware-dependent behavior explicitly.
- Require a human reviewer to understand the architecture, final diff, evidence and remaining limitations.
