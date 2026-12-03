# the audit — Final engineering qualification

Date: 2026-12-02

## Executive result

the audit found a previously unqualified interoperability defect in the inherited TS.43 EAP-AKA attempt boundary, proved it on the exact first candidate, qualified a minimal correction before source modification, then advanced the production branch by one additive commit.

Final production head:
`dc77dd6739430f0e305da122d53221ba00ec83e1`

Final tree:
`ae18fc33e2c9a9e8af3cffaf5249602a876bbde6`

Parent:
`070a2a441c3235df482b40cb92ecfcb2446670f6`

Audited integration baseline:
`d66138ba5714a5b1d87646c83cff6a11f6261d1e`

The final branch is two commits ahead of the integration baseline, zero behind, and still changes only:
- `Ts43Verifier.kt`
- `Ts43TransportStateTest.kt`

No dependency, manifest, build-system, authentication-key, signature-policy or platform-protection change was introduced.

## Why the previously frozen candidate changed

The the audit protocol allowed production modification only for demonstrated correctness evidence. That condition was met.

The inherited implementation counts three total HTTP requests with `for (round in 1..3)`. The initial GET may itself carry the first EAP challenge. Three valid SIM-AKA challenge responses can therefore require a fourth HTTP request to receive the final token.

A focused test against exact first candidate `070a2a44...` supplied:
1. challenge
2. challenge
3. challenge
4. token

Observed on the unmodified candidate:
- result null
- only 3 HTTP requests
- request #4 never executed

This reproduced the interoperability boundary defect without carrier or external authentication traffic.

The same three-total-request loop was pinned in:
- microG PR #3784 head `ec206605ab97ada8369dade98ce822880f716033`
- microG PR #3976 head `d66138ba5714a5b1d87646c83cff6a11f6261d1e`
- PR #3984 bundled source head `d0a9bb303eb424d46c91c8f093dc6eb9d66dd6d4`

So the defect is inherited lineage behavior, not a regression created by `070a2a44...`.

GSMA TS.43 models another-EAP-challenge handling as a loop. Android Service Entitlement tests additionally demonstrate three successive challenges followed by success on a fourth HTTP transaction.

## Minimal production correction

Commit:
`dc77dd6739430f0e305da122d53221ba00ec83e1`

Title:
`fix(constellation): honor full EAP-AKA attempt budget`

Follow-up diff relative to `070a2a44...`:
- production source: +9 / -1
- test file: +53 / -5
- files changed: exactly 2

Invariant:
- MAX_EAP_AKA_ATTEMPTS = 3
- at most 3 SIM-AKA calculations
- at most 4 actual HTTP transactions
- fourth response may carry final token
- fourth challenge stops before a fourth SIM authentication
- no fifth request is built/logged/executed

The existing response-body IOException mapping, deterministic response closure, cookie lifecycle and executed-request history semantics from the first commit remain intact.

## Pre-production correction evidence

Direct first-candidate boundary proof:
- run `46832948173`
- source commit `070a2a441c3235df482b40cb92ecfcb2446670f6`
- source tree `b837d692614af2ad440a32e48bba3cbde8e02c0b`
- artifact `15580113419`
- SHA-256 `4a5cf732cdbd57581aa564bdc8cbc9447f3fb36dc59c3a1b51af3f393e48f07a`

Reference-compatible proposal:
- run `46834577151`
- artifact `15582011869`
- focused original transport regressions plus new attempt-boundary cases passed before production branch update
- artifact manifest independently verified

Intermediate failed experiment attempts were harness or infrastructure failures (source-text replacement assertion, transient Robolectric/Maven fetch, HTTP 429, fixture compile typo). None supplied a candidate logic failure that contradicts the successful proof.

## Final exact-head qualification

Workflow:
`.github/workflows/the audit-final-candidate-qualification.yml`

Workflow commit:
`6199bb80c44029e4968d687cb875ee29e240fbd0`

Run:
`46835348116`

Qualify job:
`143302288574`

Upgrade job:
`143310872601`

Both jobs completed successfully with zero GitHub error annotations.

### Exact source identities

Baseline:
- commit `d66138ba5714a5b1d87646c83cff6a11f6261d1e`
- tree `8630ba8fa5113ad14f904e1eca7b8410e5d5358b`

Final:
- commit `dc77dd6739430f0e305da122d53221ba00ec83e1`
- tree `ae18fc33e2c9a9e8af3cffaf5249602a876bbde6`

### Candidate build

