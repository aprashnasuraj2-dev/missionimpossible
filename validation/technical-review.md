# the validation cycle — Final TS.43 transport review, current-upstream integration, and preservation

Observation date: 2026-12-02

Status: engineering qualification complete for the current candidate scope. No upstream publication is authorized.

## 1. Executive conclusion

the validation cycle found one additional correctness defect in the previously final candidate and fixed it with a narrow, regression-backed production commit.

Current production branch:

- repository: `aprashnasuraj2-dev/GmsCore`
- branch: `fix/ts43-transport-state`
- final candidate: `fc410845122022d379665bdf0c963147c785f57a`
- final tree: `4556fd5554cb703edb17ec92eac7f8cff93e6f1b`
- parent: `dc77dd6739430f0e305da122d53221ba00ec83e1`
- audited Constellation integration baseline: `d66138ba5714a5b1d87646c83cff6a11f6261d1e`

The new commit is:

`fix(constellation): preserve EAP HTTP error status`

It corrects an error-contract bug in the EAP HTTP path: once a non-success HTTP response had been received, the implementation still attempted to read the response body before classifying the status. If that error-body read threw `IOException`, a known HTTP 4xx/5xx status was discarded and the result became connectivity failure `30/-1`.

A qualification-only reproducer proved the old behavior with a synthetic HTTP 503 whose body throws during read. A minimal temporary proposal changed only precedence: classify a known non-success response before touching its body. The existing transport, verifier-seam, and response-lifecycle regressions remained green.

The production fix was then committed atomically with its regression test.

Exact-final qualification for `fc410845` is green:
- module unit tests/lint/debug/release assembly: success;
- representative VtmUser debug/release packages: success;
- selected binary/package comparison: success;
- offline Android 14 baseline -> candidate in-place upgrade: success;
- compact retained-evidence audit: success;
- current-upstream Constellation integration smoke: success after resolving one pre-existing syntactic GCM conflict.

No additional production source change is justified by the current evidence.

## 2. Why the HTTP-status correction is a real defect

Prior EAP ordering effectively did:

1. receive `Response`;
2. consume `response.body.string()`;
3. record `RESP <status>`;
4. check `response.isSuccessful`;
5. map any `IOException` across execute/body read to connectivity error 30 with status -1.

This is wrong for a received non-success HTTP response when consuming its error body fails.

The protocol model itself distinguishes:
- 30: connectivity failure;
- 31: HTTP failure status;
- 32: malformed response.

The TS.43 error protobuf carries only:
- `error_code`;
- `http_status`;
- `request_type`.

It has no field in which this implementation returns an HTTP error body. Therefore consuming a 503 body before classifying the known 503 has no representable output benefit, while it can destroy the status information that the response model explicitly supports.

The final ordering is:

1. receive `Response`;
2. if non-success:
   - record `RESP <status>`;
   - throw TS.43 HTTP error 31 with the actual status;
   - do not consume the error body;
3. if success:
   - consume body under the existing IOException mapping;
   - record successful response history;
   - continue token/challenge processing.

This is also consistent with the ODSA path in the same verifier, which already classifies non-success status before consuming a successful body.

Android's Service Entitlement exception contract independently describes error 30 as failure to connect to the entitlement server and error 31 as an HTTP failure response, e.g. 4xx/5xx, carrying the HTTP status.

Reference:
https://android.googlesource.com/platform/prebuilts/fullsdk/sources/+/88c7ff1cd72d6305ec59f97aadc2198cc2dc3592/android-34/com/android/libraries/entitlement/ServiceEntitlementException.java

### Counterexample deliberately not folded into this fix

A successful HTTP 200 whose body later throws `IOException` still maps through the existing connectivity path in this candidate.

There is external Android reference behavior that can classify some received-response failures differently, but the validation cycle did not establish that microG's intended successful-body-read contract should change.

Therefore the final fix is intentionally limited to the case where the HTTP failure status is already known.

## 3. Qualification-only reproducer

Workflow:

`.github/workflows/the validation cycle-http-status-body-io.yml`

Qualification commit:

`5077726b9e057ecd378636c14ead048f6ec262af`

Run:

`46841805668`

Artifact:

