# Observed upstream state — 2026-12-03
Primary issue https://github.com/gqrx-sdr/gqrx/issues/1336 open. API body includes GUI/keyboard PTT, Hamlib, AM/SSB/NFM, USRP/UHD, HackRF, Pluto, no TX for RX-only hardware, disable TX, capability-dependent telemetry. Optional CW, LimeSDR, bladeRF, tones/split.
Maintainer comment https://github.com/gqrx-sdr/gqrx/issues/1336#issuecomment-1939206043: dropped start/end samples, buffered replay, slow transitions and GNU Radio latency; maintainability/performance required. contest-sdr https://github.com/argilo/contest-sdr full notes audit pending.
Creator https://github.com/gqrx-sdr/gqrx/issues/1336#issuecomment-6661936474 identifies #1475 as probably most complete; https://github.com/gqrx-sdr/gqrx/issues/1336#issuecomment-6794514758 suggests separate top block but defers to maintainer; https://github.com/gqrx-sdr/gqrx/issues/1336#issuecomment-6805099238 specifies Stripe through BountyHub and actual human developers, ideally hardware owners. Direct listing/deadline/split terms not verified.
Known PRs individually retrieved via GET /repos/gqrx-sdr/gqrx/pulls/N:
| PR | State | Merged | Head |
|---|---|---|---|
|1475|open|false|894fdf72b8986ba41e280c145b7916984aa5a05b|
|1478|closed|false|861f7319ba2a12ad98ecb70cd6cfa102c128265a|
|1480|open|false|7c4c880138f9afddef513068bee7d4aae5a1467d|
|1483|open|false|87f2f51c5524a0c022b2279ea395c0e96c5c1d10|
|1484|open|false|bf915ded1644addc489a441780828a963d87d7f5|
|1486|open|false|a9a726342bcc986d7504864c946f0de0611b7e2c|
|1487|open|false|5786e4d85d9e4f6d02786764905caf717f37e4a1|
|1491|open|false|906aa1c9c40d532bfd16a3d1fe366abdbe1e5c95|
|1494|open|false|d87eca9dd4f7418d6696a4bb12d9385d89b156a6|
|1496|open|false|b344a5111a4daaa682fd573816ce98bcf7fbf6ad|
Search PRs for 1336 state all returned these ten; not proof no unlinked TX PR exists. #1494 identifies fallback concern; #1475 head correction reported Nov 15, not independently reproduced. Normalized timeline counts for 1475/1480/1483/1484/1486/1487/1491/1494/1496 were 15/0/0/2/0/1/0/0/0; no argilo authored entries seen there; separate review thread audit pending.
Pinned source excerpts: receiver.cpp stop around line 168; set_input_device around 182; dummy source or src.reset around 214–223; source creation around 227. CMake FORCE_QT5/6 around 125, GNU Radio/osmosdr around 140; CI build matrix and packaging dependencies inspected. No actual build.
Adjacent issue details and admission in SCOPE.md. No competitor code reused.


## Session 002 live reconciliation — 2026-12-03

Live upstream master remains `5f5c9afc6f4d27eabdc45dcf2d9c050781de5555` (tree `71e09e4cb27cc2e036c9f1c500dcd6db136aed86`) and #1336 remains open.

### BountyHub
Direct live fetch of bounty `d1706bb0-ff15-433a-a9bc-41b233fab03a` returned HTTP 200. Observed: Open to all; USD 420; Promised rather than prepaid; creator AsciiWolf; all non-optional issue points plus maintainer @argilo acceptance required; fully AI-generated PRs rejected; AI assistance permitted only with meaningful human contribution/understanding. Seven imported claims were displayed: #1478, #1475, #1483, #1487, #1496, #1484, #1480. No deadline was displayed. Hunter documentation also requires the PR GitHub account to match the BountyHub login and uses Stripe onboarding. Account-private login/Stripe eligibility remains unverified, so P0-02 stays PARTIAL.

