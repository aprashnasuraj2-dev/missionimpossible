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

## Session 004 — DSP oracle and shared TX settings
Production commit 9a880dc09842f6692e6f73c9c5c5ac7a25f2ef42 adds dependency-free modulation reference oracles and a CTest target. Exact local-tested files match Git blobs 17ace240242d59829b402b2243edf7b59b0fddad and 8ce0a74025541ba68575bc53853ca31879f0af7b. Optimized, ASan+UBSan and TSan runs each printed "tx dsp reference tests: PASS".
Production commit 078dc497d07b1b28cee4f6ce5d26a773ac7481dd adds shared TX setting validation and normalized hardware-gain mapping. Exact local-tested files match Git blobs c73f1907c2dded6e3a78a7e3f79712fb730ed762 and 4d05b701ed7f942bd0959c7204dc3058b1b39a72. Optimized, ASan+UBSan and TSan runs each printed "tx settings tests: PASS".
The DSP oracle fixes initial contracts before implementation: 50% AM reference depth with bounded peak, ideal USB/LSB polarity and spectral measurement helpers, and NFM phase sensitivity with 5 kHz full-scale deviation. Gqrx receiver defaults and GNU Radio historical nbfm_tx both support 5 kHz deviation / 75 us FM emphasis as the initial compatibility baseline.
Full Gqrx/GNU Radio/Qt candidate build is still not available locally. Attempts to hydrate Debian/Conda development packages through the external download path were blocked. No GNU Radio-dependent production code was promoted.


## Session 002 reconciliation addendum — live qualification evidence
Date 2026-12-03. Operator: AI-assisted research/execution; no human code contribution or physical SDR validation claimed.
The user-provided mission head `a6d224f6dc28591c79e3842f4010c8deca2d938b` was stale. Live main had already advanced through Sessions 002–004; this addendum preserves that history and only appends evidence. Fork master remains exact upstream base `5f5c9afc6f4d27eabdc45dcf2d9c050781de5555`. Production feature work already present at `078dc497d07b1b28cee4f6ce5d26a773ac7481dd` was not modified by this reconciliation.
Live BountyHub terms were directly retrieved. All ten TX PRs were re-searched and their formal reviews/inline threads audited; no argilo PR review was found. `argilo/contest-sdr` was audited for concrete T/R timing and device-specific padding. #1445 was removed from combined-PR scope pending fresh current-stack reproduction; #1467 remains excluded; #1442 remains rejected.
Exact-base upstream Actions run `45264932710` was expanded to job-level evidence. All 12 Linux jobs succeeded: Ubuntu 20.04/22.04/24.04/26.04 × PulseAudio/PortAudio/Gr-audio. Ubuntu 20.04 is Qt5; later Linux matrix entries are Qt6. Upstream CI contains no behavioral test step and the pinned source tree contains no CTest/QTest suite.
A deterministic software-only RX fixture kit was added under `evidence/session-002/fixtures/`. Local Python syntax validation and generation exited 0. Each 2-second, 240 ksps complex-float IQ stream is 3,840,000 bytes; exact SHA256 values are recorded in the fixture README. This qualifies fixture construction only. No exact-baseline runtime Gqrx audio/recording/UDP/Save-As/source-switch trace was produced in the dependency-poor shell.
Acceptance update: P1-01/P1-02/P1-03 pass for exact-base compile matrix evidence; P1-05 passes as test inventory with the zero-test gap explicit; P1-04 is PARTIAL because fixtures exist but runtime behavior remains unexecuted. P0-02 remains PARTIAL because private account/Stripe eligibility was not inspected.