One candidate invocation executed:
- full `:play-services-constellation-core:testDebugUnitTest`
- `lintDebug`
- constellation `assembleDebug`
- constellation `assembleRelease`
- `:play-services-core:assembleVtmUserDebug`
- `:play-services-core:assembleVtmUserRelease`
- `--no-build-cache --rerun-tasks --no-configuration-cache`

Result:
- BUILD SUCCESSFUL in 12m 54s
- 5609 actionable tasks
- 5609 executed
- tests: 142
- failures: 0
- errors: 0
- skipped: 0

Same-run baseline package build:
- BUILD SUCCESSFUL in 4m 28s
- 5402 actionable tasks
- 5402 executed

## Final retained artifacts

Package artifact:
- ID `15583446674`
- name `the audit-final-candidate-packaging`
- size 392971986 bytes
- SHA-256 `d3fee78c13d7e5d18230b345f94683e3a68c0cede9bc6291e73a2c134c0ee7e7`
- expires 2027-03-02T07:45:58Z

Runtime artifact:
- ID `15582513390`
- name `the audit-final-candidate-runtime`
- size 98106 bytes
- SHA-256 `9e3d328ccd1dc2a478e0a6f7223d6778eace571156675cde7465b13e2f652c3c`
- same expiry window

The upgrade job independently re-downloaded the 392971986-byte package artifact, matched GitHub's outer SHA-256 exactly, and successfully verified its complete SHA256SUMS manifest before runtime.

Compact retained-evidence audit:
- workflow commit `ce2b230e763c1186ddd3cf307e4d0aa9fca35dce`
- run `46838877958`
- job `143314058222`
- artifact `15582094354`
- size 15310 bytes
- SHA-256 `ae0fd6fe02ba765131dc489b09c28a38d00ada03de015dd0358a4c9b22c8b780`

Compact report:
- workflow commit `50ccdc47f648efb5399eec246267865a2207fefc`
- run `46839390649`
- job `143315818695`
- verified audit SHA256SUMS before printing summaries

## Final binary isolation

Debug APK:
- baseline entries 2359
- final entries 2359
- common 2359
- byte-identical 2355
- added 0
- removed 0
- changed only:
  - META-INF/CERT.RSA
  - META-INF/CERT.SF
  - META-INF/MANIFEST.MF
  - classes5.dex

Release APK:
- baseline entries 2357
- final entries 2357
- common 2357
- byte-identical 2353
- added 0
- removed 0
- changed only:
  - META-INF/version-control-info.textproto
  - assets/dexopt/baseline.prof
  - assets/dexopt/baseline.profm
  - classes5.dex

Debug and release AAR:
- 14 entries each side
- 13 byte-identical
- only classes.jar changed
- no added/removed AAR entries

Final same-run package identities:

Baseline debug APK:
- 107721023 bytes
- SHA-256 `693de8efed16b69f24a462ecc83c09661c7e18f119e45bcf1f39c2ed463d3236`

Final debug APK:
- 107722913 bytes
- SHA-256 `093a943999665c04f489ef97adfe01d2edfbc4f32fdb06d64dcc1d7a6689cf35`
- delta +1890 bytes (~0.00175%)

Baseline release APK:
- 94944436 bytes
- SHA-256 `852321c849c5232aa9dcfbc1cf36d733cb3fc2c9bfbdde85fdc04f2ba14f1b7b`

Final release APK:
- 94945432 bytes
- SHA-256 `957f4c064b524f916cd0ddf7446a5ee79f04d2c54427409c94e8445a106e44f2`
- delta +996 bytes (~0.00105%)

Final debug AAR:
- 1274828 bytes
- SHA-256 `ab8c4981268a873df87c6336f621ee8abea8c29a9b5c62fcf9703da5a9ba1900`

Final release AAR:
- 1220157 bytes
- SHA-256 `f190c8c3cbf69ef21587cef7fcbb3ef1e0eed22e6970b1848b82103e1dca7cfd`

## JVM compatibility

classes.jar archive inventory:
- baseline 573 entries
- final 574 entries
- common 572
- identical 570

Changed retained classes:
- Ts43ApiException.class
- Ts43VerifierKt.class

Added:
- Ts43CookieJar.class
- Ts43CookieJar$1.class

Removed:
- Ts43VerifierKt$newTs43HttpClient$1.class

The second commit introduces no additional runtime class.

Independent javap public declaration comparison:
- Ts43VerifierKt public diff: 0 bytes
- Ts43ApiException public diff: 0 bytes

