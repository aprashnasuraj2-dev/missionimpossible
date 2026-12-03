# First-activation recovery hypotheses — the audit

Observed third-party symptom from issue #2994: some first RCS connections reportedly fail initially and work after toggling RCS off/on once. the audit has **not** reproduced that symptom.

The purpose of this file is to keep competing explanations separate and reject overconfident causal claims.

| Hypothesis | Supporting source/evidence | Contradicting / limiting evidence | Expected observable symptom | Discriminating experiment | Counterexample / status |
|---|---|---|---|---|---|
| Configuration/Phenotype freshness | A toggle can trigger a new setup attempt; multiple RCS paths depend on configuration | No the audit trace shows stale config at failure | First attempt uses stale/missing config; second attempt fetches/observes newer values | Timestamp config reads/updates across first and second attempt on same device | **Unverified** |
| Consent propagation timing | SetConsent spans backend RPC, local persistence and callback; those are not atomic | Full verification re-queries backend RCS consent; no auto-consent path found | First flow sees no consent immediately after user decision; retry sees consent | Capture GetConsent/SetConsent request/response order and callback timestamps | **Possible but weak** |
| Missing terminal callback / lifecycle escape | Null-request paths are silent; dispatcher can contain an unexpected exception without fallback callback | Normal Messages request parcelables are likely non-null; expected handler failures are usually caught | UI remains “setting up” until toggle starts a fresh request | Instrument callback count/outcome and request identity across attempts | **Concrete edge case, normal-path relevance unverified** |
| Local cache / subscription staleness | API-v3 local read can serve cached IMSI not in active set | Typical first activation on unchanged single-SIM device has no stale prior cache | Wrong/stale number record after SIM/eSIM change; toggle causes remote refresh/eviction | Reproduce after SIM swap/eSIM switch with cache pre-populated | **Plausible only for subscription-change cases** |
| EAP-AKA malformed packet/parser handling | Exact source accepts trailing bytes, unknown mandatory attr, and invalid USIM semantic lengths | Normal compliant carrier/SIM responses should not trigger malformed cases | TS.43 path fails downstream or reaches SIM/server with invalid material | Capture redacted EAP structural metadata and compare with spec | **Verified defensive defects; low evidence as ordinary first-activation cause** |
| Temporary carrier/network failure | 60s network timeouts and retryable gRPC statuses exist; toggle creates a new attempt | Non-specific; does not explain deterministic repeated carrier/device patterns | First network attempt times out/unavailable, second succeeds | Same-device packet timing and status code correlation across retries | **Plausible, not code-specific** |
| Incomplete state invalidation after failed attempt | Multiple persisted states exist: verification records, tokens, key ACK, caches | Later branches already add retry/cancellation/cache hardening | Toggle clears/restarts just enough state for success | Compare persisted state and request inputs before/after toggle | **Needs trace** |
| Backend/client eligibility behavior | Sponsor report spans server-mediated RCS setup | Backend behavior is opaque and cannot be inferred from source alone | Server response differs on second attempt without client source change | Compare redacted server status categories and request metadata | **Cannot evaluate without live traffic** |

## Current rejection decisions

- Do **not** claim the EAP parser findings explain the sponsor's first-connection glitch. Their causal link to ordinary compliant carrier traffic is not established.
- Do **not** claim the null-request terminality gap explains normal Google Messages setup until an actual null request is observed.
- Do **not** claim the local-read SIM-scope gap explains a fresh single-SIM first activation; it requires prior cached state plus subscription change to be relevant.

## Highest-value next experiment

On a legitimate locked device with an eligible test SIM, record a single first activation and—only if it fails—the one subsequent user-driven retry while correlating:

1. configuration timestamp/version;
2. consent RPC result;
3. verification request ID and targeted IMSI count (redacted);
4. callback terminal outcome and latency;
5. TS.43 status category;
6. whether local cache or remote path was chosen;
7. network failure category;
8. persisted state changed between attempts.

That experiment can discriminate several hypotheses at once without manipulating integrity, eligibility or user consent.
