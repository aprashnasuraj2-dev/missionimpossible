# Mission Impossible — RCS pre-PR engineering gates

Planning snapshot: 2026-12-01. Owner workspace: aprashnasuraj2-dev/missionimpossible. Upstream: microg/GmsCore#2994. This is a planning and evidence repository, not the upstream fork. No implementation, device test, or upstream PR is claimed.

## Decision and rules

Aim for a real, maintainable incremental contribution to the existing RCS work, with honest attribution. The sponsor offers USD 14,999; a version-specific solution receives half under the issue terms. Full reward is not a realistic assumption: the sponsor has already reported #3360 working on 30 users, 10+ carriers and one device model; maintainer recommends improving existing work and says untested real-device/real-SIM submissions should not expect a bounty. Payment is separately controlled by sponsors. Do not submit another parallel integration or claim ownership of existing work. The supplied prompt's instruction to open a draft even if CI is red is superseded by the operator's current pre-PR requirement and upstream guidance: no upstream PR until the applicable gates are satisfied. No comments, mentions, claims or PRs without a genuine new contribution.

Use status NOT_STARTED / IN_PROGRESS / PASS / FAIL / BLOCKED / NOT_APPLICABLE (reason required). A gate passes only with a linked artifact pinned to source and test environment; checklist ticks are not evidence. P0 = mandatory, P1 = required for any affected scope or documented rationale, P2 = optional stretch. Reopen affected gates after any source, build, ROM or dependency change. Never count planning as implemented engineering.

## Verified baseline (not our test results)

- Workspace: empty public repository, push/admin permissions verified. Root contents returned 404 "This repository is empty." It is not a usable fork at this point. Use this workspace for research/checklists; use an actual GitHub fork of GmsCore for contribution branches. Do not import a disconnected history or overwrite existing repositories.
- Upstream master tip observed: 8d60ac18ed44aea00f6d1cbc302edcc59c4a5ab3 (recheck before branching).
- #3359 opstic/GmsCore:constellation b7d91f0a7a63fe135baba63bd9d092548b7b823c, open; Constellation.
- #3360 opstic/GmsCore:asterism 2a680646cbfaf3a4a484bd4dc8f53c21404c8c4b, open; depends on #3359, recommended candidate base.
- #3361 closed unmerged; version research. Do not change advertised version or security properties simply to obtain acceptance.
- #3385 closed unmerged; reported real messaging, but rooted/other constraints and evasion approaches are not acceptable here.
- #3851 open e31a421fd439e947c2f560eef7fd96e042606854; lifecycle, concurrency, diagnostics and integration changes. Historical tests are not tests of this project.
- #3924 open 3618f5f4c6811fc650ac02a2ee17b33d2e1ff85b; IID/key acknowledgement fixes already implemented by credited contributors.
- #3962 open 450a80d4151e5e07b9b702a1c11c806b562513d8; stub-based claims; reject as baseline absent stronger evidence.
- #3976 open d66138ba5714a5b1d87646c83cff6a11f6261d1e; author reports 135 unit tests and 15 instrumentation tests; full APK assembly/lint and real SIM validation not established in PR body. Build failure reported in auth AIDL resolution. Do not claim this work.

## Phase A — repository, provenance and governance (P0)