The pre-existing strict caveat remains: whole-JAR identity is false if compiler-generated/internal implementation class binary names are treated as API. However upstream master does not contain this Constellation core module and no official Maven Central `org.microg.gms:play-services-constellation-core` artifact was found during the audit, so no official released downstream binary regression has been demonstrated.

## Package identity, permissions and signing

Debug permission diff:
0 bytes

Release permission diff:
0 bytes

Debug signer comparison:
0-byte diff.

Both same-run debug APKs verify:
- v1 signing true
- v2 signing true
- signer certificate SHA-256 `ab00e7322efe1ad5fa9bab75d17aacd1cb34b1854bba217903c0dbcdd16e0323`

Both clean-checkout release APKs remain unsigned (apksigner exit 1), consistent with tracked project configuration. Distribution signing remains external.

## Final offline in-place upgrade

Environment:
- synthetic Android 14 / API 34
- AOSP x86_64
- KVM-backed
- airplane mode enabled
- Wi-Fi/data disabled
- no IPv4/IPv6 default route
- outbound ping blocked

Sequence:
1. install same-run baseline debug APK
2. create private app-data marker
3. start MainSettingsActivity and observe UI process
4. force stop
5. install final debug APK with `adb install -r`
6. verify private marker survives
7. start final MainSettingsActivity and observe UI process
8. assert no fatal/ANR marker
9. assert offline routes remain absent
10. force stop and uninstall

Continuity evidence:
- firstInstallTime unchanged
- ceDataInode unchanged: 319554
- dataDir unchanged: /data/user/0/org.microg.gms
- package signature token unchanged
- baseline marker `the audit-final-baseline-marker`
- candidate marker after upgrade exact same value
- candidate fatal marker bytes 0

This is strong representative same-signer update continuity evidence, not live carrier functionality.

## Flavor-risk decision

Application variants are 3 map flavors × 3 target flavors × 2 build types = 18.

Constellation core is an unconditional dependency outside application flavor blocks. The module defines no matching application flavor implementation. Repository tree inspection found no TS.43 flavor-specific source override; only the Huawei target manifest differed under the relevant application flavor source-set names.

Therefore the 16 unbuilt combinations remain a coverage limitation, not a demonstrated TS.43 candidate risk. Mechanical 18-variant packaging remains rejected as low marginal value.

Counterexample: an unrelated flavor-specific resource/manifest problem could exist and is not ruled out.

## Lineage portability

#3976 includes an earlier ODSA/EAP response-closing fix before the two final candidate commits.

#3784 and #3984 bundled source use older transport code that also lacks that earlier lifecycle fix.

Therefore:
- the EAP attempt-boundary defect is inherited across all three lineages;
- the final behavioral invariant is portable;
- `dc77dd67...` is not necessarily a blind cherry-pick onto #3784/#3984 because older method signatures and missing response-lifecycle work require adaptation.

## Acceptance matrix

Verified for final candidate:
- immutable final commit/tree provenance
- two-commit ancestry from audited integration baseline
- same two-file production scope
- inherited EAP attempt-boundary defect proof
- reference-compatible attempt correction
- 142 final-head module tests
- 0 final-head test failures/errors/skips
- final-head lintDebug
- final-head debug/release library assembly
- final-head VtmUserDebug/VtmUserRelease package assembly
- no-build-cache / rerun-tasks / no-configuration-cache final build
- same-run baseline package comparison
- debug/release APK content isolation
- debug/release AAR content isolation
- stable supported public JVM declarations
- identical debug signing certificate
- identical debug/release permission outputs
- isolated Android 14 lifecycle
- genuine baseline→final in-place update with private-data continuity
- independent retained-evidence audit

Known strict limitation:
- generated/internal implementation class inventory differs from the audited integration baseline.

Not established:
- live carrier TS.43 behavior
- SIM/physical-device behavior
- privileged/system-app behavior
- release-distribution signing
- complete 18-variant certification
- upstream maintainer acceptance
- publication approval

## Publication boundary

No PR, draft PR, upstream comment, upstream contact, external integration review, release publication, force push or history rewrite occurred.

No real subscriber credential, carrier authentication or production verification endpoint was used.

User publication approval remains absent.

## Engineering decision

Preserve final production head `dc77dd6739430f0e305da122d53221ba00ec83e1`.

The previous freeze at `070a2a44...` was correctly broken only after a concrete inherited interoperability defect was proved and a minimal correction passed focused qualification. The final exact head then passed full module, lint, representative package, binary, signing and isolated in-place-upgrade qualification.

Further work should now favor review clarity and upstream integration strategy over additional repetitive testing.
