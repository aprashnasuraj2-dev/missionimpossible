# Session 008 prerequisite qualification — exact head 379eeac

Date: 2026-12-03

Production repository: `aprashnasuraj2-dev/gqrx`
Branch: `feature/gqrx-1336-tx-lifecycle`
Candidate: `379eeac99f4d815b2f49b1ade767048f727a7da3`
Strict qualification workflow run: `47052718763`

## Result

All 13 strict jobs completed successfully:

- Ubuntu 20.04 × Gr-audio / Pulseaudio / Portaudio
- Ubuntu 22.04 × Gr-audio / Pulseaudio / Portaudio
- Ubuntu 24.04 × Gr-audio / Pulseaudio / Portaudio
- Ubuntu 26.04 × Gr-audio / Pulseaudio / Portaudio
- dedicated Ubuntu 24.04 ASan+UBSan job

Every raw job log was inspected programmatically. Every log:
- contains the exact candidate SHA `379eeac99f4d815b2f49b1ade767048f727a7da3`;
- reports `Total Tests: 6`;
- reports `100% tests passed, 0 tests failed out of 6`;
- builds/executes `gqrx_tx_foundation_test`;
- records the standalone audio-epoch and baseband drain/rate checks as PASS.

The sanitizer log contains no `ERROR: AddressSanitizer`, `UndefinedBehaviorSanitizer:`, or `runtime error:` diagnostic.

This qualification covers the current component candidate, including:
- deterministic audio-prefill readiness;
- session-owned TX sink block exposure;
- side-effect-free PTT preflight.

It does not validate a complete runtime RX↔TX transition because that integration does not exist yet. It does not validate RF emissions, physical device turnaround, driver queues, RF-off timing, stale hardware buffers, or real SDR reacquisition.

## Native production Build workflow

Exact-head production Build run `47052196590` completed successfully on:
- AppImage;
- macOS arm64;
- macOS x86_64;
- Windows.

Raw macOS x86_64 packaging output contains non-fatal unsigned-bundle codesign verification errors even though the job concludes success. Those messages are retained as packaging/signing noise and are not represented as a zero-warning/zero-error result.

The production repository CI workflow is separate from this strict qualification and is not used to inflate the behavioral test claim.
