# the audit — engineering evidence memo for TS.43 transport-state hardening

Status: qualification-only review material. Not published upstream. No PR authorization.

## Candidate under review

Repository: aprashnasuraj2-dev/GmsCore  
Branch: fix/ts43-transport-state  
Commit: 070a2a441c3235df482b40cb92ecfcb2446670f6  
Tree: b837d692614af2ad440a32e48bba3cbde8e02c0b  
Parent / audited integration baseline: d66138ba5714a5b1d87646c83cff6a11f6261d1e

Production scope remains exactly two files:
- play-services-constellation/core/src/main/kotlin/org/microg/gms/constellation/core/verification/Ts43Verifier.kt
- play-services-constellation/core/src/test/kotlin/org/microg/gms/constellation/core/verification/Ts43TransportStateTest.kt

## Defects addressed

### 1. EAP response lifecycle and body-read failure mapping

The audited #3976 baseline already closes each EAP response with response.use, but it still performs:
- execute() inside the IOException catch,
- response.use/body.string() after that catch.

Consequently, an IOException thrown while consuming the response body is outside the TS.43 network-error mapping and can escape the intended Ts43ApiException(errorCode 30) path. Response closure itself was already present in this baseline because response.use surrounds the body-processing path.

The candidate moves execute().use { response -> } inside the IOException-mapped try block, so execute and response-body consumption share the same network-failure mapping while preserving deterministic response closure.

### 2. HTTP history records requests that were never executed

The inherited loop initially records GET before entering the loop and records each next POST immediately after constructing it. After the third response, the code constructs and records a fourth request even though the loop ends without executing it.

The candidate records currentRequest method + URL immediately before each execute call. The history therefore represents actual attempts only.

### 3. Cookie expiry/deletion state is retained

The inherited anonymous CookieJar replaces same-name/domain/path entries but does not purge expired cookies and stores deletion cookies. Cookie.matches(url) provides host/path/secure matching, not this store's expiry lifecycle.

The candidate introduces an invocation-local Ts43CookieJar with an injectable clock:
- expired entries are removed before save/load;
- same identity is replaced;
- already-expired/deletion cookies evict the prior identity and are not stored;
- secure/path/host matching remains delegated to Cookie.matches.

verify() creates a fresh newTs43HttpClient() on every invocation, so this store is invocation-local rather than a new shared cross-request mutable singleton.

## Focused regressions

Ts43TransportStateTest blob:
23cea5a627f4c9e3c4a684d1009b3a363032cabc

11 focused tests:
1. sessionCookieRemainsAvailable
2. persistentCookieRemainsAvailableBeforeExpiry
3. alreadyExpiredCookieIsNotStored
4. deletionHeaderEvictsExistingCookie
5. expiresAtDeadline
6. expiredEntryIsEvictedPermanently
7. deletionPreservesOtherCookiePaths
8. liveReplacementPreservesCookieIdentitySemantics
9. securePathAndHostConstraintsRemainEnforced
10. eapBodyReadIOExceptionIsMappedToTs43NetworkError
11. exhaustedEapRoundsDoNotRecordAnUnexecutedFourthRequest

Historical qualification additionally established 141 passing module tests, zero candidate failures, no new lint diagnostics, debug/release library assembly, and a cache-independent rerun of 1452 actionable tasks.

## Real package and runtime evidence

Representative VtmUserDebug and VtmUserRelease packages were assembled from exact baseline/candidate commits.

Debug APK delta:
- baseline 107721025 bytes
- candidate 107722118 bytes
- +1093 bytes (~0.0010%)
- 2355 / 2359 common APK entries byte-identical
- only classes5.dex plus three signature-manifest entries changed

Release APK delta:
- baseline 94944436 bytes
- candidate 94945464 bytes
- +1028 bytes (~0.00108%)
- 2353 / 2357 common entries byte-identical
- only classes5.dex, source-revision metadata and ART baseline-profile files changed

Manifest, ordinary resources, native libraries and the other five DEX files are byte-identical in the selected variants.