## Session 005 — candidate build qualification and test-gate correction
Date 2026-12-03. Operator: AI-assisted execution; no human authorship or physical SDR validation claimed.
Production feature branch entered this qualification phase at 078dc497d07b1b28cee4f6ce5d26a773ac7481dd. Hosted run 47025393031 proved the full Gqrx application could configure and compile on Ubuntu 20.04/Qt5 and Ubuntu 24.04/Qt6 across PulseAudio, PortAudio and Gr-audio, but the run failed only at artifact upload because matrix image names contained ':' characters. More importantly, Release builds defined NDEBUG while all three foundation tests used assert(), making their apparent passes semantically vacuous.
A narrow production test-only commit ce94b923fa249d476adcf229298ba456fcdb79b9 replaced assert-based checks with an always-active TEST_CHECK helper. No application source changed. Qualification run 47026613074 then built all six configurations and uploaded all six artifacts, but its Ubuntu 20.04 artifacts showed CTest 3.16 had interpreted 'ctest --test-dir build' from the workspace root and registered Total Tests: 0. Those Qt5 jobs were therefore not credited as test passes.
Mission run 47027433965 contained a workflow-definition corruption introduced while repairing that CTest command; it created zero jobs and is recorded as a mission harness failure, not a Gqrx failure.
The repaired workflow used '(cd build && ctest -N)' and '(cd build && ctest --output-on-failure)' and fails hard on Total Tests: 0. Qualification run 47027550591 completed success across all six combinations. Every job checked out ce94b923fa249d476adcf229298ba456fcdb79b9, built target gqrx, reported Total Tests: 3, executed all three tests successfully and uploaded a retained evidence artifact. No TEST_CHECK failure appeared. Exact job IDs and artifact digests are in evidence/session-005/CANDIDATE_QUALIFICATION.md.
Scope conclusion: current dependency-free TX foundations/settings/DSP oracles plus their test integration are Linux build-qualified on the practical Qt5/Qt6 × three-audio-backend matrix. This is not evidence that an actual GNU Radio TX graph exists, transmits, meets latency/sample-boundary requirements, works on Windows/macOS, or passes any physical SDR gate. BUILD-01 remains PARTIAL.
Exact next gate: finish exact-base software RX runtime qualification, then only proceed to GNU Radio-dependent production integration if baseline behavior and source/recording lifecycle evidence are sufficient.


## Session 002 runtime closure addendum — exact software baseline
Date 2026-12-03. Operator: AI-assisted execution; no human code contribution or physical SDR validation claimed.
Exact upstream/fork base remained `5f5c9afc6f4d27eabdc45dcf2d9c050781de5555` / tree `71e09e4cb27cc2e036c9f1c500dcd6db136aed86`. Fork master was not modified.

Hosted baseline workflow run `47038060823`, job `144019173659`, completed successfully on Ubuntu 24.04.5 with GCC 13.3.0, CMake 3.31.6, GNU Radio 3.10.9, gr-osmosdr 0.2.0.0 and Qt 6.4.2. Artifact `15686721605` is 957012 bytes with digest `sha256:f3806fbeb79b098e30c9150423d43d02b1d7508195b9d59183225c286dedf196`. Compact raw textual evidence is persisted in `evidence/session-002/runtime/run-47038060823/`.

Actual runtime coverage: real pinned Gqrx file-source startup; DSP and remote frequency/mode/audio controls; IQ recording; WAV recording; UDP streaming; A→B→A source change with 1 kHz→2 kHz→1 kHz FFT signatures; current-version Save As state preservation; clean exit. P1-04 is promoted to PASS_SOFTWARE. Upstream still has no meaningful behavioral CTest/QTest suite, so the zero-test gap remains explicit.

The corrected #1467 reproducer used a profile with no configversion, selected USB/2700 live and performed Save As. Before: DSP=1, F=100010000, USB/2700, AF=-12.5. After: DSP=1, F=100010000, OFF/0, AF=-12.5. The issue is therefore reproduced, but excluded from the TX combined PR because its configuration migration/reload root is unrelated and PR #1471 already exists. #1445 remains deferred without a fresh current-stack SoapyRemote/hardware reproduction. #1442 remains excluded as intended semantics.

No production implementation was created as part of this baseline closure. Existing feature branch head `ce94b923fa249d476adcf229298ba456fcdb79b9` is being separately requalified with a full hosted matrix before any further production edits.


## Session 002 continuation — qualification harness correction
Date 2026-12-03. Production candidate remained `607a822fe230193ca7cabd2410c72deac0e330d7`; no production code was changed during this correction.

A manual inspection of run `47039341518` job `144023455721` found that the sanitizer job's green conclusion was not valid test evidence. Its CTest log reported all three tests as `Not Run` because the workflow attempted to build non-existent targets `tx_foundation_test`, `tx_dsp_reference_test`, and `tx_settings_test` instead of the actual CMake targets `gqrx_tx_foundation_test`, `gqrx_tx_dsp_reference_test`, and `gqrx_tx_settings_test`. Both the build and CTest commands were piped through `tee` without `pipefail`, masking their non-zero exits. Therefore no sanitizer pass is credited from run `47039341518`, and the same sanitizer portion of earlier corrected-harness run `47038678290` must not be treated as a sanitizer pass without raw-log proof.

