# Protocol compliance audit — the audit

## Scope and provenance

This note is limited to source-level and host-JVM verification. It is **not** Android runtime, live carrier, SIM interoperability, or end-to-end RCS evidence.

Pinned implementation under test:

- Repository: `woahwhattheheck/GmsCore`
- Commit: `e31a421fd439e947c2f560eef7fd96e042606854`
- Path: `play-services-constellation/core/src/main/kotlin/org/microg/gms/constellation/core/verification/ts43/EapAkaService.kt`
- Git blob: `2a8790fcf4c704e73c199d4cfb188108eea318f0`

The same EAP-AKA source blob was independently observed in the current heads inspected for PRs #3851, #3976, and #4013. Canonical #3359/#3360 use an earlier, less strict parser blob and therefore do not contain the later MAC/duplicate checks.

Specifications pinned for this audit:

- RFC 4187, EAP-AKA.
- IANA EAP-AKA / EAP-SIM Parameters registry, checked 2026-12-01; registry page last updated 2026-10-20.
- GSMA TS.43 v13.0 (29 January 2026), for the EAP relay transport context.
- 3GPP TS 31.102 v18.4.0 (Release 18), USIM AUTHENTICATE response encoding.
- 3GPP TS 33.102 v18.0.0 (Release 18), AKA parameter lengths.

## Finding P-001 — incomplete attribute-stream consumption

**Classification:** executed test result + verified source observation.

The parser loops only while at least two bytes remain. A one-byte suffix is therefore not parsed and there is no final `offset == eapPacket.size` check before the telephony authentication boundary.

Executed host regression:

- Baseline: malformed one-byte zero and non-zero suffixes each reached the telephony double; exit 1.
- Temporary exact-consumption guard: both were rejected; all original aligned/skippable counterexamples remained accepted by the framing layer; exit 0.
- No real SIM, network, subscriber data, credential, or successful authentication was used.

This establishes a pre-SIM parser-boundary defect. It does **not** establish carrier relevance or explain ordinary RCS setup failures.

## Finding P-002 — unknown non-skippable attributes are silently ignored

**Classification:** executed test result + verified specification mismatch.

RFC 4187 divides AKA attributes into non-skippable types 0–127 and skippable types 128–255. An unrecognized non-skippable attribute requires AKA-Client-Error and termination. The current IANA registry leaves 25–127 unassigned, making type 127 a deterministic current test vector.

The implementation's `when (attrType)` handles RAND, AUTN, and MAC but has no rejection path for an unknown type. The regression demonstrated:

- `unknown_mandatory_127`: baseline reaches the telephony double instead of rejecting.
- Exact-consumption guard alone does not change this.
- A temporary pre-SIM mandatory-attribute guard rejects type 127.
- Types 128 and 255 remain skippable counterexamples and still reach the telephony boundary.

A simple null-return guard is only a **fail-closed experiment**. RFC 4187's protocol-level behavior is an EAP-Response/AKA-Client-Error, so a production correction must consider caller/transport behavior rather than claiming full compliance from the guard alone.

## Finding P-003 — USIM response semantic lengths are not validated

**Classification:** executed test result + verified specification mismatch.

TS 31.102 defines the successful 3G/EPS/5G USIM authentication response as tagged length-prefixed RES, CK, and IK values, with optional Kc. TS 33.102 requires:

- RES: 4–16 octets.
- CK: 16 octets.
- IK: 16 octets.

RFC 4187 requires AUTS to be 112 bits / 14 octets.

The implementation checks only that each length-prefixed field fits in the byte array. It does not enforce the semantic lengths before deriving keys or constructing an EAP response.

The host regression executed 15 fixtures. Baseline incorrectly produced a non-null response for 10 malformed cases:

- RES lengths 0, 3, and 17.
- CK lengths 15 and 17.
- IK lengths 15 and 17.
- AUTS lengths 0, 13, and 15.

Counterexamples preserved:

- RES length 4 accepted.
- RES length 16 accepted.
- CK/IK length 16 accepted.
- AUTS length 14 accepted.
- A successful USIM response carrying the specified optional Kc field remained accepted.

A temporary semantic-length guard reduced the fixture failures from 10/15 to 0/15. This is host-JVM evidence only.

## Caller / failure-classification trace

**Classification:** verified source observation.

In `Ts43Verifier.buildOdsaRequestPayload`, `performSimAkaAuth(...)` returning null immediately returns null from payload construction. The caller maps a null payload to `TS43_STATUS_INTERNAL_ERROR`. Therefore a future fail-closed parser correction currently collapses malformed EAP input, malformed USIM output, missing identifiers, and several other null paths into the same internal-error class.

Conversely, today's accepted malformed USIM output can be turned into an EAP response and posted to the entitlement server, shifting the observable failure downstream. This is a failure-classification weakness, not evidence of an endless retry or first-activation root cause.

## Independence matrix

| Variant | Trailing byte | Unknown type 127 | Semantic USIM lengths |
|---|---:|---:|---:|
| Exact source | FAIL | FAIL | FAIL |
| Exact-end guard only | PASS | FAIL | FAIL |
| Unknown-mandatory guard only | FAIL | PASS | FAIL |
| Combined packet guards | PASS | PASS | FAIL |
| USIM semantic-length guard | FAIL | FAIL | PASS |

The counterexample is important: fixing one component does not prove the entire EAP-AKA exchange, TS.43 provisioning, or RCS lifecycle is correct.

## Current engineering decision

Do not open an upstream PR from these results alone.

The packet-boundary and USIM-response findings are specific and reproducible, but live relevance is unverified, the correct AKA-Client-Error integration for unknown mandatory attributes remains to be designed, and physical-device/SIM validation is absent. Continue review against existing contribution heads and prefer a focused correction only if it remains original after overlap audit and can be built/tested on the actual Android source branch.
