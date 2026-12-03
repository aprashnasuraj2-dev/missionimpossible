# Residual defects — the audit

All findings below are residual relative to inspected RCS contribution heads, not claims about upstream master behavior or end-to-end RCS failure. Severity reflects the local mechanism only; live incidence is mostly unknown.

| ID | Finding | Evidence class | Reproduction | Potential mechanism | Counterexample / limitation | Candidate status |
|---|---|---|---|---|---|---|
| P-001 | One-byte suffix can remain unconsumed before SIM boundary | Exact source + executed host test | Baseline 2 malformed suffix cases reach telephony double; exact-end guard stops them | Malformed EAP frame reaches external authentication boundary | Compliant carrier packets should not contain suffix; live incidence unknown | Valid hardening, not selected |
| P-002 | Unknown non-skippable AKA attribute is ignored | Exact source + RFC/IANA + executed host test | Type 127 reaches telephony; types 128/255 retained as skippable counterexamples | Violates RFC handling of unknown mandatory attributes | Correct response is AKA-Client-Error, not merely null; integration unresolved | Research only |
| P-003 | USIM response semantic lengths not checked | Exact source + 3GPP/RFC + host test; exact-source candidate test in progress | Host baseline accepts 10/15 malformed semantic fixtures | Malformed RES/AUTS can be encoded onward; malformed CK/IK enter key derivation | Normal USIMs should return valid lengths; live incidence unknown | **Selected experimental patch** |
| L-001 | Non-null callback + null request silently returns | Exact API sources + clean CI structural regression | 7/7 entrypoints reproduce silent return | Caller can receive no terminal result | Real Google Messages may never send null requests | Defensive lifecycle residual |
| S-001 | Local-read cache is not scoped to current active SIMs | Exact source + clean deterministic state model | 4/8 state cases differ from active-SIM-scoped expectation | Removed/eSIM-switched IMSI can remain answerable from unexpired cache | Simple active-IMSI lookup can break permission-independent local reads | Higher-impact research candidate |
| L-002 | Constellation link-to-death runtime failure continues request; Asterism fails closed | Exact source comparison | Source-only | Request may continue without caller-liveness tracking | Runtime link failures may be benign/rare; no Android reproduction | Needs runtime test |
| L-003 | Dispatcher contains unexpected handler exception without generic callback fallback | Exact source + existing exception-containment test | Existing test proves containment, not missing-callback user impact | Exception before handler callback can end request without terminal delivery | Expected handler errors are usually caught internally | Needs focused test |
| C-001 | Consent remote update, local PNVR persistence and callback are non-atomic | Exact source observation | Not reproduced | Process death can interrupt between stages | Full RCS flow re-queries backend consent, reducing stale-local risk | Hypothesis / lifecycle robustness |

## Strongest proven boundary

The strongest **implemented experimental** result is P-003 because the expected sizes are protocol-defined, the change is local, and no inspected current head implements it. It must still pass the exact-source fail-before/pass-after workflow before any checklist promotion.

## Strongest potentially user-impacting residual

S-001 has the clearest multi-SIM/eSIM user-state consequence, but its safe correction is less obvious. The local cache currently avoids active IMSI enumeration; making it depend on telephony identifiers can trade stale-data safety for permission/availability regressions. That is why it is not the first patch despite a higher potential user impact.

## Not established

None of these findings establishes:

- the root cause of the reported first-activation toggle symptom;
- successful or failed live carrier interoperability;
- physical-device behavior;
- Google Messages end-to-end behavior;
- resolution of microG issue #2994.