An attempted incremental workflow edit at mission commit `b2fcf323245576b6265bc9ae53918b3350c263a7` corrupted the YAML because a JavaScript string-replacement token was interpreted specially. That commit is a mission-harness failure only; it did not touch `aprashnasuraj2-dev/gqrx` or any production source. The workflow was then replaced atomically at mission commit `ba5cf5042e429188e1b2e84008bab2b65e5242cc`.

The restored qualifier uses explicit Bash `set -euo pipefail` for configure/build/test pipelines, builds the exact `gqrx_tx_*` targets under ASan+UBSan, inventories CTest and requires exactly three discovered tests before execution, and preserves logs as artifacts. Matrix and sanitizer results are considered unqualified until a run of this strict workflow completes and raw logs confirm execution.


### Qualification harness portability correction
Strict run `47039683750` validated that the corrected sanitizer job truly built and executed all three tests under ASan+UBSan, and Ubuntu 24.04 / PortAudio full-built Gqrx and executed the same three tests successfully. However, Ubuntu 20.04 / PortAudio failed the inventory guard because CTest 3.16 did not honor the newer `ctest --test-dir build` invocation: the log showed `Test project .../missionimpossible` and `Total Tests: 0` even though the three test binaries had built. This is a workflow portability defect, not evidence of a candidate test failure.

Mission commit `639d1ea97a49cdc7d8fb20a254340fbdcce0561a` replaces `--test-dir` with a portable subshell that changes into `build` / `build-san` before running CTest. Run `47039683750` is therefore partial evidence only; no full-matrix pass is credited from it.


### Session 002 continuation — strict foundation qualification closure

Strict portable workflow run `47040154778` completed successfully against exact production candidate `607a822fe230193ca7cabd2410c72deac0e330d7`, tree `e395847fe68ea76a6f067211a2a569423f16114c`. All 12 Linux cells (Ubuntu 20.04/22.04/24.04/26.04 × PulseAudio/PortAudio/Gr-audio) succeeded, and the dedicated Ubuntu 24.04 ASan+UBSan job succeeded.

Representative raw-log verification confirms that the fixed workflow did not merely produce green conclusions: Qt5/CMake 3.16.3 and Qt6 cells full-built Gqrx, required exactly three CTests and executed all three successfully. The sanitizer job built the actual `gqrx_tx_*` targets, discovered exactly three tests and executed 3/3 successfully; no sanitizer finding appeared in the inspected test output.

Durable job/artifact IDs and SHA-256 digests are recorded in `evidence/session-002/qualification/run-47040154778/MANIFEST.md`. This qualifies the current foundation code for further software integration. It does not qualify any actual TX graph, PTT/RPC path or physical SDR behavior because those are not implemented/tested yet.


### Mixed-backend identity qualification
Production head `b84072a4f690bcc689079671dccc8da0175918b9` changes device qualification so a configured RX string must contain exactly one known gr-osmosdr source-backend marker before UHD/HackRF/Pluto authorization is considered. Adversarial mixed descriptors such as `rtl+hackrf`, `file+uhd`, `airspy+soapy`, and `netsdr+uhd` are denied.

Strict run `47041009241` completed successfully in all 12 Linux matrix cells plus ASan+UBSan. Durable job/artifact identifiers and digests are recorded in `evidence/session-002/qualification/run-47041009241/MANIFEST.md`. Physical device identity remains unverified.


## Session 006 — deterministic GNU Radio modulation engine
Date 2026-12-03. Operator: AI-assisted implementation and qualification; no human authorship or physical SDR validation claimed.

Production branch `feature/gqrx-1336-tx-lifecycle` entered this work at `274a8fa322b155be3e304135167080edf2c7bd6c`. Commit `2641772dbce2a117e74e7ae2d72d19fb9bdf8927` added a float-to-complex GNU Radio sync-block modulator for AM, USB, LSB and NFM plus a real GNU Radio vector-source/vector-sink CTest. The first qualification run `47042263209` failed before executing the new test because the test used non-portable typed header names `vector_sink_c.h` / `vector_source_f.h`. That is recorded as a genuine candidate portability defect, not hidden as infrastructure noise.