The exact retained VtmUserDebug baseline and candidate APKs were installed and started successfully on an authorized synthetic Android 14/API 34 x86_64 AOSP emulator with explicit IPv4/IPv6 network isolation. Both MainSettingsActivity launches returned Status: ok, both org.microg.gms:ui processes were observed, no package fatal/ANR markers were present, and both uninstalls succeeded. No SIM, subscriber credential, carrier authentication or live TS.43 endpoint was used.

## JVM compatibility boundary

Baseline classes.jar:
406c49b0de6bf539a828c4399cd8f5b919693337e70aa5474afecd9fa5656beb

Candidate classes.jar:
c2c03b48a5c4fc80f64ee744b04334ffce0ae5c5889dfb0bc6c1b491328e76d2

- baseline classes: 572
- candidate classes: 573
- common class names: 571
- 569 common class/archive entries byte-identical
- retained public/protected surfaces for Ts43VerifierKt and Ts43ApiException are unchanged
- supported Ts43VerifierKt.verify JVM descriptor is unchanged

Removed implementation binary:
Ts43VerifierKt$newTs43HttpClient$1

Added implementation binaries:
Ts43CookieJar
Ts43CookieJar$1

The removed compiler-generated class is JVM-public but has a package-private constructor. Only Ts43VerifierKt in the baseline library references its name. Ts43CookieJar is Kotlin internal but JVM-public.

Therefore supported retained API compatibility is established by measured evidence, but strict whole-JAR ABI identity must not be claimed. Counterexample: a downstream binary deliberately linked to the generated anonymous-class binary name could fail.

## Lineage portability

The same inherited transport-state problems are present across the active RCS contribution lineages.

### microG PR #3784 lineage

PR head:
ec206605ab97ada8369dade98ce822880f716033

Ts43Verifier.kt blob:
e9b309d7d1a207911ab7e73b5cf57360c119bce2

Observed:
- EAP execute separated from body read;
- EAP response not scoped with use;
- next POST history appended before execution;
- anonymous cookie store has no expiry/deletion lifecycle;
- older EapAkaService call signature uses performSimAkaAuth(packet, imsi, mccMnc).

This older lineage also lacks the later #3976 ODSA response-lifecycle correction.

### microG PR #3976 audited baseline

Head:
d66138ba5714a5b1d87646c83cff6a11f6261d1e

Ts43Verifier.kt blob:
2d562bbc117633be9f20ef10f28aa6696966e88b

Observed:
- outer ODSA response lifecycle already repaired;
- EAP responses are already closed with response.use;
- EAP response-body IOException is still outside the execute IOException-mapping scope;
- next POST history still pre-recorded;
- cookie store still lacks expiry/deletion lifecycle;
- newer EapAkaService call signature uses performSimAkaAuth(packet, eapId).

The earlier response-lifecycle source contribution is commit:
7cf292b681648412e66839e8816129bf88e17512

It was merged into the integration line by:
2b3dda4e71318ffa6d201fca4d5d28b0c849db9a

The current candidate is therefore a second-layer transport-state correction on top of that earlier lifecycle work.

### microG PR #3984 bundle lineage

PR head:
d0a9bb303eb424d46c91c8f093dc6eb9d66dd6d4

Bundled format-patch blob:
c567ca1ca0f982db76d4be501e093705f591d6b6

The bundled Ts43Verifier reproduces the #3784-style transport code:
- outer ODSA response is not scoped with use;
- EAP body read is outside the execute IOException catch;
- EAP response is not scoped;
- POST history is appended during next-request construction;
- cookie store does not enforce expiry/deletion lifecycle;
- older EAP-AKA method signature is used.

Therefore 070a2a44 is portable at the invariant/behavior level but is not a blind cherry-pick onto #3784/#3984. A complete older-lineage port needs both the earlier ODSA response-lifecycle correction and the current EAP/history/cookie correction, adapted to the older EAP-AKA signature.

## Application flavor-risk assessment

play-services-core defines:
- maps dimension: hms, mapbox, vtm
- target dimension: default, huawei, user
- build types: debug, release

This yields 18 variants.

