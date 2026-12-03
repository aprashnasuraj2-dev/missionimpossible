# Upstream RCS inventory — the audit

Checked 2026-12-01. Upstream repository: `microg/GmsCore`. Observed upstream master: `8d60ac18ed44aea00f6d1cbc302edcc59c4a5ab3`.

Issue #2994 remains open. This inventory distinguishes existing contributor work from residual findings; it is not an ownership or payout assessment.

| PR | Author | Head | State | High-level scope | Test files observed |
|---|---|---|---|---|---:|
| #3359 | opstic | `b7d91f0a7a63...` | open | Original Constellation / TS.43 implementation | 0 |
| #3361 | opstic | `282fedb2f729...` | closed, unmerged | Version bump only; no RCS production path | 0 |
| #3385 | Lyapsus | `cce0fbc23343...` | closed draft | Early broad Java Constellation/Asterism/TS.43 implementation | 2 |
| #3360 | opstic | `2a680646cbfa...` | open | Asterism + RCS consent integration | 0 |
| #3808 | Chess-Debug | `223f91fe0cde...` | open | Broad Constellation/Asterism hardening | 23 |
| #3809 | Entirework-blip | `ce3e728cd4cd...` | open | Broad RCS implementation | 14 |
| #3851 | woahwhattheheck | `e31a421fd439...` | open | Enrollment, consent, TS.43, lifecycle hardening | 39 |
| #3924 | superportalmisha | `3618f5f4c681...` | draft | IID/key-state and RCS integration | 4 |
| #3945 | Dimank92 | `a55b433cfadc...` | closed, unmerged | Modular RCS gateway/carrier verification | 1 |
| #3962 | bj63 | `450a80d4151e...` | open | Single-file RCS provisioning stub | 0 |
| #3976 | TotyLabs | `d66138ba5714...` | open | Broad integration/regression coverage | 44 |
| #3984 | GPPanos | `d0a9bb303eb4...` | open | Patch-bundle based RCS implementation/evidence | 0 |
| #3989 | fortunewanyoike | `43681340dd98...` | open | Java RCS core protocol manager | 0 |
| #3999 | satoshinakamoto666666 | `0aaa506ff04c...` | closed, unmerged | Jibe ACS + simplified Constellation | 1 |
| #4009 | 0noxtackore | `636974d2b38f...` | open | SMS permission change | 0 |
| #4013 | djamelghorab | `18a4c216b0b3...` | open | Phone verification, consent, cancellation, cache hardening | 41 |
| #4016 | zonglinc00-debug | `ec2a481f2ee3...` | draft | Diagnostic RCS service / alternate Constellation | 2 |
| #4050 | Brenda-Tavares | `7b4b43009365...` | open | RCS module stub + PoToken security/persistence | 0 |

## EAP-AKA source families

Three materially different EAP source families were observed:

- Older `47fae2cb...`: #3359/#3360 family and several derivatives.
- Intermediate `ed64dcf0...`: #3808 head.
- Later hardened `2a8790fc...`: #3851/#3976/#4013. This later source adds server challenge MAC and duplicate/length hardening, but the audit still reproduced residual packet and USIM-response boundary defects.

#3984's 366 KB patch bundle was inspected directly. Its embedded EAP implementation is the older `47fae2cb...` family, so it does not contain the the audit semantic-length candidate.

## Existing work that must not be duplicated

The later PRs already contain meaningful corrections in Binder cancellation, request dispatch, public-key acknowledgement/retry, consent handling, multi-SIM targeting, verification caching, TS.43 behavior, and regression tests. Any the audit candidate must be a narrow residual correction and preserve attribution/history.

## Sponsor/maintainer guidance

Maintainer guidance on #2994 points contributors toward the oldest opstic work rather than reshuffling derivative contributions. third-party testing reported #3360 working across roughly 30 users and 10+ carriers with an occasional first-connection retry symptom. the audit treats those as third-party reports, not locally reproduced evidence.

No upstream PR or issue comment was created in the audit.