- ID: `15585189117`
- name: `the validation cycle-http-status-body-io-precedence`
- bytes: 391525
- SHA-256: `7012c36a24561a8361b1a504d1e17ab673cd647831be330e49e98d69a898b78f`

The experiment established both sides of the contract:

### Exact dc77 behavior

Synthetic 503 + body read IOException:
- exception type: Ts43ApiException;
- error code: 30;
- HTTP status: -1;
- body was read;
- one request-history entry;
- no RESP history entry.

### Qualification-only minimal proposal

Same synthetic 503:
- error code: 31;
- HTTP status: 503;
- error body not read;
- one request-history entry;
- one RESP 503 history entry.

Focused regression suites passed.

## 4. Production change

Final production commit:

`fc410845122022d379665bdf0c963147c785f57a`

Tree:

`4556fd5554cb703edb17ec92eac7f8cff93e6f1b`

Parent:

`dc77dd6739430f0e305da122d53221ba00ec83e1`

Files:
- `Ts43Verifier.kt`
- `Ts43TransportStateTest.kt`

The added regression:
`nonSuccessEapStatusIsPreservedWhenErrorBodyWouldFailToRead`

asserts:
- code 31;
- status 503;
- error body reads = 0;
- one attempted request;
- one recorded RESP 503.

The production branch is intentionally left as three sequential engineering commits because each later commit fixes a defect discovered after qualification of the prior state. Do not rewrite production history for presentation.

## 5. Exact-current qualification

Workflow:

`the validation cycle final TS.43 candidate qualification`

Run:

`46842805304`

Conclusion:

**SUCCESS**

Exact source:
- commit: `fc410845122022d379665bdf0c963147c785f57a`
- tree: `4556fd5554cb703edb17ec92eac7f8cff93e6f1b`

Qualification job:
`143327413632` — success

Runtime upgrade job:
`143336600497` — success

The exact candidate passed:
- `:play-services-constellation-core:testDebugUnitTest`
- `:play-services-constellation-core:lintDebug`
- `:play-services-constellation-core:assembleDebug`
- `:play-services-constellation-core:assembleRelease`
- `:play-services-core:assembleVtmUserDebug`
- `:play-services-core:assembleVtmUserRelease`

with no build cache, rerun-tasks, and no configuration cache.

The audited baseline packages were rebuilt under the same workflow.

## 6. Exact-final artifacts

Packaging:
- artifact ID: `15587136222`
- name: `the validation cycle-final-candidate-packaging`
- bytes: 392969250
- SHA-256: `7b9c1f5bd0e0ab48a620dfd2ef11199e29e0ef83f1216601653a2d12be858575`
- expiry: 2027-03-02T08:36:11Z

Runtime:
- artifact ID: `15585802619`
- name: `the validation cycle-final-candidate-runtime`
- bytes: 97843
- SHA-256: `3eebee1fe0e3c34521c3cde70115d24cc37af3258e6d29e20bbbc05500f243ce`
- expiry: 2027-03-02T08:36:11Z

Compact final audit:
- run: `46846352604`
- artifact ID: `15587211337`
- name: `the validation cycle-final-evidence-audit`
- bytes: 14410
- SHA-256: `cd69a830db32719eb2e8155394d1da1ff1c6a64866cf7aea4bd7755caa913609`
- expiry: 2027-03-02T08:58:29Z

## 7. Exact-final unit/package/ABI audit

Test result:
- 143 tests;
- 0 failures;
- 0 errors;
- 0 skipped;
- 29 XML result files.

### APK debug

Baseline/candidate:
- 2359 entries each;
- 2355 byte-identical.

Changed entries only:
- `META-INF/CERT.RSA`
- `META-INF/CERT.SF`
- `META-INF/MANIFEST.MF`
- `classes5.dex`

No added or removed entries.

### APK release

Baseline/candidate:
- 2357 entries each;
- 2353 byte-identical.

Changed entries only:
- `META-INF/version-control-info.textproto`
- `assets/dexopt/baseline.prof`
- `assets/dexopt/baseline.profm`
- `classes5.dex`

No added or removed entries.

### Constellation AAR

Debug and release:
- 14 entries each;
- 13 identical;
- only `classes.jar` changed;
- no AAR entry addition/removal.

### classes.jar