Commit `74105b7480461d6b4e549e73e697d1f98f9ead74` corrected only those include names to the portable GNU Radio headers. Run `47042660322` then completed successfully across Ubuntu 20.04/22.04/24.04/26.04 × PulseAudio/PortAudio/Gr-audio plus the Ubuntu 24.04 ASan+UBSan job, with exactly four CTests discovered and executed.

Commit `0cbb5bf8d13b2d4cdda35529cf9647ccaab61181` strengthened the test oracle without changing modulation code: AM sideband balance and distortion are measured, NFM 99%-power occupied bandwidth is computed and bounded by the predeclared 20 kHz guard, and SSB metrics are emitted to retained evidence. Final run `47043413211` completed successfully in all 12 Linux matrix cells plus ASan+UBSan. Representative raw logs show Qt5/CMake 3.16.3 and Qt6/CMake 3.28.3 full-building Gqrx and executing 4/4 tests.

Observed sanitizer metrics at the exact final SHA: AM depth 0.5, peak 1, sideband imbalance 0 dB, second/third-harmonic metric -153.339 dBc; NFM peak deviation 2500 Hz and 99%-power occupied bandwidth 8000 Hz; USB/LSB worst observed opposite-sideband suppression 48.1567 dB at 300 Hz and worst carrier suppression 59.183 dB. No ASan/UBSan finding appeared in the inspected sanitizer output.

Acceptance consequence: TX-01 through TX-04 are PASS_SOFTWARE. This does not qualify rate conversion (TX-05), complete TX gain/device path, sink ownership, PTT, GUI/RPC, physical RF, device-specific settling/padding or RF-off. BUILD-01 and SAN-01 remain PARTIAL for the complete candidate. Exact durable run/artifact identifiers and representative raw excerpts are under `evidence/session-006/modulator/run-47043413211/`.

Exact next work: implement and qualify post-modulation complex rate conversion from the fixed 48 kHz modulation domain to validated device sample rates, with deterministic spectral/reference checks and invalid-rate rejection, before constructing any hardware sink.


### Session 006 continuation — post-modulation rate conversion and burst-tail discovery

Production commit `7fedd50bbf47c37443bae69f5cc09f4ed36d4d80` links `tx_modulator.cpp` into the actual Gqrx source registry and adds `tx_baseband`, which keeps modulation at 48 kHz then uses Gqrx's existing complex PFB resampler to reach the requested output rate. This also corrects a system-integration gap discovered during review: the previously qualified modulator CTest compiled its source directly, while the Gqrx application source registry did not yet contain it.

Qualification run `47044414830` completed successfully across Ubuntu 20.04/22.04/24.04/26.04 × PulseAudio/PortAudio/Gr-audio plus ASan+UBSan, with exactly five CTests. Steady-state USB spectral behavior remained above the 40 dB sideband/carrier guards at 48 kHz, 96 kHz, 480 kHz, 1.92 MHz and 2.4 MHz.

The same run exposed a burst-boundary defect that prevents TX-05 from being marked complete. For a finite 9,600-sample audio vector, observed output counts were: 9,600 at 48 kHz (expected 9,600), 16,384 at 96 kHz (expected 19,200; deficit 2,816 / 14.67%), 94,070 at 480 kHz (expected 96,000; deficit 1,930 / 2.01%), 383,520 at 1.92 MHz (expected 384,000; deficit 480 / 0.125%), and 477,901 at 2.4 MHz (expected 480,000; deficit 2,099 / 0.437%). This is concrete software evidence aligned with the maintainer's dropped-end-samples concern.

Acceptance consequence: TX-05 is PARTIAL, not pass. LIFE-06 is PARTIAL because a deterministic dropped-tail counterexample now exists, but marker continuity, latency distributions and the eventual drain policy are not yet qualified. No hardware/RF conclusion changes.

Exact next work: replace implicit EOF/stop semantics with an explicit TX epoch drain protocol that stops accepting new audio, emits a bounded flushing tail through modulation/resampling, proves no old-epoch samples survive into the next key, and only then permits sink stop/release.

### Session 006 continuation — burst-drain closure and fail-closed sink boundary

