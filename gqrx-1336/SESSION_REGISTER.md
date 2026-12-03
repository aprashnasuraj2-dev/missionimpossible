# Append-only engineering sessions
## Session 001 — initialization and repository migration
Date 2026-12-03. Operator: AI assistance; human directed project goals, repository separation and multi-issue target. No human code contribution claimed.
Initial upstream/fork master SHA 5f5c9afc6f4d27eabdc45dcf2d9c050781de5555; tree 71e09e4cb27cc2e036c9f1c500dcd6db136aed86 (API only). No local checkout. No production branch or changes.
Initial work: verified fork access; exact matching master/tree; catalogued nine open TX-related PRs; fetched normalized comments; inspected pinned source excerpts and CI/CMake; prepared workflow/checklist/design/decision notes and baseline script; ran actual environment checks, Git connectivity, package refresh and bash syntax check. Original local archive retained as gqrx-1336-session-001.zip in conversation.
Follow-up: user explicitly selected missionimpossible; expanded acceptance criteria and issue admission gates; retrieved #1336 and seven related issue records, searched PRs mentioning 1336, verified ten individual PR states (including #1478 closed unmerged); retrieved creator and maintainer issue comments; documented candidate scope and validation plan. No competing feature PR merged among discovered ten. Public bounty listing not independently retrieved. Session 001 material consolidated in this directory; prior raw local logs remain in original archive; transcribed evidence clearly identified.
Environment: Debian 13, Git/CMake/C++/Ninja available, required SDR and Qt pkg-config probes failed, GitHub and Debian DNS failed. No real build, CTest, DSP, regression, sanitizer or hardware measurements. Baseline shell syntax passed only.
Decisions: project records here, code only in fork; multi-issue PR conditional on shared causal proof; no production changes before real baseline; no autonomous submission; eligibility unresolved.
Exit: P0 partial, P1 locally blocked, P2 preliminary. Next Session 002: recheck live issue/bounty and review threads; build exact pin on real dependency-equipped runner, capture external evidence and actual RX baseline. If runner unavailable, record failure rather than inventing tests. Candidate adjacent issues must reproduce before admission.
## Next sessions (planned, not completed)
002 baseline and upstream audit; 003 RX lifecycle/related issue reproduction; 004 DSP; 005 ownership and TX lifecycle; 006 UI/protocol; 007 cross-platform and fault evidence; 008 hostile review; 009 handoff and human validation. Extend or split as evidence requires.
## Entry template
Session/date/operator; actual human contribution; base/ending SHA/tree and clean status; acceptance IDs; commands and raw evidence locations; actual exit/test counts; decisions; failures and open risks; gate status; exact next action. Do not overwrite prior sessions; append corrections with provenance.

## Session 001 migration addendum
The four original evidence files were copied to evidence/session-001/ and their Git blob SHA-1 identifiers matched local git hash-object output exactly. See BLOB_MANIFEST.tsv. The connector-observations markdown remains a transcription, not raw shell output. Follow-up normalized PR timelines queried for all ten discovered PRs including #1478; none returned an argilo-authored entry. Separate exhaustive review-thread audit remains pending. No production code or branch changes and no new build or hardware verification. Management commit preceding this addendum: fc5d49fbb1760c54bf2df7748f9ae6d5b2893667.

## Session 002 — exact-base qualification, lifecycle architecture and prototypes
Date 2026-12-03. Operator: AI-assisted research/execution; no human code contribution claimed.
Base production SHA/tree remain 5f5c9afc6f4d27eabdc45dcf2d9c050781de5555 / 71e09e4cb27cc2e036c9f1c500dcd6db136aed86. Fork master untouched. A disposable ci/gqrx-1336-baseline branch was created to attempt CI triggering; no production feature changes.
Upstream exact-base evidence: successful upstream push CI run 45264932710 and build run 45264932692; exact AppImage artifact downloaded and hash-verified; command-line startup under Xvfb succeeded. Full RX GUI baseline blocked by missing PulseAudio daemon. Existing upstream CI has no discovered behavioral CTest/QTest suite.
Source analysis: mapped receiver top-block mutations, verified stop() != hardware release, set_input_device destruction/recreate, set_demod whole-graph restart, and recorder/sniffer/IQ reconfiguration paths. Traced gr-osmosdr sink fallback and mandatory device identity requirements. Established Architecture V2: bounded source/DSP isolation plus explicit half-duplex ownership transition.
Related issues: #1442 excluded after maintainer confirmed F intentionally sets receiver rather than hardware center frequency. #1467 demod/configversion and unchanged-QSlider application defects independently traced; inclusion remains conditional. #1445 remains architecture-aligned but still needs real/defensible crash reproduction.
contest-sdr: read maintainer historical wrappers and TX graphs. Device-specific zero padding observed there is recorded only as hardware-validation context, not copied into production policy.
Prototype evidence: dependency-free C++14 bounded ring/state machine compiled with -Wall -Wextra -Werror; normal tests PASS, ASan+UBSan PASS with no reported finding, TSan PASS with no reported finding. Test source executes a 200,000-item concurrent queue run, 1,000 successful ownership cycles and injected transition failures. These results are prototypes only.
Infrastructure: added missionimpossible gqrx qualification workflow and TARGET_REF. Connector-authored commits did not spawn Actions; workflow remains unexecuted.
Gate status: P0/P1/P2 materially advanced but not complete; physical hardware gates untouched; no production feature branch or PR/comment/claim.
Exact next work: implement independently testable production foundations (device identity classifier and state machine/test target) on a new fork branch, then qualify via available build evidence before integrating GNU Radio source isolation.