Baseline:
573 entries

Candidate:
574 entries

Common:
572

Identical common:
570

Changed:
- `Ts43ApiException.class`
- `Ts43VerifierKt.class`

Added:
- `Ts43CookieJar.class`
- `Ts43CookieJar$1.class`

Removed:
- `Ts43VerifierKt$newTs43HttpClient$1.class`

Public `javap` diff bytes:
- `Ts43VerifierKt`: 0
- `Ts43ApiException`: 0

Permissions diff bytes:
- debug: 0
- release: 0

Debug signer diff bytes:
0

Representative release signing verification exit:
- baseline: 1
- candidate: 1

This is retained evidence that the representative release packages are not qualified as production distribution-signed packages.

### Package sizes

Baseline debug APK:
107721024 bytes

Candidate debug APK:
107722151 bytes

Delta:
+1127 bytes (~0.001%)

Baseline release APK:
94944436 bytes

Candidate release APK:
94945464 bytes

Delta:
+1028 bytes (~0.001%)

Baseline debug AAR:
1273270 bytes

Candidate debug AAR:
1274813 bytes

Delta:
+1543 bytes (~0.12%)

Baseline release AAR:
1218644 bytes

Candidate release AAR:
1220170 bytes

Delta:
+1526 bytes (~0.13%)

The final HTTP-status fix did not create an additional class-inventory compatibility change beyond the already documented transport implementation refactor.

## 8. In-repository implementation consumer search

The earlier GitHub indexed search was unreliable because it returned `incomplete_results=true`.

the validation cycle replaced it with an exact checked-out-tree search over 5565 tracked files using `git grep -a`.

Authoritative result:
- `Ts43VerifierKt$newTs43HttpClient$1`: 0 tracked references
- `Ts43CookieJar`: 11 references
- `newTs43HttpClient`: 2 references
- `buildOdsaRequestPayload`: 4 references

The remaining matches are expected implementation/test uses.

Conclusion:
**there is no tracked-source consumer of the removed generated anonymous class in the exact audited repository tree.**

Counterexample remains:
an external previously compiled binary can theoretically refer to the generated JVM name.

Therefore the correct maintainer language remains:
- supported source/API surface preserved;
- strict arbitrary whole-JAR linkage to compiler-generated implementation classes is not guaranteed.

## 9. Exact-current offline runtime evidence

The runtime job re-downloaded the exact packaging artifact and verified its artifact digest before installation.

Android environment:
- AOSP emulator;
- Android 14 / API 34;
- airplane mode on;
- no default IPv4 route;
- no default IPv6 route.

Sequence:
1. install audited baseline debug APK;
2. create app-private marker;
3. launch baseline MainSettingsActivity;
4. install exact current candidate via `adb install -r`;
5. verify marker survived;
6. launch candidate MainSettingsActivity;
7. verify UI process;
8. inspect logcat for package FATAL/ANR markers;
9. recheck network isolation;
10. uninstall.

Audit confirms:
- same firstInstallTime across upgrade;
- same ceDataInode `319528`;
- same dataDir `/data/user/0/org.microg.gms`;
- same signature identity in dumpsys;
- marker before/after: `the validation cycle-final-baseline-marker`;
- candidate fatal-marker bytes: 0.

This is a representative offline lifecycle and package-replacement result.

It does not prove TS.43 carrier behavior.

## 10. Current upstream integration

Observed upstream master:
`5e45583986b1902590b5e385bcce76014e1ebd0c`

Dependency PR:
`microg/GmsCore#3976`

Owner:
`TotyLabs`

PR head:
`d66138ba5714a5b1d87646c83cff6a11f6261d1e`

Original PR base:
`a03b082db8a07b4ec5342b4cdcb112c0ba1a6b2d`

At observation:
- PR open;
- mergeable state dirty;
- current lineage comparison indicated substantial drift.

### Reliable conflict map

Authoritative workflow:
`the validation cycle upstream integration conflict map v2`

Run:
`46843599754`

Artifact:
`15585602638`

Result:
- PR #3976 vs current master: one conflict;
- full final TS.43 lineage vs current master: one conflict;
- conflict-set delta: 0;
- TS.43 conflict count: 0.