The initial finite-source rate-conversion run exposed a real tail-loss defect rather than a test artifact. Runs 47045492204 and 47045936928 then failed while tightening the drain oracle; the latter preserved a concrete 48 kHz final-tail peak of 0.0027494 with only 256 SSB drain samples. Production commit 966844cc908ca7e2e2a30351ba312fde737a1e08 moved the TX-only PFB to output_multiple(1), derives drain from the actual PFB filter history and added end-marker boundary tests. Run 47046190294 succeeded for that intermediate design. Commit e9e7adc17bb88bbfa4dbb4fcee6c3b3a3cf44fa8 fully displaced all 257 SSB circular-history entries, and 3bd22379b800f32dfa14a1afd8db66aa8198567d aligned the test budget.

Final drain run 47046630892 succeeded across all 12 Linux cells plus ASan+UBSan with exactly five CTests. At 48k/96k/480k/1.92M/2.4M the drained graph produced at least one complete payload-duration, preserved an end marker beyond the nominal payload boundary, and ended at complex magnitude zero. Representative output counts were 9857, 19738, 98690, 394760 and 493451 for a 9600-sample input payload plus the derived drain. TX-05 is therefore PASS_SOFTWARE; LIFE-06 remains PARTIAL because device/driver tails and end-to-end latency distributions are not qualified.

Production commit 89137385c5a96c206395a65ec906d17d33859564 added a fail-closed tx_sink_session boundary around explicit normalized gr-osmosdr sink acquisition/configuration. Its first qualification run 47046958592 exposed a portability defect: newer GNU Radio linkers required the runtime dependency explicitly while Ubuntu 20.04 succeeded transitively. Commit 305ff7dce3f5244abdfd0fa6e78b85e4c5063e76 added the explicit GNU Radio blocks/runtime link dependency. Final run 47047402246 completed successfully across Ubuntu 20.04/22.04/24.04/26.04 x PulseAudio/PortAudio/Gr-audio plus ASan+UBSan, five tests in every cell.

The sink tests prove software-only fail-closed properties: unsupported/mixed/unstable descriptors never reach the factory, the normalized exact descriptor reaches the fake sink, invalid settings fail before open, actual returned sample rate/frequency/gain are validated, manual gain and a valid range are required, and post-open failures remain uncertain. TX-06, DEV-04 and DEV-05 are PASS_SOFTWARE. Real USRP/HackRF/Pluto selection, exclusive hardware ownership, driver buffers and RF-off remain unverified.

A subsequent source-edge audit found that decimation=1 IQ recording creates a second direct src->iq_sink edge. Any production RX release primitive must detach both direct source edges before src.reset(), then reconstruct them on successful reacquisition. Exact next implementation target: a fresh-per-PTT TX graph/epoch gate plus an explicit receiver release/reacquire adapter that preserves these source-edge invariants; only after that may the existing tx_transition state machine be connected to production hardware operations.


## Session 007 — sink safety and software TX epoch isolation

Date 2026-12-03. Operator: AI-assisted implementation and qualification; no human authorship or physical SDR validation claimed.

Production commit `f5d7132644a5654b691e8bcfdaa1d9bd881588cb` hardened the fail-closed TX sink boundary against backend frequency clipping. Before gain configuration, the requested frequency must be inside an advertised TX range; the returned tuned frequency must remain within at most half one advertised tuning step, with a one-hertz minimum allowance for continuous-tuning ranges. Qualification run `47048271893` completed successfully in all twelve Ubuntu/audio cells plus ASan+UBSan. This is software-only fake-sink/configuration evidence; no physical radio was opened.

Production commit `b29fad2a0cd8884b63e007250977287c2d020c09` introduced a fresh-per-PTT bounded audio epoch buffer and GNU Radio ingress/source blocks. Qualification run `47048986290` passed all twelve Linux matrix cells but failed its sanitizer job because the workflow registered six tests while the sanitizer build command still built only the previous five test targets. The failure is retained as qualification-infrastructure evidence; it is not represented as a product pass.