play-services-constellation-core is an unconditional implementation dependency in play-services-core/build.gradle, outside all flavor blocks.

The Constellation core module itself defines no matching application product flavors.

Repository tree inspection found only one application flavor-specific source file under default/huawei/user/hms/mapbox/vtm:
play-services-core/src/huawei/AndroidManifest.xml

That manifest changes Huawei-target settings metadata and does not override Constellation or TS.43 source.

The map flavors change runtime map-provider dependencies. The user flavor changes applicationId/label/package resource and falls back to default sources. Release minification is disabled.

Conclusion: the 16 unbuilt combinations remain a coverage limitation, but no candidate-specific flavor path has been identified that justifies mechanically packaging all of them. Representative VtmUserDebug + VtmUserRelease exercise the same unconditional Constellation implementation under both build types.

Counterexample: a flavor-specific manifest/resource merge problem unrelated to TS.43 could still exist in an unbuilt combination. The existing evidence should not be generalized to complete application-matrix certification.

## Release signing boundary

Clean-checkout release APKs are unsigned on both baseline and candidate.

Tracked project evidence shows:
- user.gradle and local.properties are gitignored;
- play-services-core conditionally applies user.gradle;
- tracked release buildType has no signingConfig;
- repository CI assembles/lints Debug and Release without a signing step.

Therefore release package generation is qualified, while distribution-signing compatibility requires external signing infrastructure and should not be simulated as if it proved production signing.

## Evidence disclosure

If publication is later authorized, explicitly disclose:
1. the candidate is a two-file correction on top of PR #3976's integration head;
2. it closes three concrete transport-state gaps: EAP response/body IOException handling, executed-request history accuracy, and cookie expiry/deletion lifecycle;
3. it preserves the supported verify JVM descriptor but changes compiler/internal implementation class inventory;
4. the same inherited defects exist in #3784/#3984, but older-lineage ports also need the earlier ODSA response-lifecycle correction and EAP-signature adaptation;
5. qualification includes module tests, real selected debug/release packaging, binary-diff isolation and an offline emulator lifecycle smoke;
6. no live carrier, SIM or end-to-end RCS acceptance is claimed.

No upstream action is authorized by this memo.


## the audit final correction and qualification update

The production series was intentionally advanced after concrete correctness evidence overturned the previous freeze assumption.

Final production series:
- integration baseline: `d66138ba5714a5b1d87646c83cff6a11f6261d1e`
- transport-state hardening: `070a2a441c3235df482b40cb92ecfcb2446670f6`
- EAP attempt-boundary correction: `dc77dd6739430f0e305da122d53221ba00ec83e1`
- final tree: `ae18fc33e2c9a9e8af3cffaf5249602a876bbde6`

The second commit is additive, has sole parent `070a2a44...`, and keeps the production contribution limited to the same two files. Relative to the audited integration baseline, the final branch is two commits ahead, zero behind.

### Newly demonstrated inherited EAP-AKA boundary defect

The inherited implementation in microG contribution lineages #3784, #3976 and the #3984 bundled patch uses `for (round in 1..3)`, counting total HTTP transactions rather than SIM-AKA challenge responses.

A synthetic qualification on the exact first candidate `070a2a44...` supplied three successive valid EAP challenge bodies followed by a token response that would be available on HTTP request #4. The exact candidate returned null after only three HTTP requests, proving that the fourth response was never requested.

This is not a regression introduced by the transport-state hardening. The same three-total-request loop was pinned in all three active contribution lineages.

External behavioral reference:
- GSMA TS.43 v13.0 Figure 2 models "Another EAP Challenge needed?" as a loop rather than specifying a three-HTTP-transaction ceiling.
- Android Service Entitlement's `EapAkaApiTest.queryEntitlementStatus_noAuthenticationToken_thirdChallenge` explicitly supplies three consecutive challenge responses and then a success response, verifying four HTTP requests.

The final correction preserves a hard anti-runaway bound while counting the meaningful resource: maximum three SIM-AKA computations, which may require initial GET + three POSTs = four HTTP executions. If request #4 is another challenge, microG stops before a fourth SIM authentication or unsent fifth HTTP request.

