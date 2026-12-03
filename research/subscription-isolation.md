# Subscription isolation audit — the audit

Pinned implementation: PR #4013, `djamelghorab/GmsCore@18a4c216b0b3178006727e16f8ac34e5ecc51aa4`.

Relevant production blobs:

- `VerifyPhoneNumber.kt`: `615e5348c5840b2fef0d387d1bc8b7cf19ebf762`.
- `ConstellationStateStore.kt`: inspected from the same head.
- `VerificationSubscriptions.kt`: inspected from the same head.

## What later work already gets right

**Verified source observation.**

- Cached phone numbers are persisted with IMSI keys rather than one global phone-number value.
- `storeVerifiedNumbers` serializes read/modify/write behind a lock, preventing two concurrent SIM updates from blindly overwriting each other.
- A fresh sync can explicitly evict a refreshed IMSI when no cacheable replacement was returned.
- Expired or incomplete stored records are rejected.
- Full verification uses the current subscription map and explicit targeted-SIM selection.
- Existing tests cover concurrent writes for two IMSIs, targeted local reads, missing-target fallback, expiration, and refreshed-SIM eviction.

Those are substantive existing contributor fixes and are not candidates to reimplement.

## Residual finding S-001 — local-read cache is not scoped to the currently active SIM set

**Classification:** verified source observation + deterministic synthetic state model. Clean GitHub Actions run `46648658806` reproduced the model at control head `55b75b425ed06b7c7b454567d29f1ba316d103d2`: 0/8 model assertion failures and 4/8 cases where the exact local-read selection differs from active-SIM-scoped behavior.

The API-v3 local-read fast path calls `loadLocalVerifications` before the full verification flow. The exact function:

1. loads all unexpired stored records;
2. builds `requestedImsis` only from the request;
3. if no IMSIs were targeted, returns every stored record;
4. if IMSIs were targeted, returns cached records for those IMSIs when present.

It does **not** query `buildImsiToSubscriptionInfoMap`, `SubscriptionManager`, or another current-active-SIM source.

### Counterexamples

| Stored cache | Active/readable SIMs | Requested IMSIs | Current local result | Active-scoped expectation |
|---|---|---|---|---|
| A | A | A | A | A |
| A | B | A | **A** | fallback / no local answer |
| A | none | A | **A** | fallback / no local answer |
| A,B | B | none | **A,B** | B only |
| A,B | C | none | **A,B** | fallback / no local answer |

The bold cases are specifically after SIM removal, eSIM switch, subscription replacement, or another event that leaves an unexpired cache entry for an IMSI no longer active.

### Why the full verification path is a counterexample

The full verification path builds a current IMSI-to-`SubscriptionInfo` map and passes targeted IMSIs through `selectVerificationSubscriptions`. Therefore the stale-cache behavior is specific to the local-read shortcut; it is not a statement that all Constellation verification ignores subscription state.

### Existing test gap

`VerifyPhoneNumberLocalReadTest` verifies:

- targeted cached SIM -> local result;
- expired cache -> RPC;
- requested SIM absent from cache -> RPC;
- incomplete target -> RPC;
- cache refresh eviction.

It does not vary the **currently active SIM set** independently from the cache. That is the missing dimension.

## Candidate correction options

| Option | Mechanism | Correctness | Cost / risk | Decision |
|---|---|---:|---:|---|
| A. Scope local cache to current active/readable IMSIs | Before serving local state, obtain current IMSI map; reject stale targeted IMSIs and filter untargeted results | High | Extra telephony lookup; permission/failure path must fall back to RPC | Preferred experiment |
| B. Disable local-read cache when request has no targets | Avoid returning all cached IMSIs | Medium | Loses intended local-read benefit; targeted stale IMSI remains | Rejected |
| C. Globally clear cache on subscription-change listener | Proactive eviction | Potentially high | New lifecycle/listener architecture, races, persistence complexity | Rejected absent stronger evidence |
| D. Shorten cache TTL | Reduces stale window | Low | Does not eliminate incorrect cross-subscription result | Rejected |

## Required validation before production claim

- Execute a real Robolectric/Android test against `handleVerifyPhoneNumberRequest` with a controllable active-subscription provider.
- Verify the backend fallback behavior when subscription enumeration is denied or unavailable.
- Test SIM removal, eSIM switch, default-subscription change, and same-slot replacement.
- Confirm no regression for a valid active targeted SIM.
- Confirm no credential-bearing cached response is reused for a new nonce/certificate request.
- Recheck current heads for an equivalent fix before upstream review.

No physical multi-SIM behavior has been tested in the audit.