The branch subsequently removed an experimental redundant drain-gate path and retained one unified epoch implementation. Exact cleaned production head `e911b5d5602117f04a90e25817d7771ffce95c5e` adds fresh-graph DSP epoch-isolation coverage in addition to the bounded audio epoch tests. Final qualification run `47049444520` completed successfully across Ubuntu 20.04/22.04/24.04/26.04 × PulseAudio/PortAudio/Gr-audio plus the Ubuntu 24.04 ASan+UBSan job. Every cell used a strict six-CTest inventory. The sanitizer job built and executed `gqrx_tx_audio_epoch_test`; all six CTests passed and the standalone epoch test reported PASS with no inspected ASan/UBSan finding.

Acceptance consequence: `TX-07 Epoch isolation` is `PASS_SOFTWARE`. The proof covers fresh software epoch state, bounded overflow, release-time rejection of late samples, exact software tail generation and independently fresh DSP graphs. It does not prove driver/device stale-buffer behavior, physical T/R latency or RF-off; `LIFE-06`, `LIFE-09` and all hardware gates remain incomplete.

Architecture research during this session found two portability constraints. GNU Radio 3.8 selector forecasting requires all selector inputs, while GNU Radio 3.10 forecasts only the active input; therefore a microphone/zero selector cannot be used as a portable dekey guarantee because a stalled microphone can starve the 3.8 graph. Separately, GNU Radio's PortAudio source honors `ok_to_block=false`, but the inspected ALSA source in both 3.8.1 and 3.10.9 still executes blocking `snd_pcm_readi`; the flag is not a universal audio-capture teardown guarantee. The selected architecture therefore keeps capture and finite TX graphs separable through the bounded epoch state, and does not make RF-tail completion depend on microphone teardown.

Exact next technical gate after this recorded state: qualify deterministic audio-prefill readiness, then expose the already-owned TX sink as the exact connectable GNU Radio block so runtime graph construction cannot reopen or fall back to another radio.


## Session 008 — runtime ownership integration begins

Date 2026-12-03. Operator: AI-assisted implementation/research; no human authorship or physical SDR validation claimed.

The production branch resumed from the Session-007 qualified head `e911b5d5602117f04a90e25817d7771ffce95c5e` through the pre-existing unqualified audio-prefill commit `b6f71aa0e0d7f65b8915cc245f04a01fff6bd995`. The live branch was not reset or re-investigated from the stale Session-002 state.

Production commit `7058db4de9ee69abc56539f3987b967a2afd197a` exposes the gr-osmosdr sink already owned by `tx_sink_session` as a connectable GNU Radio `basic_block_sptr`. The fake sink test now supplies a real GNU Radio null-sink block and verifies that the graph block exists only while the session owns the TX device. This prevents the future runtime graph from reopening or rediscovering a transmitter after the fail-closed identity/configuration boundary has already selected one.

A lifecycle audit exposed a pre-transition correctness gap: RX state snapshot/descriptor/settings validation must happen before ownership mutation. If snapshotting were hidden inside `stop_rx()`, a harmless getter/precondition failure could force sticky FAULT despite RX still being owned and running. Production commit `379eeac99f4d815b2f49b1ade767048f727a7da3` therefore adds side-effect-free `prepare_tx()` to `tx_transition_ops`. Returned failure or exception leaves the transition in RX with no PTT owner and does not call `stop_rx()`; dedicated fake-operation tests cover both paths.

Current exact production head is `379eeac99f4d815b2f49b1ade767048f727a7da3`. Its push workflows are CI run `47052196596` and Build run `47052196590`; both were still queued at this checkpoint. Neither `b6f71aa`, `7058db4` nor `379eeac` receives new qualification credit from this checkpoint. The last fully qualified production candidate remains `e911b5d5602117f04a90e25817d7771ffce95c5e` until raw current-head logs prove otherwise.

Next engineering gate after current-head qualification: implement a transactional receiver source release/reacquire adapter. Preflight must capture actual device state; release must detach every direct source edge including `src -> iq_sink` when decimation=1 and IQ recording is active; reacquisition must restore the exact source without dummy-source fallback and verify restored hardware state before reporting RX ownership.


### Session 008 live-upstream recheck

Live upstream `master` remains exactly the pinned base `5f5c9afc6f4d27eabdc45dcf2d9c050781de5555`, so no rebase is required before the current runtime-lifecycle work. Issue #1336 remains open. Its current discussion continues to make maintainability, burst/tail correctness, latency, device-specific behavior and honest RF limitations central; the bounty owner additionally rejects fully vibe-coded submissions and prefers human developers with hardware experience. P0-05/HAND-02 therefore remain open final-submission gates. No upstream interaction was performed.