Only conflict:
`play-services-core/src/main/kotlin/org/microg/gms/gcm/PushRegisterService.kt`

Source inspection shows both sides independently added `RegisterRequest.delete(true)` to unregister; they differ only in formatting.

Therefore the current merge conflict is not caused by the TS.43 transport work.

### Refreshed integration qualification

Authoritative workflow:
`the validation cycle refreshed-upstream TS.43 integration smoke v2`

Run:
`46843878103`

Conclusion:
**SUCCESS**

Artifact:
- ID: `15586340522`
- bytes: 19049
- SHA-256: `d9fc147b6d87909b606bffea892af33db07f9e789a345735a271f7dabf5ce6ac`

The simulation:
- started at current upstream master;
- merged the full final transport lineage;
- observed exactly the expected GCM conflict;
- resolved it using current-master formatting that already contains `.delete(true)`;
- had no remaining conflict;
- passed Constellation:
  - unit tests;
  - lintDebug;
  - assembleDebug;
  - assembleRelease.

This substantially lowers measured integration risk.

It is not upstream acceptance and it is not a substitute for TotyLabs/microG branch management.

## 11. PR #3976 review-state observation

Read-only review/discussion inspection found:
- no formal review integration reviews;
- no inline review threads.

A third-party tester reported RCS operation on a OnePlus 12/Android 17 setup and also reported that Google Messages disabled TS.43 because it expected minimum GMS version `254500000` while the tested build exposed `252432035`.

That is a useful hands-on report, not a verified requirement for this candidate.

Current upstream, PR head, and final branch all still define:
`gmsVersion = "25.24.32"`

the validation cycle did not change that value.

Do not bump GMS version as part of this TS.43 transport contribution without independent evidence that the client gate is current, broadly applicable, and intended to be met.

This is an important component-vs-system distinction:
a correct TS.43 transport implementation can still be unreachable if a client elects not to invoke it due to its own version gate.

## 12. Durable artifact preservation

Connected Google Drive owner-controlled folder:

`GmsCore TS43 Evidence - the validation cycle`

Folder ID:
`1Nkbpn8Kakj173-SVeNZBHO7vi5JkeaeK`

Current-final subfolder:

`fc410845 current final candidate`

Folder ID:
`1tmLlPJTH6vicuuhCqh394TnCVrAxnB0-`

Because the Drive connector handoff has a 100 MiB per-file ceiling, the 392969250-byte current packaging Actions ZIP was preserved byte-for-byte as five raw chunks, each placed inside its own uncompressed artifact wrapper, plus a reassembly/checksum manifest.

The source Actions ZIP was verified against:
`7b9c1f5bd0e0ab48a620dfd2ef11199e29e0ef83f1216601653a2d12be858575`

before splitting.

Current-final Drive records:
- package part 00: `1kYFFgN2lyAD7nNMDiNGImfm3b7KEQEpA`
- package part 01: `1KHi8fIHSXSaje2RY5xQinCNxopx3ewqv`
- package part 02: `1oZhfPEa25djJG_iepfz9pxzqM6Si4T5Q`
- package part 03: `12j_LElqXeNm_eDa3b2BOOBbS3jx0nVeR`
- package part 04: `1FBeXRPQhcxa-8mBOYsi4m8cpfKiLxxXG`
- package reassembly manifest: `1hkQZ80ZW4UHJ_APSl_UuQdIl7ulj-K3a`
- runtime ZIP: `1TC_VbeOE4nn92GG-HFDI0FMpwcGhnZDB`
- compact final audit ZIP: `1n_e_mfhYMR1gyTzMXREEwvmVBulp6kBW`

The prior dc77 evidence was also preserved and explicitly renamed with a `dc77dd67-the validation cycle-` prefix so it cannot be mistaken for current-final evidence.

## 13. Superseded qualification harnesses

Two the validation cycle qualification workflows are explicitly non-authoritative:

### Conflict map v1

Run:
`46843456432`

Problem:
the harness could show zero unmerged paths even if no merge state was established.

Superseded by conflict map v2.

### Refreshed-upstream integration v1

Run:
`46843764232`

Problem:
after resolving the actual merge conflict, the harness made a whole-104-commit-lineage `git diff --check` a fatal gate. This can fail due unrelated pre-existing whitespace.

