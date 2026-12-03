# RCS lifecycle analysis — the audit

Pinned source family for detailed inspection: PR #4013, `djamelghorab/GmsCore@18a4c216b0b3178006727e16f8ac34e5ecc51aa4`. Equivalent or closely related lifecycle logic was cross-checked against #3851 and #3976 where noted.

## Classification legend

- **Verified source observation**: directly read from the pinned source.
- **Executed test result**: produced by the audit executable diagnostics.
- **Engineering inference**: consequence inferred from verified source, not reproduced on Android.
- **Unverified hypothesis**: plausible but not yet demonstrated.

## Consent lifecycle

### Initial consent absent / explicit denial

**Verified source observation.** Full RCS verification derives the requested Asterism client from `required_consumer_consent`. For RCS it calls the backend `GetConsent` path and requires either an RCS-specific or matching Gaia consent to be `CONSENTED`. Otherwise the verification flow throws rather than silently opting the user in.

**Counterexample:** one-time verification bypasses the RCS-consent fetch by design; this is an explicit request mode, not evidence that normal RCS consent is auto-accepted.

### Explicit acceptance / explicit rejection

**Verified source observation.** `SetAsterismConsentHandler` accepts the caller-provided decision and sends it to the backend. The RCS path constructs an RCS-specific consent payload; the generic path constructs a Gaia consent. The implementation does not synthesize `CONSENTED` when the request did not contain it.

### Local PNVR persistence

**Verified source observation.** Device-level PNVR notice state is written only after the SetConsent RPC returns successfully. The store records consent, source, version, and update timestamp in SharedPreferences.

**Engineering inference.** There is no atomic transaction spanning remote SetConsent success, local persistence, and Binder callback delivery. A process death in that narrow interval can leave remote state updated while the local PNVR notice/caller has not observed completion. Whether retry is idempotent and whether this affects RCS activation is unverified.

### Revocation / account change

**Verified source observation.** RCS verification re-queries backend consent on the full verification path; it does not rely solely on the device PNVR SharedPreferences value. This reduces the risk that a stale local acceptance silently authorizes RCS.

**Unverified hypothesis.** Backend consent scoping across Google account/profile changes was not executable in this environment and remains a physical/integration test requirement.

## Asynchronous callback completion

### Binder death

**Verified source observation.** Both Constellation and Asterism request dispatchers attach a death recipient and cancel the request coroutine when the callback Binder dies. Service destruction cancels the owning scope.

The #4013 Constellation tests explicitly exercise caller-death cancellation and unlinking. The Asterism tests additionally exercise a runtime failure while linking the death recipient and fail closed before entering the handler.

### Network timeout

**Verified source observation.** Constellation `RpcClient` configures 60-second connect/read/write/call timeouts. Network calls are therefore bounded at the OkHttp layer; there is no evidence of an intentionally unbounded gRPC request in the inspected client.

### Null request with a live callback

**Verified source observation.** Seven Binder entrypoints return immediately when the callback exists but the request/bundle is null:

- Asterism: `getAsterismConsent`, `setAsterismConsent`.
- Constellation: `verifyPhoneNumberV1`, `verifyPhoneNumberSingleUse`, `verifyPhoneNumber`, `getIidToken`, `getPnvCapabilities`.

The same silent-return pattern exists in the inspected #3851 and #3976 families.

**Engineering consequence.** A caller that successfully invokes one of these methods with a non-null callback and a null parcelable receives neither success nor an error callback. This violates the stronger “every accepted request has a terminal result” property.

**Counterexample:** if the callback itself is null, no callback can be delivered and silent return is not the same defect. Normal Google Messages traffic may never send a null request; live relevance is unverified.

### Unexpected handler exception

**Verified source observation.** `ConstellationRequestDispatcher` catches ordinary exceptions from the request block, logs them, and allows the Job to complete normally. Its existing test deliberately throws `IllegalStateException` and asserts the failure is contained. The dispatcher itself does not synthesize an error callback.

**Engineering inference.** If an exception escapes a handler before that handler has delivered its own failure callback, the caller can be left without a terminal result. Most inspected handlers catch expected failures themselves, so this is a containment-boundary weakness rather than proof of a common activation hang.

### Callback delivery exceptions

**Verified source observation.** Callback wrappers catch `RemoteException` and runtime delivery failures, while rethrowing coroutine cancellation. This prevents a dead/misbehaving client proxy from crashing the service request.

## Constellation vs Asterism death-link asymmetry

**Verified source observation.** Asterism cancels the request if `linkToDeath` throws a runtime exception. Constellation logs a runtime exception and continues the request without death tracking.

**Engineering inference.** The Constellation behavior can allow a network request to continue when caller-liveness tracking could not be installed. It is not yet proven to cause user-visible failure; changing it should be assessed against compatibility with Binder implementations that may reject death tracking for benign reasons.

## Current lifecycle decision

Do not rewrite the dispatchers wholesale. Later contributors already implemented substantial cancellation and callback-wrapper hardening. The narrow residuals are:

1. silent null-request completion;
2. no dispatcher-level fallback when an unexpected block exception escapes before callback;
3. Constellation/Asterism asymmetry when Binder death tracking cannot be installed;
4. remote/local/callback non-atomicity around consent updates.

Only (1) is currently deterministic from the Binder entrypoint source alone. The others require focused runtime tests before any production change.
