# RCS upstream overlap matrix — the audit

Checked: 2026-12-01

This matrix is an overlap/reproducibility aid, not a claim about maintainer acceptance or contribution ownership. The original Constellation/Asterism work by opstic and other credited contributors remains prior engineering work and must not be repackaged as an original contribution.

## Maintainer/sponsor constraint

Issue #2994 maintainer guidance explicitly points contributors back to the oldest opstic work rather than reshuffling later derivatives. A third-party report states that #3360 was tested across roughly 30 users, 10+ carriers and one device model, with an occasional first-connection glitch that cleared after one RCS off/on cycle. Those are third-party reported results, not results reproduced in the audit.

## Production-source overlap

| PR | Author | Head SHA | State at check | Production scope observed | Tests in PR | EAP-AKA source / residual protocol status | the audit overlap conclusion |
|---|---|---|---|---|---:|---|---|
| #3359 | opstic | `b7d91f0a7a63fe135baba63bd9d092548b7b823c` | open | Original Constellation implementation, verification and TS.43 | 0 | `EapAkaService.kt` blob `47fae2cb...`; older parser; no exact-consumption, unknown-mandatory, or USIM semantic-length guards | Prior foundational work. Do not duplicate/reclaim. |
| #3361 | opstic | `282fedb2f7294fe52467d15ced5a28434ee69614` | closed, unmerged | Version bump only (`gmsVersion`); no RCS production symbol touched | 0 | No EAP/TS.43/Constellation/Asterism path changed | No candidate overlap. |
| #3385 | Lyapsus | `cce0fbc2334305c9e61c76bbfc0e9d63a2e14ac6` | closed draft | Early broad Java Constellation/Asterism/TS.43 implementation; 72 changed files including API AIDL/parcelables, services, `Ts43Client.java`, RCS service and two tests | 2 | Head repository is no longer directly available; changed-file metadata shows broad TS.43/Constellation scope, not the later Kotlin `2a8790fc...` parser family | Historical overlap acknowledged; exact current semantic-length candidate is on the later Kotlin parser family. |
| #3360 | opstic | `2a680646cbfaf3a4a484bd4dc8f53c21404c8c4b` | open | Asterism plus related Constellation changes | 0 | same older EAP family; third-party live testing reported on issue | Prior foundational work. Candidate must be a demonstrable residual defect, not a rewrite. |
| #3808 | Chess-Debug | `223f91fe0cde7be17bcd19bb0e28087526d98bc4` | open | Consolidated Constellation/Asterism hardening | 23 | EAP blob `ed64dcf0...`; inspected head still lacks all three the audit boundary corrections | No exact duplicate found for the audit findings. |
| #3809 | Entirework-blip | `ce3e728cd4cdffa54ceae037eeeee3307cc810c9` | open | Baseline RCS/Constellation/Asterism implementation | 14 | EAP blob `47fae2cb...`; lacks all three the audit boundary corrections | No exact duplicate found. |
| #3851 | woahwhattheheck | `e31a421fd439e947c2f560eef7fd96e042606854` | open | Enrollment, consent, verification lifecycle, TS.43 hardening | 39 | EAP blob `2a8790fc...`; has MAC/duplicate/length hardening, but still accepts one-byte suffixes, unknown non-skippable attrs, and invalid USIM semantic lengths | **Exact source used by the audit host regressions. Residual defects remain.** |
| #3924 | superportalmisha | `3618f5f4c6811fc650ac02a2ee17b33d2e1ff85b` | open draft | Constellation/Asterism IID/key-state fixes | 4 | EAP blob `47fae2cb...`; lacks all three the audit boundary corrections | No exact duplicate found. |
| #3945 | Dimank92 | `a55b433cfadcadce001b76a0a34b2f2cd4ebf7dd` | closed, unmerged | Modular RCS gateway/carrier verification | 1 | No inspected `EapAkaService.kt` change in changed-file set | Not overlapping the parser candidate. |
| #3962 | bj63 | `450a80d4151e5e07b9b702a1c11c806b562513d8` | open | Single-file RCS provisioning stub (`play-services-core/src/main/java/org/microg/gms/rcs/RcsProvisioningService.java`) | 0 | No EAP-AKA/TS.43 Kotlin parser change | No semantic-length candidate overlap. |
| #3976 | TotyLabs | `d66138ba5714a5b1d87646c83cff6a11f6261d1e` | open | Broad Constellation/Asterism integration and regression coverage | 44 | EAP blob `2a8790fc...`; same residual protocol defects as #3851 | No exact duplicate found; substantial surrounding lifecycle work exists and must be preserved. |
| #3984 | GPPanos | `d0a9bb303eb424d46c91c8f093dc6eb9d66dd6d4` | open | Patch bundle / APK evidence rather than normal source-tree integration | 0 | Inspected `rcs-provisioning-bundle/0001-rcs-implement-Constellation-and-Asterism-with-DroidG.patch` (blob `c567ca1ca0f982db76d4be501e093705f591d6b6`); embedded EAP source is the older `47fae2cb...` family and lacks the three the audit boundary corrections | No exact overlap found in the patch bundle. |
| #3989 | fortunewanyoike | `43681340dd98e1aa63ee9b3d8eb5ba93d8fc20e9` | open | One Java RCS core protocol manager | 0 | No EAP-AKA source in changed set | No parser overlap. |
| #3999 | satoshinakamoto666666 | `0aaa506ff04ce6136f094502583a0054ca7d821b` | closed, unmerged | Jibe ACS + simplified Constellation path | 1 | No canonical EAP-AKA source in changed set | No exact parser overlap. |
| #4009 | 0noxtackore | `636974d2b38f58cf36741257ba167c25ccc34f0e` | open | Google Messages SMS permission change | 0 | No EAP-AKA source | Orthogonal. |
| #4013 | djamelghorab | `18a4c216b0b3178006727e16f8ac34e5ecc51aa4` | open | Broad phone-verification, Asterism consent and lifecycle hardening | 41 | EAP blob `2a8790fc...`; same residual protocol defects as #3851/#3976 | No exact parser duplicate found. Lifecycle changes are substantial and must not be reimplemented wholesale. |
| #4016 | zonglinc00-debug | `ec2a481f2ee3aa44d325542ad12a0343a0703e7b` | open draft | Diagnostic RCS service and alternate Constellation implementation | 2 | No canonical Kotlin EAP-AKA source in changed set | Orthogonal to the tested parser candidate. |
| #4050 | Brenda-Tavares | `7b4b43009365c9150841f7e37d3bbd082ddbc436` | open | RCS module stub + PoToken security/persistence | 0 | No EAP-AKA source in changed set | Latest RCS-labelled PR found; orthogonal to the tested parser candidate. |