Superseded by integration v2, which records that diagnostic without making it a TS.43 acceptance gate.

Do not cite v1 results as authoritative.

## 14. API/ABI conclusion

The strongest precise statement is:

> The supported Kotlin/Java source and measured public JVM surfaces are unchanged by the transport hardening. The implementation-class inventory changed because an anonymous CookieJar was replaced by a named Kotlin-internal implementation. No tracked-source consumer of the removed generated class exists in the audited tree, but an externally compiled binary deliberately coupled to that generated JVM name remains a theoretical strict-linkage counterexample.

Do not say:
- "binary identical";
- "no binary can break";
- "Kotlin internal means JVM invisible".

Do not overstate the theoretical counterexample into an intended public API break.

## 15. Remaining source/design concerns not bundled into this contribution

### HTTP history privacy

`httpHistory` stores full URLs.

Depending on phase, URLs can contain:
- tokens;
- IMSI;
- EAP_ID;
- terminal identifiers.

This predates this transport hardening.

Changing redaction policy can alter diagnostics and should be a separate maintainer decision.

### Domain cookies across sibling hosts

The custom store is keyed by exact response host, even though `Cookie.matches` can model Domain cookies.

Current TS.43 sequence uses the entitlement host and redirects remain disabled.

No current-path failure is demonstrated.

### Successful-body IOException semantics

A 200 response whose body read throws remains mapped through connectivity error handling.

the validation cycle deliberately did not widen the fix because the intended microG contract for that case has not been established.

### XML hardening

The XML token fallback does not explicitly disable every unused XML feature.

No Android exploit was demonstrated.

Treat as separate defensive hardening, not a confirmed TS.43 vulnerability.

## 16. Evidence hierarchy after the validation cycle

| Level | Status |
|---|---|
| 1 — source reasoning | COMPLETE for reviewed transport scope |
| 2 — targeted regressions | COMPLETE for cookie lifecycle, EAP attempt boundary, body IO mapping, known non-success status preservation |
| 3 — exact module qualification | COMPLETE for fc410845 |
| 4 — selected binary/package qualification | COMPLETE for exact fc410845 representative debug/release APK/AAR evidence; strict generated-class caveat retained |
| 5 — isolated emulator runtime | COMPLETE for one offline Android 14/API 34 in-place-upgrade lifecycle |
| 5.5 — current-upstream Constellation integration simulation | COMPLETE for current master + #3976 lineage + final transport, after one semantic-no-op conflict resolution |
| 6 — physical-device/system integration | NOT COMPLETE |
| 7 — real SIM/live carrier TS.43 | NOT COMPLETE and intentionally not exercised |
| 8 — distribution signing | NOT COMPLETE |
| 9 — upstream maintainer acceptance | NOT COMPLETE |

Do not promote Level 5.5 into Level 6/7/9.

## 17. Unpublished future PR narrative

### Problem

TS.43 EAP HTTP state handling had four coupled problems:
1. response-body IO failures were outside or inconsistent with intended error mapping;
2. request history could describe a POST before it was actually executed;
3. custom CookieJar state retained expired/deletion cookies;
4. a raw three-request boundary incorrectly prevented a legitimate third AKA response from receiving its terminal fourth HTTP response;
5. a received non-success HTTP status could be lost if consuming the error body threw IOException.

### Root cause

The implementation mixed:
- network request state;
- AKA attempt state;
- response-consumption state;
- cookie backing-store lifecycle.

### Final fix

- scope execute/body lifetime with deterministic response close;
- record each request immediately before execution;
- expire/evict custom cookie state correctly;
- count AKA responses separately from HTTP exchanges;
- allow three AKA responses with a possible fourth HTTP exchange;
- preserve an already-known non-success HTTP status before consuming any error body.

### Preserved invariants

- redirects remain disabled;
- no authentication bypass;
- no new credential source;
- no signature bypass;
- no live subscriber data;
- client/cookie state remains invocation-local;
- success-response body IO behavior is not broadened by the final HTTP-status fix.

### Regression evidence

143 exact-final tests pass with zero failures/errors/skips.