- [ ] A01 Verify authenticated account and upstream/fork read/push/PR scopes; record exact capabilities and errors without tokens.
- [ ] A02 Locate existing real fork under operator account. If absent, create via GitHub Fork UI once; verify upstream parent/source and default ref. Connector has no exposed fork operation; do not substitute creating a disconnected repository.
- [ ] A03 Keep missionimpossible as planning/evidence workspace; use a real fork for code; never force-push default branch. If owner insists on same name, resolve GitHub naming/ownership explicitly, never delete existing repo.
- [ ] A04 Read README, LICENSE, LICENSES, CONTRIBUTING/AGENTS/CLAUDE and PR template if present; record absence, applicable conventions and explicit AI policies. Check current upstream discussions.
- [ ] A05 Record upstream master SHA, canonical PR heads, merge-base, branch ancestry, tags, timestamp and contributor identities; verify latest status immediately before work.
- [ ] A06 Determine if #3360 is still maintainer-preferred; if merged, branch from master; if unmerged, use its exact head for local comparison and seek an appropriate clean contribution destination.
- [ ] A07 Verify actual branch/commit availability in fork; fetch canonical contributor refs and preserve original commits/authorship; no invented attribution trailers.
- [ ] A08 Read Gradle wrapper, settings.gradle, build.gradle, gradle.properties, workflows, manifest and module graph; map Java/Kotlin/API-level constraints. Do not assume minSdk or JDK from historical comments.
- [ ] A09 Build PR/issue/commit overlap matrix (including #3359, #3360, #3361, #3385, #3851, #3924, #3962, #3976 and new hits); list touched paths, fix scope, tests, remaining gaps.
- [ ] A10 Establish stop conditions: no genuine uncovered defect, explicit contribution ban, no real SIM/device access, unacceptable privilege requirement, existing identical fix, or sponsor already resolved reward. Continue only non-public research where useful.

## Phase B — establish baselines and reproducibility (P0)

- [ ] B01 Acquire legally accessible official, unmodified Google Messages current stable and two distinct recent stable releases; log versionName/versionCode, source, release date, signer digest and APK/split hashes; do not redistribute APK.
- [ ] B02 Acquire supported ROM/device with locked bootloader, enforcing SELinux, verified boot, legitimate microG installation/update and no root. Verify release-signing compatibility and recovery path before any install.
- [ ] B03 Verify no genuine Google Play services is installed or handling calls on microG DUT; check installed packages, signer, active binding and microG build ID.
- [ ] B04 Inventory Android release/API, security patch, ROM/build fingerprint (redact where needed), microG build SHA, SIM/carrier/MCC-MNC, default SMS role, default data/SMS subscriptions, FCM state and permission choices.
- [ ] B05 Establish negative baseline on upstream master using same SIM, Messages version and environment; record first failing observable stage, elapsed time and error.
- [ ] B06 Establish canonical #3360 baseline with identical test conditions; record whether it already solves symptom and whether candidate defect is reproducible.
- [ ] B07 Where available, compare genuine sandboxed Play on separate reference device; do not count it as microG validation. Record confounders including cached registration and carrier policy.
- [ ] B08 Establish fresh vs previously verified SIM/number categories; avoid deleting user data without backup/permission, do not repeatedly reset provisioning or bypass cooldown.
- [ ] B09 Obtain lawful test SIMs and consenting RCS peer, plan local cost and carrier availability. Record constraints; no synthetic identity or SMS verification bypass.
- [ ] B10 Create redacted evidence manifest with timestamps, commit hashes, artifact SHA-256, test case, expected/actual, commands, exit code and stage; distinguish our execution from third-party reports.

## Phase C — causal investigation (P0)

- [ ] C01 Read real canonical source, interfaces, parcelables, service registrations, request builders and tests at pinned SHA. Build file/symbol/line/commit index.
- [ ] C02 Observe actual Google Messages binding requests; verify caller, transaction/service IDs, callback outcome; do not implement guessed com.google.android.gms.rcs.START or IRcsService stubs.
- [ ] C03 Map observed setup states: prerequisites -> bind -> configuration -> consent -> verification -> provisioning -> registration -> send/receive. Identify branch points and errors; state model is provisional until trace-confirmed.
- [ ] C04 Separate unsupported-device, perpetual setup, backend refusal, permission failure, consent pending, number mismatch, missing push token, carrier entitlement failure and post-provision delivery.
- [ ] C05 Correlate FCM/IID enrollment with Messages registration and token refresh; measure events, not credentials.
- [ ] C06 Inspect Phenotype/configuration dependency, including freshness and version handling, without hardcoding server flags or fabricating supported capabilities.
- [ ] C07 Compare Asterism consent handling: pending, denied, accepted, revoked and account/profile switch; establish actual UI contract; never auto-consent.
- [ ] C08 Map UPI and carrier TS.43 paths separately; document observed transition, server result categories and fallback conditions. Do not infer path from geographic region alone.
- [ ] C09 Inspect SMS MT/MO challenges using owner SIM only; verify permission gating, user consent/cost, timeout and duplicate delivery; never suppress platform confirmation.
- [ ] C10 Inspect genuine TS.43 SIM entitlement and EAP-AKA implementation against GSMA TS.43 and RFC 4187. Audit identity/realm consistency and request authentication with independent public/synthetic test vectors.
- [ ] C11 Inspect request signing/key generation, persisted acknowledgement, key rotation, IID error propagation and E.164 missing number handling; check already covered fixes before selecting.
- [ ] C12 Inspect final provisioning-document and registration boundary; validate genuine backend outcome with redacted logs; never fabricate integrity token, spoof device security status, conceal microG or replay credentials.
- [ ] C13 Review GrapheneOS official usage guide and relevant platform code as permission design reference; distinguish real Play implementation from microG.
- [ ] C14 Audit cross-layer permissions and caller identities, including phone/SMS, role, SIM auth and carrier privilege; produce least-privilege matrix across ROM/API versions.
- [ ] C15 For each proposed root cause record reproducible failing case, counterexample, alternative hypotheses, discriminating experiment, and actual result. Stop if evidence contradicts hypothesis.

## Phase D — choose precisely one original contribution (P0)

- [ ] D01 Rank uncovered defects by real user impact, reproducibility, security, scope, maintainability, overlap and locked-device applicability; no arbitrary bounty probability.
- [ ] D02 Treat IID empty token, stale key ACK and existing integration as already crowded; reject absent distinct reproducible defect.
- [ ] D03 Recheck TS.43 correctness at current heads; distinguish public-vector failure from live carrier failure; reject if already fixed.
- [ ] D04 Evaluate first activation transient failures, permission-denial recovery and fresh-consent state as investigation candidates only; prove an actual residual failure.
- [ ] D05 Compare candidate against #3360, #3851, #3924, #3976 and newest related PRs; document why it is not a duplicate.
- [ ] D06 Record ADR: root cause, impacted versions/ROMs, evidence, minimum patch, rejected alternatives, failure modes, rollback and boundaries.
- [ ] D07 Require a deterministic failing-before test plus real-device reproduction when feasible; no patch solely because an LLM suggested it.
- [ ] D08 Choose appropriate destination: existing contributor branch if invited/accepted, or master after dependencies merge; do not open an upstream PR with others' large unmerged diff.
- [ ] D09 Maintain operator-authored technical rationale in operator's own words; AI disclosure accurate. No fabricated human review or sign-off.

## Phase E — implementation correctness (P0 for chosen scope, otherwise N/A with reason)

- [ ] E01 Create rcs/<topic> branch on real fork at reviewed base SHA; record parent and clean diff.
- [ ] E02 Keep Java-only API module contracts and core logic separation as required by verified upstream conventions; preserve ABI/AIDL/parcel semantics and API guards.
- [ ] E03 Validate caller authorization, signature/package trust as designed by upstream, user/profile and subscription binding; no cross-app privileged proxy.
- [ ] E04 Represent real success, failure, pending and cancellation distinctly; callback exactly once under success/failure/race and Binder death; avoid main-thread network/disk work.
- [ ] E05 Make credential and key state atomic and correctly scoped; failure does not become empty-success, old ACK cannot apply to new key. Avoid unrelated changes.
- [ ] E06 Validate malformed/null/oversize/unexpected inputs at boundary, including missing number and absent SIM; fail closed where required; no secret logging.
- [ ] E07 Bind consent to actual user decision and relevant identity; revocation and role change remove access; do not widen permanent grants.
- [ ] E08 Validate TS.43 algorithm against specs where touched: consistent identity bytes, valid authentication, reject malformed/invalid challenges, constant-time authenticator comparison and safe error handling.
- [ ] E09 Bound retries, cancellation, concurrent requests, cache lifetime, timeouts and resource cleanup; honor backend cooldowns and rate limits.
- [ ] E10 Handle process death/restart, stale callbacks, network transition, subscription removal, profile changes and account sign-out; ensure persistence is correct.
- [ ] E11 Do not change global version/integrity behavior, release config, CI workflows or broad permissions to make a targeted test pass; no fake success stubs.
- [ ] E12 Apply smallest coherent patch (target <400 changed production lines when realistic); preserve licenses and author history; split tests logically.
- [ ] E13 Review all changes against exact source symbols, compile imports and generated AIDL/proto contracts; no proprietary code/decompiled copy.
- [ ] E14 Read committed files/diff back and verify no accidental unrelated paths, secrets, APK, signing material, or user logs.

## Phase F — deterministic and adversarial verification (P0)

- [ ] F01 Demonstrate regression fails on exact base and passes on candidate with same test; retain output/exit status.
- [ ] F02 Unit-test success, denied/missing permission, null/empty data, malformed response, timeout, cancellation and retry exhaustion relevant to patch.
- [ ] F03 Test independently derived public/synthetic known-answer vectors when cryptographic/protocol code touched; negative vectors reject modified authenticators.
- [ ] F04 Exercise concurrent calls and state transitions under controlled schedulers; no lost update, deadlock, double callback or cross-SIM cache reuse.
- [ ] F05 Test Android Binder binding, parcel round trip, unknown field tolerance and caller rejection; validate instrumented API-level behavior.
- [ ] F06 Test process recreation/persisted state, permission revoke, role switch, SIM removal and offline recovery with synthetic fixtures where possible.
- [ ] F07 Test older supported API boundary, current target OS and intermediate API; honor upstream minSdk, do not claim emulator telephony proves live SIM functionality.
- [ ] F08 Run upstream full build using documented wrapper/JDK; verify debug and release APK assembly, lint, relevant unit and instrumentation tests; include original baseline failures separately.
- [ ] F09 Investigate auth AIDL build issue only if reproduced on actual baseline/candidate; fix separately if unrelated to candidate; no CI task disabling.
- [ ] F10 Re-run from clean checkout of final SHA, pin dependency provenance, collect artifact hashes and CI URL; require green relevant checks; no stale test counts.
- [ ] F11 Run compatibility tests for existing check-in, account/auth, GCM/FCM, location, SMS retrieval, existing Phenotype clients and self-check where affected.
- [ ] F12 Compare baseline/candidate performance: startup, request duration, retries, memory, network and wakeups; set thresholds from observed baseline before candidate run (provisional <=10% median regression on controlled tests, no new unbounded loop).
- [ ] F13 Static analysis/security review: exported components, permissions, intent validation, TLS validation, secret leakage, dependency changes, exception paths and privacy; scan history and published artifacts.
- [ ] F14 Have operator or independent reviewer read final diff and challenge root-cause evidence; no claim of review until recorded.

## Phase G — physical acceptance (P0 for bounty; emulator is supplementary)

- [ ] G01 Verify locked bootloader, verified boot/enforcing OS, no root/Magisk and microG-only active service on physical device; record non-sensitive proof.
- [ ] G02 Install exact CI-built candidate through legitimate ROM signing/update channel; confirm artifact SHA/signing compatibility and rollback; do not unlock bootloader for acceptance.
- [ ] G03 Test latest official stable Google Messages with fresh setup and eligible SIM; record each real transition, backend acceptance, actual elapsed time; do not invent timeouts as guaranteed provisioning time.
- [ ] G04 Run same setup on two other distinct recent releases spanning available last-12-month window (proposal, not sponsor-mandated count); record exact version and hashes; latest must pass for full-bounty claim.
- [ ] G05 Exercise UPI/Jibe and TS.43 carrier paths with actual consenting SIMs; distinguish untested regions/carriers from supported claims.
- [ ] G06 Cover both SMS challenge paths if used by target carriers; verify real proof of number ownership, consent and SMS costs; no automated flood.
- [ ] G07 Demonstrate bidirectional RCS text with consenting peer, checking transport really RCS and not SMS fallback; document both sides and delivery.
- [ ] G08 Demonstrate attachments/media and delivery/read receipts where enabled; confirm encryption only if actual client evidence supports it. Do not equate RCS with E2EE universally.
- [ ] G09 Validate persistent registration and send/receive after reboot, airplane mode/network change, idle/Doze and app restart; record 24h and 72h checkpoints as proposed soak targets.
- [ ] G10 Test Wi-Fi and cellular, offline->online, transient service failure and retry/cooldown; no server abuse.
- [ ] G11 Test denied/revoked Phone/SMS permission and default role change; expected safe failure and recoverable user-driven re-grant; never silently bypass permission.
- [ ] G12 Where available, second device/ROM family, dual SIM and eSIM, default subscription change, SIM removal/reinsert, fresh never-verified number; mark unavailable rows BLOCKED or N/A with rationale.
- [ ] G13 Compare master/canonical/candidate controlled runs, accounting for inherited server state; demonstrate incremental benefit not just preexisting working RCS.
- [ ] G14 Collect redacted timestamped screenshots/video/logs and version/lock/no-root proof. Do not record phone numbers, IMSI, ICCID, IMEI, account IDs, tokens, message contents or private peer information.
- [ ] G15 Verify rollback/update: legitimate signed upgrade, retained unrelated features, downgrade only if supported; verify no new privilege or persistent credential leak.
- [ ] G16 Record matrix by device/ROM/API/lock state/build SHA/Messages version/carrier path/freshness/permission/network/result/stage/evidence; no blanket claim outside measured coverage.

## Phase H — permission/ROM alternative (P1, only if evidence requires)

- [ ] H01 Prove microG-internal fix cannot use existing public/system-permitted contract on target ROM; record actual Android denial and security rationale.
- [ ] H02 Identify platform component and narrow documented permission/special access needed; compare GrapheneOS implementation licensing and role gating, not copy proprietary code.
- [ ] H03 Design explicit user opt-in, least privilege, role/package/caller/subscription check, revocation and denial; avoid blanket privileged permissions and SELinux relaxation.
- [ ] H04 Validate negative unauthorized app/profile/role cases and locked-device deployment via normal signed ROM release; do not require shell-only persistent grants or unlocked bootloader.
- [ ] H05 Separate companion ROM patch and install guide from GmsCore diff; note which maintainer owns each; do not claim general AOSP compatibility if only one ROM works.

## Phase I — submission gate (P0)

- [ ] I01 Recheck issue open state, current canonical head, merged work, newer PR overlap and bounty sponsor terms; update baseline and repeat affected tests.
- [ ] I02 Confirm candidate adds original measurable value; preserve author commits, Apache-2.0 notices, references and accurate contribution attribution.
- [ ] I03 Rebase safely if needed; verify clean upstream/stacked diff contains only intended changes; rerun on exact final SHA.
- [ ] I04 Assemble evidence bundle: before/after traces, independent test results, CI run URLs, artifacts/hashes, real-SIM matrix, limitations, permissions and threat-model notes.
- [ ] I05 Produce concise maintainer-facing PR draft (not posted): root cause, minimal fix, reproduction, tests, untested scenarios, dependency base and honest AI assistance disclosure. Use Part of #2994, not Fixes unless truly complete and accepted.
- [ ] I06 Operator writes/reviews rationale and confirms real-device tests personally; do not claim human review, independent work or sign-off without confirmation.
- [ ] I07 Require all applicable P0 PASS, no material open security/compatibility defect, green full build and current-head evidence. A blocked physical gate is a hard NO-GO for a bounty-facing PR, not replaced by emulator screenshots.
- [ ] I08 Choose one clean contribution route consistent with maintainer guidance; if no original fix, provide private test report/review and do not submit a redundant PR.
- [ ] I09 Only after operator's pre-PR gate review: open at most one focused PR where it belongs; read back URL/head/base/diff/status. No upstream action has been taken by this plan.
- [ ] I10 Track reviews, exact-head CI and evidence updates; no bounty discussion in upstream technical threads. Sponsor-facing claim separate, fair allocation and prior attribution explicit.

## Evidence file conventions (proposed)

research/upstream-inventory.md; research/overlap-matrix.md; research/permission-matrix.md; research/root-cause.md; decisions/ADR-001.md; evidence/manifest.json; evidence/build/; evidence/unit/; evidence/instrumentation/; evidence/device/matrix.csv; evidence/security/; submission/PR-DRAFT.md. Only sanitized, authorized records in this public workspace. Raw logs, proprietary APKs, SIM/account identifiers, credentials, peer data and signing keys stay outside GitHub. Do not fabricate empty reports as PASS.

Gate record template: ID | status | source SHA | ROM/API | artifact SHA256 | test command/case | expected | actual | evidence URL | date | owner/reviewer | blockers.

## Priority and stopping policy

First execution tranche: A01–A10, B01–B04, C01–C03 and D05. Resolve physical-device procurement/access before large code investment. Next: controlled B05/B06, C investigation and one D decision. Only then implement E and test F/G. No false precision about schedule or payout. An existing solution that passes every test on our devices is a successful validation result, but not grounds to claim its authorship or the full bounty.

## Primary sources

- https://github.com/microg/GmsCore/issues/2994
- https://github.com/microg/GmsCore/issues/2994#issuecomment-4390002020 (sponsor validation)
- https://github.com/microg/GmsCore/issues/2994#issuecomment-4642335554 (maintainer recommendation)
- https://github.com/microg/GmsCore/issues/2994#issuecomment-5710796684 (physical testing and attribution)
- https://github.com/microg/GmsCore/issues/2994#issuecomment-3982571734 (specific human rationale/real SIM rule for RCS stub proposals)
- https://github.com/microg/GmsCore/issues/2994#issuecomment-4213343670 (merge vs bounty)
- https://github.com/microg/GmsCore/issues/3477 (attribution)
- https://github.com/microg/GmsCore/pull/3359
- https://github.com/microg/GmsCore/pull/3360
- https://github.com/microg/GmsCore/pull/3851
- https://github.com/microg/GmsCore/pull/3924
- https://github.com/microg/GmsCore/pull/3962
- https://github.com/microg/GmsCore/pull/3976
- https://grapheneos.org/usage#rcs
- https://github.com/GrapheneOS/os-issue-tracker/issues/6331
- https://www.rfc-editor.org/rfc/rfc4187
- GSMA TS.43: obtain the applicable published revision and pin it before implementation.

Initial state: all numbered engineering gates unchecked, some reconnaissance already observed in baseline. No code fork created, no upstream PR opened, no real-device or CI execution performed. This document is a plan, not a completed implementation.