Pre-fix direct proof:
- run `46832948173`
- exact source `070a2a441c3235df482b40cb92ecfcb2446670f6`
- artifact `15580113419`
- artifact SHA-256 `4a5cf732cdbd57581aa564bdc8cbc9447f3fb36dc59c3a1b51af3f393e48f07a`

Reference-compatible proposal qualification:
- successful run `46834577151`
- artifact `15582011869`
- focused original transport regressions plus new boundary cases passed before production was modified.

### Final exact-head qualification

Final candidate `dc77dd6739430f0e305da122d53221ba00ec83e1` was qualified in run `46835348116`.

Candidate job:
- full Constellation debug unit suite: 142 tests, 0 failures, 0 errors, 0 skipped
- lintDebug
- constellation debug + release AAR assembly
- VtmUserDebug + VtmUserRelease application assembly
- `--no-build-cache --rerun-tasks --no-configuration-cache`
- BUILD SUCCESSFUL
- 5609 actionable tasks, 5609 executed

A same-run baseline package build completed 5402/5402 actionable tasks so APK/AAR and signer comparisons were not contaminated by cross-run signing differences.

Final package artifact:
- artifact `15583446674`
- 392971986 bytes
- SHA-256 `d3fee78c13d7e5d18230b345f94683e3a68c0cede9bc6291e73a2c134c0ee7e7`

Final runtime artifact:
- artifact `15582513390`
- 98106 bytes
- SHA-256 `9e3d328ccd1dc2a478e0a6f7223d6778eace571156675cde7465b13e2f652c3c`

Independent compact retained-evidence audit:
- run `46838877958`
- artifact `15582094354`
- 15310 bytes
- SHA-256 `ae0fd6fe02ba765131dc489b09c28a38d00ada03de015dd0358a4c9b22c8b780`

Compact report run `46839390649` verified the audit manifest and printed the retained results.

### Final package isolation

Debug APK baseline -> final:
- 2359 common entries; 2355 byte-identical
- zero added or removed
- changed only `classes5.dex` and three APK signing-manifest entries

Release APK baseline -> final:
- 2357 common entries; 2353 byte-identical
- zero added or removed
- changed only `classes5.dex`, source-revision metadata and two ART profile entries

Debug and release AAR:
- 14 entries each side
- 13 byte-identical
- only `classes.jar` changed

Public JVM declaration diffs for `Ts43VerifierKt` and `Ts43ApiException` are both zero bytes. Debug permission diff, release permission diff and debug signing-certificate diff are zero bytes.

The known generated/internal class inventory caveat from the first commit remains unchanged; the second commit adds no runtime class and no supported public declaration.

### Final in-place upgrade result

The final same-run baseline debug APK was installed in a synthetic offline Android 14/API 34 AOSP emulator. A private-data marker was created, then the exact final candidate was applied via `adb install -r`.

Observed:
- baseline install succeeded
- final replacement install succeeded
- `firstInstallTime` unchanged
- `ceDataInode` unchanged
- data directory unchanged
- package signature token unchanged
- debug signing certificate SHA-256 identical on both packages: `ab00e7322efe1ad5fa9bab75d17aacd1cb34b1854bba217903c0dbcdd16e0323`
- private marker survived replacement
- candidate MainSettingsActivity started successfully
- candidate UI process observed
- fatal/ANR marker bytes = 0
- IPv4/IPv6 default-route assertions remained satisfied
- uninstall succeeded

This demonstrates representative same-signer in-place upgrade continuity for the measured debug build. It does not establish live carrier/SIM behavior, privileged-system deployment, release-distribution signing, or complete 18-variant certification.

### Review framing after the audit

If publication is later authorized, the engineering story should present the contribution as a two-commit sequence:
1. harden TS.43 response-body IOException mapping, executed-request history and cookie expiry/deletion state;
2. correct an inherited EAP-AKA attempt-boundary off-by-one so three valid challenge responses can complete on HTTP request #4 without allowing a fourth SIM authentication or fifth unsent request.

No upstream publication or upstream contact is authorized by this memo.
