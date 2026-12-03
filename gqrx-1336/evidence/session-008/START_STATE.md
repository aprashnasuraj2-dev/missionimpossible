# Session 008 start-state observations

Date: 2026-12-03

This is a normalized engineering observation record, not a raw command log.

Production repository: `aprashnasuraj2-dev/gqrx`
Branch: `feature/gqrx-1336-tx-lifecycle`
Pinned base: `5f5c9afc6f4d27eabdc45dcf2d9c050781de5555`
Last fully qualified candidate entering this session: `e911b5d5602117f04a90e25817d7771ffce95c5e`
Current production head at checkpoint: `379eeac99f4d815b2f49b1ade767048f727a7da3`

New commits under qualification:
- `b6f71aa0e0d7f65b8915cc245f04a01fff6bd995` — deterministic audio-prefill readiness.
- `7058db4de9ee69abc56539f3987b967a2afd197a` — expose session-owned TX sink GNU Radio block.
- `379eeac99f4d815b2f49b1ade767048f727a7da3` — side-effect-free PTT preflight.

Current-head workflow observations:
- CI run `47052196596`: queued when checked.
- Build run `47052196590`: queued when checked.

No success is inferred from a queued workflow. Physical SDR behavior, driver/device queue state, RF-off and T/R timing remain unverified.

Source/lifecycle observations reconfirmed before the changes:
- `receiver::stop()` stops/waits the GNU Radio top block but retains `src`.
- decimation=1 plus active IQ recording creates two direct source edges: `src -> iq_swap` and `src -> iq_sink`.
- the gr-osmosdr source API exposes getters needed for a pre-release state snapshot (sample rate, center frequency, correction, gain mode/stages, antenna and bandwidth).
- TX graph construction must use the same sink handle already acquired by the fail-closed sink session; reopening a sink would invalidate device-selection guarantees.

Immediate next gate: qualify exact head `379eeac...`, then implement the receiver release/reacquire adapter with strict readback verification and source-edge completeness.