### Session 008 prerequisite promotion

Strict workflow run `47052718763` finished 13/13 successful jobs for exact production head `379eeac99f4d815b2f49b1ade767048f727a7da3`. Every raw job log contains the exact candidate SHA, exactly six discovered tests and six passing tests; the dedicated sanitizer job contains no ASan/UBSan diagnostic. Native Build run `47052196590` also succeeded on AppImage, Windows and both macOS architectures, with non-fatal unsigned-bundle codesign verification messages retained for macOS x86_64.

Therefore `379eeac...` becomes the new fully software-qualified component candidate. This does not close runtime lifecycle, hardware, human-contribution or PR-readiness gates. The next production increment is the already-evidenced receiver descriptor-truth correction before implementing the transactional RX handoff.


### Session 008 recorder-topology regression result

The source-chain helper candidate `dbe0bf3423063d33f24dfeba5954f675caf2b249` passed both the live-descriptor regression and the new real-receiver IQ-topology runtime. The topology recording proved a 1 kHz fixture in the first window and 2 kHz fixture in the final window after A->B source switch and decimation 1->2->1, so the recorder follows the live producer rather than remaining attached to the old source. This closes the specific software topology defect discovered during TX handoff qualification; current later heads still require their own exact-head qualification.


### Session 008 integrated TX final-candidate hardening checkpoint — 2026-12-03

Current frozen production candidate is `2493dd3ca37c1681980f21e92581e1b861fda292`; management pin is `260fc86dcdf6d8984907e858df62e0aba3b11bb6`. A focused final audit closed microphone scheduler-cleanup lifetime, cleanup-pending reuse/attach, modulation validation, invalid-mode, and fault-shutdown RF-ordering defects. Exact run IDs and evidence status are recorded in `evidence/session-008/CURRENT_CANDIDATE_AUDIT.md`.

All exact-head production and management qualification jobs are queued at this checkpoint. Therefore this candidate is NOT YET SOFTWARE-QUALIFIED. No hardware/RF or human-review claim is made. Code should remain frozen unless exact-head qualification or a concrete new audit finding requires a change.


### Session 008 squash-ready review surface

The engineering branch remains preserved at `2493dd3ca37c1681980f21e92581e1b861fda292`. A separate review branch `review/gqrx-1336-tx-support` was created at `f898a9d1690302a21b0b198be671b4afafb2a2ca`, directly on upstream `5f5c9afc6f4d27eabdc45dcf2d9c050781de5555`. Both commits have exact tree `1c4ab451ea9756bfa6fc07b3252d2e39334e57cb`. This removes the 168-commit engineering-history burden from the prospective PR without rewriting evidence history. Exact-SHA qualification was repinned to the review commit; no earlier SHA is promoted as final evidence. See `evidence/session-008/SQUASH_PROVENANCE.md`.


### Session 008 review-candidate portability failure and replacement

The first squash-ready review candidate `933832a7bb7fd6e901ea7389589141313bd30b51` failed four runtime qualification jobs before harness execution because `tests/tx_graph_session_test.cpp` included unavailable `gnuradio/blocks/vector_sink_c.h` on the Ubuntu 24.04 GNU Radio package. RX handoff, descriptor, IQ topology and stream runtime jobs all had the same compile failure; there was no second runtime failure signature.

Engineering commit `2493dd3ca37c1681980f21e92581e1b861fda292` changed that single include to portable `gnuradio/blocks/vector_sink.h`. New squash-ready review candidate `f898a9d1690302a21b0b198be671b4afafb2a2ca` is one commit directly on upstream and has exact tree `1c4ab451ea9756bfa6fc07b3252d2e39334e57cb`, identical to the engineering head. Qualification pin `13c49610c9e4932050d0f6ec3b8a3aa1d695ccd9` targets the replacement candidate. See `evidence/session-008/SUPERSEDED_933832A_FAILURE.md`.


### Session 008 DockRDS compile failure and replacement review candidate

Candidate `8613ea502998c77d4e290c9ace6451e05cf08718` passed the previously failing GNU Radio header location but RX-handoff build then exposed a production C++ name-hiding error: `DockRDS::setEnabled()` hides inherited `QDockWidget::setEnabled(bool)`, so the two TX suspend/resume widget calls did not compile. The runtime harness never executed.