## Session 003 — production-safe foundations
Date 2026-12-03. Operator: AI-assisted implementation; no human authorship claimed.
Production branch feature/gqrx-1336-tx-lifecycle created from exact base. Three small commits were made: ef21bf7 (bounded queue, fail-closed transition model, CTest wiring), e28e46f (fail-closed TX device identity classifier), aa7c24a (bounded timed queue wait for graph shutdown). Fork master remains untouched.
Local verification applies only to dependency-free foundation code: optimized C++14, ASan+UBSan and TSan passed with -Wall -Wextra -Werror. Exact commands/hashes are in evidence/session-003/FOUNDATION.md. Full Gqrx build remains blocked locally by missing GNU Radio/gr-osmosdr/Qt development packages and network access.
Source research refined #1467 into a source-proven configversion/demod migration defect plus a distinct programmatic audio-gain synchronization weakness. No Qt patch was committed without the full build gate. #1442 remains excluded as intended behavior.
GNU Radio 3.8/3.10 API audit established stable audio::source, frequency_modulator_fc, hilbert_fc and converter APIs, and confirmed Gqrx's existing arbitrary-rate resamplers can be reused.
Next target is a GNU Radio IQ transport bridge and receiver ownership refactor, but it must not be promoted as build-qualified until a real dependency-equipped runner builds the exact candidate.

## Session 003 continuation — ownership, activity and scope pruning
Production commits added after aa7c24a:
- 570f94687def1ad85f04ee70c6a2acfcb84bc7e4 — requester ownership and idempotent PTT arbitration in the transition foundation.
- 9ef48fc63b4caf0fdc9ce295becc36dd8b012077 — monotonic producer activity accounting for future source-starvation watchdogs.
Both dependency-free changes passed optimized C++14, ASan+UBSan and TSan local tests. A shutdown-priority queue experiment was rejected after it deadlocked a draining consumer; no production commit was created from that experiment. The stale-data rule was moved to the IQ bridge boundary instead.
Scope was pruned: #1467 is excluded because focused PR #1471 already covers the independently traced fix and it does not share the transport root cause. #1110 and #1070 are added only as lifecycle candidates, not promised closures. #890 is an exception-containment watch item.
Remote protocol research verified current Hamlib T/t PTT semantics and normalized MICGAIN/RFPOWER levels. The final remote design must defer PTT replies until a transition result is known or explicitly define request-accepted semantics; it must never block the Qt UI thread on driver operations.

## Session 003 continuation — stable TX locator normalization
Production commit 6e2e6e5e199e09090c7b7a4ef736c6e622844200 adds stable transmit locator normalization on top of the fail-closed classifier. The committed blobs are byte-identical to the locally tested files: tx_device_identity.h git blob 3c474947f03ccf41862ab7f8cff00b3f059f6f41 / SHA256 c525cdf0ace16dc193f5f1ea5e662bae4482eb82c2a44c8a42f94adf6990ced7; tx_foundation_test.cpp git blob 928808b244ffe6f44cfaa52e047affa6b103607f / SHA256 9a50ae3dfd6e82dcfa4b271311cf1df0ce6542ba1204092484d98c7fa4619d67.
Local optimized C++14, ASan+UBSan and TSan runs each printed "tx foundation tests: PASS"; no sanitizer finding appeared in captured output. Normalization strips RX-only/index-only arguments and retains only a supported backend plus stable hardware locator.