Dedicated transport-state regressions cover:
- session/persistent cookie behavior;
- expiry/deletion/replacement;
- host/path/Secure matching;
- 200 body-read IOException mapping;
- 503 status preservation even when its body would throw;
- third challenge completing on fourth request;
- exhaustion without a fifth request/fourth AKA computation.

### Compatibility evidence

Public `javap` diff is empty for the measured verifier/error classes.

Debug/release permissions are unchanged.

Representative debug signer is unchanged.

No tracked-source consumer of the removed generated anonymous implementation class exists.

### Runtime evidence

Exact baseline-to-final in-place replacement succeeds offline on Android 14 AOSP and preserves app data/signature identity for the selected package.

### Integration dependency

The transport work depends on #3976. Current upstream integration has one pre-existing syntactic GCM conflict unrelated to TS.43; resolving it with current-master's semantically equivalent `.delete(true)` line permits the Constellation module qualification to pass.

### Explicitly unverified

- physical devices;
- OEM-specific behavior;
- client minimum-version policy;
- real SIM;
- carrier TS.43 backend;
- privileged/system package installation;
- distribution release signing;
- upstream acceptance.

## 18. Publication topology

Do not open the current fork branch directly against `microg/master`.

Reason:
current upstream master does not independently contain the Constellation lineage represented by #3976. A direct PR today would include the broad #3976 delta rather than only this TS.43 transport contribution.

Preferred future paths, only after explicit user approval:

A. Wait for #3976 to refresh/merge, then replay one clean transport-hardening change on the accepted lineage.

B. With appropriate coordination/authorization, offer the final transport delta to the #3976 lineage.

For reviewer clarity, the upstream presentation should represent the **final d661 -> fc410 behavior as one logical transport-hardening change**, not expose the known-defective intermediate 070/dc states as if they were independently desirable commits.

Production history should not be rewritten merely for this future presentation.

## 19. Work not to repeat

Unless inputs change:
- do not rerun the exact fc410 qualification;
- do not repeat the Android 14 in-place upgrade;
- do not rebuild the same representative APK/AAR pairs;
- do not repeat the exact-tree consumer search;
- do not re-prove the 070 EAP off-by-one;
- do not re-prove the 503/body-IO precedence bug;
- do not repeat conflict-map v1 or integration v1;
- do not re-download the 393 MB package merely to restate hashes;
- do not reopen generated-class ABI debate without new external-consumer evidence.

## 20. Highest-value next actions

1. Keep production frozen at `fc410845` unless new correctness evidence emerges.
2. Prepare a squash-ready d661 -> fc410 transport delta as qualification material only; do not rewrite production.
3. If a safe physical-device opportunity becomes available later, test package/lifecycle compatibility first; live carrier TS.43 remains separately permissioned and sensitive.
4. Recheck #3976/current-master state immediately before any future publication work.
5. Treat the reported Google Messages minimum-version gate as a system-integration hypothesis requiring independent verification, not as justification for a version bump.
6. If maintainers want a separate follow-up, consider HTTP-history redaction/privacy and custom Domain-cookie storage independently from this patch.

## 21. Publication restrictions

Without explicit user authorization, do not:
- open an upstream PR;
- open a draft PR;
- comment on #3976;
- contact TotyLabs or microG maintainers;
- publish a release;
- change third-party branches;
- force-push/rewrite production;
- weaken authentication;
- bypass Android signatures;
- use real subscriber credentials;
- exercise live carrier verification;
- interact with production carrier verification infrastructure.

## 22. Final the validation cycle conclusion

Current production candidate:

`fc410845122022d379665bdf0c963147c785f57a`

Current tree:

`4556fd5554cb703edb17ec92eac7f8cff93e6f1b`

the validation cycle uncovered a real error-contract defect after dc77 qualification, reproduced it, established the desired status-precedence contract, fixed it atomically with a regression, and requalified the changed production input end-to-end.

The exact current candidate now has:
- source-level justification;
- targeted regression evidence;
- 143-test module qualification;
- lint/debug/release module qualification;
- representative debug/release APK qualification;
- compact ABI/package evidence;
- isolated Android 14 in-place-upgrade evidence;
- current-upstream integration evidence;
- owner-controlled Drive preservation of exact packaging/runtime/audit evidence.

No further production change is justified by the current evidence.