## Exact residual defects checked across inspected EAP heads

The following three corrections were searched in the exact EAP sources available from the inspected heads:

1. Final packet-stream consumption check before SIM authentication.
2. Reject/handle an unknown non-skippable AKA attribute (0–127) instead of silently ignoring it.
3. Semantic USIM response lengths: RES 4–16 bytes, CK 16, IK 16, AUTS 14.

No inspected accessible head implemented those exact corrections. This is a source-level originality check, **not** proof that no unpublished branch, deleted fork, inaccessible patch bundle, or future PR contains them.

## Existing corrections that must not be duplicated

Later branches already add meaningful work beyond opstic, including combinations of:

- EAP-AKA MAC validation and duplicate attribute rejection.
- Binder-death cancellation and request-scoped coroutine dispatch.
- Cancellation propagation to gRPC/OkHttp.
- Multi-SIM targeting and response filtering.
- Local verification caches keyed by IMSI with serialized read-modify-write.
- Consent fast-path and RCS-specific consent-version handling.
- Public-key acknowledgement and one-time authenticated Sync retry.
- TS.43 lifecycle and response tests.

A new contribution should therefore be narrowly scoped to a demonstrated residual defect and should avoid refactoring these systems.

## the audit executed evidence

Clean GitHub Actions run `46646646747` on control commit `657bb0b440054944c210a3723f2080d928437f9c`:

- exact source blob `2a8790fcf4c704e73c199d4cfb188108eea318f0` fetched and verified;
- packet-boundary baseline: 3/14 expected assertions fail;
- exact-end-only candidate: 1/14 fails;
- unknown-mandatory-only candidate: 2/14 fail;
- combined temporary packet guard: 0/14 fail;
- USIM semantic-length baseline: 10/15 expected assertions fail;
- temporary semantic-length guard: 0/15 fail.

This is executable host-JVM evidence with Android test doubles. It is not live carrier evidence.

## Remaining overlap work before an upstream candidate

- Recheck #3984 only if its head changes; the current 366 KB patch bundle was inspected around the EAP implementation and did not contain the the audit corrections.
- Re-run the search immediately before upstream review because #2994 remains active.
- Compare a focused candidate diff against #3851/#3976/#4013, not only against upstream master.
- Preserve attribution for any borrowed tests, architecture, Binder lifecycle code or protocol logic.