### TX PR reviews
All ten modern TX PRs (#1475 #1478 #1480 #1483 #1484 #1486 #1487 #1491 #1494 #1496) were re-fetched. None is merged; #1478 is closed unmerged and the other nine are open. Every PR returned zero inline review threads. Nine returned zero formal reviews; #1487 returned one Copilot quota/comment review. No argilo-authored PR review/comment was found. Broad searches for TX/transmit/transmitter/PTT/1336 found no additional modern implementation PR.

Public creator-side defect lessons only, with no code copied: RX-only TX must fail closed; hard-coded RX-only model lists are insufficient; TX should be disableable; and successful sink construction is not identity proof. In particular, discussion around #1494 shows that `osmosdr::sink::make("rtl=0")` may fall back to a different TX-capable radio rather than reject the selected RX-only device. Soapy devices also need explicit TX-channel capability checks.

### contest-sdr
`argilo/contest-sdr` master `38728b6576ae5dc344159663c31320fb1b232c3b` was inspected. B200, HackRF, Pluto, bladeRF and Lime wrappers stop/wait RX before TX and use 50 ms sleeps around TX. CW tail zero padding differs by backend: HackRF 20 samples, bladeRF 5, LimeSDR 80; inspected B200 and Pluto wrappers have no analogous explicit tail append. Fact: this historical maintainer-authored project uses device-specific behavior. Inference: a universal Gqrx timing/padding constant is not qualified.

### Related issues
#1445 is deferred from the combined PR. Third-party issue evidence reports SoapyRemote 0.5.3 aborting on a dead control link while 0.5.4 (including merged SoapyRemote #112) returns an error and survives; AsciiWolf notes #112/#113 may already address the original issue and further Gqrx changes are uncertain. This is not our reproduction and not physical RSPdx validation. #1467 remains excluded because focused open/mergeable PR #1471 matches the independently traced configversion/demod and unchanged-QSlider audio-gain defects. #1442 remains rejected as intended remote semantics.

### Style, CI and tests
The pinned tree contains no CONTRIBUTING file, .editorconfig, clang-format file, test directory, `enable_testing()` or `add_test()`. Upstream CMake exposes FORCE_QT5/FORCE_QT6, explicit Linux audio backend selection and warning flags. Exact-base upstream CI run `45264932710` succeeds across all 12 Linux combinations (Ubuntu 20.04/22.04/24.04/26.04 × PulseAudio/PortAudio/Gr-audio), plus Windows and four macOS combinations. Upstream CI has no behavioral test step; zero discovered tests is a coverage gap, not a behavioral pass.


## Recent accepted-patch norms — 2026-12-03 audit

Four recent merged changes were inspected for scope/review behavior:

| PR | Merged | Author | Scope | Observed maintainer lesson |
|---|---|---|---|---|
| #1473 Update CI | 2026-10-27 | argilo | 2 workflow files, +31/-26 | Maintainer explicitly waited on an upstream runner-image problem, applied the documented workaround, and merged only after CI passed. |
| #1459 FFT/waterfall invalid-range fallback | 2026-08-06 | argilo | 2 files, +9/-2 | Very narrow behavior fix plus news entry. |
| #1447 AppStream metadata update | 2026-03-13 | AsciiWolf | 1 metadata file, -4 | Small, isolated metadata-only change. |
| #1444 metadata small fixes | 2026-01-05 | ghost | 2 files, +3/-2 | Maintainer held the PR while AppStream validation / unrelated CI problems were unresolved rather than merging around red CI. |

No formal GitHub review objects were present on these four sampled merged PRs. The useful signal is therefore merge behavior and maintainer timeline comments, not an assumed review-template requirement.

Inference for this mission: upstream favors narrow, evidence-backed diffs and is willing to hold changes until CI/infrastructure ambiguity is resolved. A large TX PR therefore needs unusually strong internal decomposition, explicit evidence for each subsystem, and no unrelated issue bundling merely to increase scope.


## Acceptance-criterion closure from maintainer wording

Re-reading argilo's #1336 comment exposed two concerns that were previously only implicit:
- device-specific start/end silence/settling needed to compensate dropped boundary samples and stale replay;
- external amplification and harmonic filtering may be required before practical over-the-air use.

They are now explicit as `LIFE-09` and `HW-05`. Both start `NOT_RUN`; contest-sdr is architecture evidence only and does not substitute for measurements on this Gqrx implementation.

AsciiWolf's later issue comments also strengthen the non-technical gate: payout must be via BountyHub/Stripe, and new submissions are expected to be driven/reviewed by an actual human developer, ideally with SDR hardware. Existing `P0-05` and `HAND-02` remain the controlling gates; AI-executed evidence cannot self-promote them.


## Session 002 runtime closure — exact pinned baseline

Hosted run `47038060823` / job `144019173659` completed successfully against exact upstream commit `5f5c9afc6f4d27eabdc45dcf2d9c050781de5555`. Its 71-file artifact is `15686721605`, digest `sha256:f3806fbeb79b098e30c9150423d43d02b1d7508195b9d59183225c286dedf196`. Key raw text evidence is committed under `evidence/session-002/runtime/run-47038060823/`.

The run closes the missing software RX baseline surface: real Gqrx file-backed RX, remote controls, IQ/WAV recording, UDP, FFT identity across A→B→A source changes, Save As and clean shutdown were exercised. This does not alter the existing upstream test-gap finding: the project's own pinned tree still contains no meaningful behavioral test suite.

The same run reproduced #1467 only when its actual legacy trigger was present: missing `configversion` + live USB/2700 + Save As changed the mode to OFF/0 while frequency, DSP state and AF=-12.5 dB remained stable. The earlier current-version control preserved all four values. This is direct reproduction evidence, not a reason to merge #1467 into #1336: the root remains configuration migration/reload and focused PR #1471 exists.

No fresh current-stack #1445 reproduction was obtained because the reported path requires a real/defensible SoapyRemote endpoint and affected hardware behavior not present in the hosted fixture. It stays deferred rather than being treated as passed or fixed.