The remaining gates are system/integration/operational gates rather than another local transport-code defect.


## 23. Squash-ready future review artifact

A qualification-only workflow generated one baseline-to-final patch:

`d66138ba5714a5b1d87646c83cff6a11f6261d1e -> fc410845122022d379665bdf0c963147c785f57a`

Patch file:

`ts43-transport-hardening-d661-to-fc410845.patch`

Patch SHA-256:

`ba11162a6f1a11efef6adbaa5f15261b7a2bb247fcda96316fe3cc990a49e915`

Stat:

`2 files changed, 492 insertions(+), 71 deletions(-)`

Workflow:

`the validation cycle squash-ready final transport patch`

Run:

`46846860779`

Artifact:

- ID: `15587800978`
- name: `the validation cycle-squash-ready-final-transport-patch`
- artifact ZIP SHA-256: `34d4b252b61ef9b64c22ff27f54cbd04ae7db0230f42bb77059ae5d5b9a4b5de`
- Drive ID: `1zUi2cr6a8m5PA_qWblcoIeG6GSfXgKpd`

Verification procedure:
1. checkout exact baseline `d66138b...`;
2. `git apply --check`;
3. apply the one patch;
4. stage the two transport files;
5. `git write-tree`;
6. compare reconstructed tree to final production tree;
7. run `git diff --cached --check`.

Result:

- expected tree: `4556fd5554cb703edb17ec92eac7f8cff93e6f1b`
- reconstructed tree: `4556fd5554cb703edb17ec92eac7f8cff93e6f1b`
- exact tree match: **yes**

This means the eventual reviewer-facing contribution can be presented as one logical final transport-hardening delta while leaving the existing production branch history unchanged.

It is qualification/review material only. It has not been applied to an upstream or third-party branch.

## Post-final overlap audit — competing integration lineage and history-semantics correction

This section records new evidence discovered after the original the validation cycle review was written. It does not change the qualified production candidate.

### Current exact state re-verified

- Production branch `fix/ts43-transport-state`: `fc410845122022d379665bdf0c963147c785f57a`
- Production tree: `4556fd5554cb703edb17ec92eac7f8cff93e6f1b`
- Upstream `microg/GmsCore` master: `5e45583986b1902590b5e385bcce76014e1ebd0c`
- PR #3976 remains open/unmerged at `d66138ba5714a5b1d87646c83cff6a11f6261d1e`
- No formal technical review/approval was observed for PR #3976.

### Newly relevant upstream PR #4013

PR #4013, `Integrate RCS phone verification services and opt-in permissions`, is an open competing/sibling integration lineage. Its exact head inspected here is:

`18a4c216b0b3178006727e16f8ac34e5ecc51aa4`

Its own README explicitly states that the Constellation/Asterism modules and protocol definitions were reused from PR #3976 at `d66138ba5714a5b1d87646c83cff6a11f6261d1e`, while unrelated DroidGuard changes were excluded.

Measured overlap:

- paths changed by both #3976 and #4013: 138
- byte-identical blobs among those 138 paths at the two PR heads: 117
- differing blobs among those shared paths: 21
- shared-path blob identity: 84.78%

Therefore #4013 is not an independent TS.43 implementation; it is a close derivative/sibling of the #3976 integration with additional policy/integration changes.

### Exact TS.43 verifier relationship

The #4013 `Ts43Verifier.kt` was compared directly against the #3976 d661 verifier.

Verified result:

- #4013 verifier = d661 verifier plus exactly one seven-line `SecurityException` catch.
- That catch returns the same `TS43_STATUS_RUNTIME_ERROR` response class that the following generic `RuntimeException` catch would already return, but emits a more specific ICC-auth/device-identifier log.
- #4013 does not contain `MAX_EAP_AKA_ATTEMPTS`.
- #4013 does not contain `Ts43TransportStateTest.kt`.
- `EapAkaService.kt`, `ServiceEntitlementExtension.kt`, and `Fips186Prf.kt` are byte-identical across d661, #4013, and fc410.
- The proto difference between d661 and #4013 is only an end-of-file newline in the inspected file.

The two old verifier blocks replaced by the d661 -> fc410 transport patch each occur exactly once in #4013, and the seven-line #4013-specific `SecurityException` block is outside the transport patch hunks. This is strong static evidence that the transport delta is source-compatible with #4013 while preserving its lineage-specific exception handling.

