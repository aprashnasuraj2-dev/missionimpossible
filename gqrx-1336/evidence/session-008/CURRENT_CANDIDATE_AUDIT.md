# Session 008 current candidate audit — 2026-12-03

## Exact state

- Production repository: `aprashnasuraj2-dev/gqrx`
- Engineering branch: `feature/gqrx-1336-tx-lifecycle`
- Engineering source SHA: `2493dd3ca37c1681980f21e92581e1b861fda292`
- Review branch: `review/gqrx-1336-tx-support`
- Squash-ready review candidate: `f898a9d1690302a21b0b198be671b4afafb2a2ca`
- Exact tree shared by engineering and review candidates: `1c4ab451ea9756bfa6fc07b3252d2e39334e57cb`
- Review candidate parent: upstream `5f5c9afc6f4d27eabdc45dcf2d9c050781de5555`
- Upstream `gqrx-sdr/gqrx` master rechecked unchanged at `5f5c9afc6f4d27eabdc45dcf2d9c050781de5555`.
- Original fully software-qualified Session-008 foundation: `379eeac99f4d815b2f49b1ade767048f727a7da3`.
- Later successfully qualified RX-handoff milestone: `43a0f479c391eae2325dc8fdc3c289fc93945ca3`.
- PHYSICAL SDR VALIDATION: PENDING / UNVERIFIED.
- Human review/sign-off and upstream submission: NOT PERFORMED.

## Verified production changes in this hardening pass

The live branch advanced concurrently from `5bc124dc...` through bounded pre-roll fixes before this audit. This pass then added the following narrow correctness changes:

1. `bca22c862c4f4833d6a1973eac196dd38a675169` — retain an uncertain microphone capture graph when scheduler cleanup throws, rather than dropping objects that may still be referenced by a worker; deterministic injected start/cleanup-failure coverage added.
2. `1223d1b46f0c271612de239785a7559172b7c3e3` — cleanup-pending capture is no longer reported reusable; a later start must retry stop/wait first, including after a stop failure on an otherwise-running capture.
3. `05fa4fba0c768091ae5a6c6120de774491756f6a` — align `tx_modulator` construction with mode-specific `tx_settings` validation so irrelevant AM/NFM controls cannot turn successful preflight into a deterministic post-acquisition graph failure.
4. `9bd9f8f6387b436912e73e23f744e1156ced707f` — terminal shutdown now attempts TX graph abort/sink release before potentially blocking microphone teardown. The terminal cleanup intentionally does not claim RX recovery or rewrite transition ownership.
5. `0b239e457b4be4538999bc8a0fa373902484061d` — reject out-of-range `tx_modulation` enum values at construction.
6. `f898a9d1690302a21b0b198be671b4afafb2a2ca` — cleanup-pending microphone capture also rejects new epoch attachment, making `running()`, reuse, and attachment semantics consistent.

## Static audit results

VERIFIED FACT:

- Upstream master is unchanged; no rebase is currently required.
- Issue #1336 remains open; no new issue discussion after 2026-11-12 changed the requirements.
- The current upstream diff is issue-scoped: TX architecture, receiver lifecycle seam, GUI/rigctl control, tests, build integration, and TX documentation/metadata.
- New TX production files contain no TODO/FIXME markers, sleep-based timing hacks, raw assertions, or process-exit calls.
- There is exactly one production `osmosdr::sink::make()` site, inside the fail-closed TX sink factory. Runtime graph construction uses the already-owned sink block.
- FIXME/TODO markers seen in `mainwindow.cpp`, `remote_control.cpp`, and `receiver.cpp` are upstream legacy markers; this branch introduced none.
- Qualification workflow inventory expects exactly 11 CTests, matching the current `tests/CMakeLists.txt` registrations.
- The TX microphone capture implementation uses GNU Radio `gr::audio::source`; the standalone test does not depend on Gqrx's custom PulseAudio/PortAudio source implementations.

ENGINEERING INFERENCE:

- Current software ownership semantics are internally fail-closed under the audited exception/race paths.
- Terminal shutdown now makes an RF graph stop attempt before audio backend teardown, removing a software ordering dependency that could previously delay RF-off in sticky FAULT.
- These software properties do not establish USB/driver/device RF-off behavior.

UNVERIFIED / HARDWARE-DEPENDENT:

- physical RX->TX and TX->RX ownership transfer;
- device reopen reliability;
- driver/USB buffering and actual RF-off latency;
- first/last syllable behavior over real hardware;
- repeated hardware PTT cycles and shutdown;
- real UHD/HackRF/Pluto selector behavior beyond software descriptor policy.

## Exact-head qualification pending

Review-branch production workflows for `f898a9d1690302a21b0b198be671b4afafb2a2ca`:

- CI: run `47086290846` — QUEUED at last observation.
- Build: run `47086290859` — QUEUED at last observation.

Management qualification workflows pinned by management commit `13c49610c9e4932050d0f6ec3b8a3aa1d695ccd9`:

- Foundation matrix + ASan/UBSan: `47086408049` — QUEUED.
- RX handoff runtime: `47086408067` — QUEUED.
- IQ topology runtime: `47086408298` — QUEUED.
- Receiver descriptor runtime: `47086408099` — QUEUED.
- WAV/UDP stream handoff runtime: `47086408187` — QUEUED.

No current-head pass claim is permitted until the raw logs are inspected for exact SHA, 11-test inventory/pass count, sanitizer diagnostics, runtime PASS markers, and platform build warnings.

The local container cannot currently provide independent GNU Radio build evidence: compiler/CMake exist, but GNU Radio development packages are absent and outbound GitHub DNS resolution failed. This is recorded as an unavailable verification route, not as a test result.

## Submission gate

Do not open an upstream PR, BountyHub submission, issue comment, or maintainer contact from this state. The issue discussion explicitly requires meaningful human-developed/reviewed work and ideally physical SDR testing. Prepare the package, but retain the human review/sign-off gate.


## Squash provenance

The review candidate is a new commit directly on the unchanged upstream base, but its Git tree is byte-for-byte identical to engineering SHA `2493dd3ca37c1681980f21e92581e1b861fda292`. The engineering branch is preserved and was not rewritten. Because the review commit has a different SHA, exact-head qualification is still mandatory and earlier engineering-head results are not promoted as final-candidate evidence.
