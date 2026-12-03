# Candidate scoring — the audit

Scored 0–5 using the session weights: causal evidence 25%, originality 20%, real-world impact 20%, reproducibility 15%, security/correctness 10%, maintainer reviewability 10%.

"Causal evidence" below means causality for the **specific reproduced defect**, not proof that the defect causes the sponsor-reported first-activation symptom or solves issue #2994 end to end.

| Candidate | Causal 25% | Originality 20% | Impact 20% | Repro 15% | Security/correctness 10% | Reviewability 10% | Weighted /5 | Decision |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| USIM AKA semantic lengths (RES/CK/IK/AUTS) | 5.0 | 5.0 | 2.5 | 5.0 | 5.0 | 5.0 | **4.50** | Selected for focused experimental patch |
| Unknown non-skippable EAP-AKA attribute | 5.0 | 5.0 | 2.5 | 5.0 | 5.0 | 3.0 | **4.30** | Keep as protocol defect; correct AKA-Client-Error integration unresolved |
| Trailing one-byte EAP attribute suffix | 5.0 | 5.0 | 2.0 | 5.0 | 4.0 | 5.0 | **4.30** | Valid hardening, lower expected real-world incidence |
| Local-read stale removed-SIM cache | 4.0 | 5.0 | 4.0 | 4.0 | 4.0 | 2.5 | **4.05** | Higher potential impact, but simple fix risks breaking permission-independent cache reads |
| Non-null callback + null request silent return | 5.0 | 4.0 | 1.5 | 5.0 | 4.0 | 4.5 | **3.95** | Defensive API correctness; normal Messages relevance unverified |

## Selected candidate

**USIM AKA semantic-length validation** is the strongest implementation candidate *for this session*, even though its expected ordinary-user incidence is lower than the stale-SIM hypothesis.

Reasons:

1. The contract is explicit: RES is 4–16 octets; CK and IK are 16; AUTS is 14.
2. The exact production parser checks only byte-array containment, not these semantic lengths.
3. The source-level host harness reproduces 10 malformed accepted cases out of 15 fixtures.
4. The correction is four semantic checks with no ABI/AIDL/architecture change.
5. It is fail-closed and does not fabricate authentication, consent, eligibility, or server success.
6. No inspected current RCS contribution contains the correction.
7. The exact #4013 module already builds and its existing EAP tests pass under clean hosted Gradle, so a real fail-before/pass-after Robolectric experiment is feasible.

## Why the higher-impact stale-SIM candidate is not selected first

A removed/eSIM-switched subscriber can remain in the local verification cache, and the deterministic model shows four stale-state counterexamples. However, the local-read shortcut currently does not require current IMSI access. The obvious correction—enumerate readable active IMSIs before serving cache—would make local cache use depend on telephony/identifier permissions and could turn a working permission-independent read into a remote fallback or failure.

That trade-off is material. Until a focused real-source test demonstrates a safe injection/selection design, implementing it would be broader and less reviewable than the protocol correction.

## Rejected shortcuts

- Do not bundle all EAP findings into one large parser rewrite.
- Do not silently reject unknown mandatory attributes and call it RFC-complete; RFC 4187 requires an AKA-Client-Error response.
- Do not use shorter cache TTL as a substitute for subscription ownership.
- Do not auto-clear all verification state on every subscription event without proving lifecycle semantics.
- Do not equate host/Robolectric success with physical SIM or live RCS validation.

## Thesis-flip variable

If the exact-source candidate regression does **not** fail on the baseline and pass after the minimal semantic-length patch, the selected candidate loses its causal/reproducibility score and must not be promoted. If a current upstream contribution is found with the same fix before upstream review, its originality score becomes zero and it must be rejected as a new contribution.