An executable qualification workflow was added at:

`.github/workflows/the validation cycle-pr4013-transport-compat.yml`

Qualification commit:

`84d777aa2be470472206b371d8ae328290b05134`

The workflow is designed to:
- pin #4013 and fc410 exact SHAs;
- generate the exact d661 -> fc410 two-file transport patch;
- run `git apply --check` on #4013;
- assert the #4013 SecurityException catch survives;
- assert the final transport test transplants byte-for-byte;
- run Constellation unit tests, lint, debug assembly and release assembly.

No Actions run was emitted for the connector-created push during this audit, so there is no execution artifact to claim. Static compatibility is verified; executed compatibility is not claimed.

### Global GMS-version difference must stay separate

#4013 changes the root `gmsVersion` from upstream's current `25.24.32` to `25.45.00`, citing the Google Messages TS.43 client-version gate reported on #3976.

This is a system-wide compatibility change, not a TS.43 transport-local change. `Constants.GMS_VERSION_CODE` is consumed outside Constellation in multiple protocol/request surfaces, including authentication, GCM configuration, location reporting, and IID-related flows.

#4013's own README explicitly says this global version change affects other GMS clients and needs broader device validation.

Therefore the fc410 transport contribution should not absorb the global version bump. The counterexample is important: a version bump may unlock the Messages TS.43 path while simultaneously causing unrelated clients to assume newer Google Play services capabilities that microG does not implement. That blast radius is much larger than the two-file transport fix.

### Current-upstream drift for #4013

#4013 was based on upstream `f686900c68aa84d1605b52304f6615f3593c6f50`.

Current upstream master `5e45583986b1902590b5e385bcce76014e1ebd0c` is 20 commits ahead of that base, touching 20 files. Only one of those 20 paths is also changed by #4013:

`play-services-core/src/main/kotlin/org/microg/gms/phenotype/PhenotypeService.kt`

GitHub mergeability was observed changing from an initial false result to a later recomputed `mergeable=true`, `mergeable_state=unstable`, `rebaseable=true` result. Treat that field as recomputed/cached state rather than stable evidence of a source conflict. This audit does not infer a conflict solely from path overlap.

### Correction: http_history does not have one uniform response-entry semantic

Earlier review language was too strong if read as saying every `RESP` entry means the response body was fully consumed.

Exact fc410 behavior is mixed:

- ODSA: `RESP <status>` is recorded immediately after receiving the response, before a successful body read.
- EAP non-success: fc410 records `RESP <status>` before touching the error body, then returns HTTP error 31 with the actual status.
- EAP success: `RESP <status>` is recorded only after the response body is read successfully.
- EAP 200 + body-read IOException: request entry exists, no `RESP` entry, error 30 / status -1.
- ODSA successful response + body-read IOException: the source has already recorded the response status before the body-read failure.

The protobuf field `repeated string http_history` has no semantic comment defining a stronger invariant, and no reviewed local production caller interprets the difference; `ChallengeProcessor` forwards the ChallengeResponse to the backend.

The supported API/ABI conclusion is:

> `http_history` is diagnostic request/response-status tracing. Request accounting was corrected so the EAP next request is not recorded before execution; response-status recording timing differs between ODSA, EAP-success, and EAP-error paths.

This mixed behavior predates fc410 except for the deliberate non-success EAP status-preservation ordering. It is not a demonstrated final-candidate correctness defect and does not justify another production change without a defined backend/history contract.

### Publication topology update

The eventual upstream integration decision must monitor at least both:

- PR #3976 — the lineage used as the audited integration baseline;
- PR #4013 — a close derivative/sibling that reuses #3976 Constellation/Asterism and adds broader permissions/subscription/version integration.

The transport hardening remains logically separable from either broad integration lineage.

Do not open or target a new upstream PR until the user explicitly approves publication and the then-current upstream integration topology is rechecked.

### Post-final conclusion

No new fc410 production defect was demonstrated by this overlap audit.

Keep production at:

`fc410845122022d379665bdf0c963147c785f57a`

The new findings change integration planning and documentation precision, not the qualified transport implementation.