Engineering commit `2493dd3ca37c1681980f21e92581e1b861fda292` explicitly qualifies the two calls through `QDockWidget`. New one-commit review candidate `f898a9d1690302a21b0b198be671b4afafb2a2ca` has exact tree `1c4ab451ea9756bfa6fc07b3252d2e39334e57cb` and parent `5f5c9afc6f4d27eabdc45dcf2d9c050781de5555`. Qualification pin `13c49610c9e4932050d0f6ec3b8a3aa1d695ccd9` targets this candidate. See `evidence/session-008/SUPERSEDED_8613EA_FAILURE.md`.


### Session 008 foundation/runtime stabilization and current review candidate

After the DockRDS compile fix, exact candidate `9d54ce5232a75e854fbb569fa14b0c46b509b7cc` reached runtime qualification. RX handoff, live descriptor and IQ topology runs completed successfully, while stream handoff exposed a header-only WAV despite live pre/post UDP. Foundation qualification exposed three stale/over-strict test oracles plus a real reentrant `RemoteControl::stop_server()` socket-set mutation race causing intermittent segfaults.

Engineering `76af3e6738ae975207cdb6acaf056de79a3c9402` moves socket ownership out of callback-visible containers before close, disconnects socket callbacks, emits owner loss once, and adds a direct regression. It also updates the state-machine, AM mic-gain and PFB epoch-isolation tests to measure their intended invariants. Exact `71970ea4...` sanitizer/Linux diagnostics then passed every corrected test except a second stale failed-start exception oracle. Engineering `2493dd3ca37c1681980f21e92581e1b861fda292` aligns that final oracle with `abort_tx`.

Current squash-ready review candidate is `f898a9d1690302a21b0b198be671b4afafb2a2ca`, exact tree `1c4ab451ea9756bfa6fc07b3252d2e39334e57cb`, parent unchanged upstream `5f5c9afc6f4d27eabdc45dcf2d9c050781de5555`. Qualification pin `13c49610c9e4932050d0f6ec3b8a3aa1d695ccd9` targets it. See `evidence/session-008/SUPERSEDED_9D54_71970_FINDINGS.md`.


### Exact review-candidate runtime qualification — d0f2231d

Exact review candidate `d0f2231dc6f358588d15ac81510b8e97e004dea2`, tree `8f2bbc05a03954c9781f1f22dc5e49afad22805e`, now has the following raw-log-qualified runtime evidence:

- RX transactional handoff run `47090995184`: SUCCESS. Raw log proves exact candidate/tree and `receiver transactional handoff runtime: PASS`. The recorded I/Q output size was 2,228,008 bytes.
- IQ topology run `47090995208`: SUCCESS. Raw log proves exact candidate/tree, 501,715 recorded complex samples, a first-window 1 kHz fixture and final-window 2 kHz fixture with >10x discriminator, plus both runtime and analyzer PASS markers.
- Live receiver descriptor run `47092158296`: SUCCESS. Raw log proves exact candidate/tree, the deliberately injected missing-source open failure, and `receiver live-descriptor regression: PASS`.
- Final separated WAV-policy / UDP+I/Q handoff run `47093717551`: SUCCESS. Raw log proves exact candidate/tree, `active WAV handoff preflight rejected without RX mutation: PASS`, `receiver UDP+IQ handoff runtime: PASS`, and analyzer `WAV rejection policy and UDP+IQ handoff continuity: PASS`. Observed evidence: pre-handoff UDP 21 packets / 21,504 bytes; post-handoff UDP 77 packets / 78,848 bytes; finalized WAV 59,166 frames at 48 kHz stereo PCM16 with RMS 7,538.474; I/Q recording 323,554 complex samples with the expected 1 kHz fixture dominant in both first and final windows.

The final stream result required a harness correction, not a production change. Earlier combined harness attempts mixed UDP with the independent WAV-policy phase and produced header-only WAV files. A direct upstream-vs-candidate WAV control had already proven 83,742 frames on both sides. The final harness therefore tests the user-required independent properties separately: WAV-only side-effect-free PTT denial first; UDP+I/Q continuity through real handoff second.

These runtime results are software-only. They do not establish physical device ownership, driver buffering, RF-off latency, or emission behavior.
