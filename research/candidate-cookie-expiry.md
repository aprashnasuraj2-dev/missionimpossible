# Selected candidate — TS.43 expired-cookie eviction

## Decision

Selected for executable qualification on the maintainer-preferred opstic lineage (#3360).

The previous semantic-length candidate is rejected for originality: BillTheHuman's public follow-up commit c9c05bf669dd5cc77194deed30a6a06d05fad83c already contains the same RES/CK/IK/AUTS checks, plus broader EAP-AKA validation. The known #3360 lint repair is also prior work (c00ccb51 by nwinkelman2). Neither is ours.

## Uncovered defect

Pinned source: `opstic/GmsCore@2a680646cbfaf3a4a484bd4dc8f53c21404c8c4b`.

`newTs43HttpClient()` installs an in-memory `CookieJar`. It replaces cookies by name/domain/path and uses `Cookie.matches(url)` before requests, but it never checks `Cookie.expiresAt`.

For OkHttp 4.12.0, `Cookie.matches()` checks host/domain, path and the Secure constraint; expiry is not part of that predicate. OkHttp's `Cookie` documentation explicitly permits an already-expired `expiresAt` value because servers use expired cookies to delete prior state.

Therefore a TS.43 server response such as `Set-Cookie: sid=; Max-Age=0` replaces the live cookie in this custom store with an expired cookie, and the next request can send it again rather than deleting it.

RFC 6265 requires user agents to evict expired cookies and describes an expiry date in the past as the normal server-side deletion mechanism.

## Scope

Production delta: one anonymous CookieJar in one file.

- evict expired entries before save;
- do not store an incoming cookie whose expiry is already reached;
- evict cookies whose expiry elapsed before load;
- preserve existing name/domain/path replacement and `Cookie.matches(url)` behavior;
- no endpoint, EAP-AKA, SIM, identity, permission, consent, DroidGuard, timeout or callback change.

## Counterexamples / limits

- If a carrier entitlement server never sets expiring/deletion cookies, the bug has no user-visible impact on that carrier.
- The current store is scoped by response host. Cross-subdomain Domain-cookie behavior is a separate question and is deliberately not changed here.
- The map/list are not made concurrent; this patch does not claim to solve concurrency.
- Synthetic cookie tests prove HTTP state behavior, not RCS activation.
- Physical RCS validation is still required before any acceptance claim.

## Originality search

Current microG issue/PR search found no prior discussion or code change for TS.43 cookie expiry, `expiresAt`, or this CookieJar's deletion semantics. The same uncorrected CookieJar exists in #3360 and the current public #3851/#3976/#4013 source families, and in the authorship-preserving current-upstream integration at `0266edd1694cbeac340b59d9287a50112465e0a4`.

This is an originality assessment, not proof that no private/unindexed work exists.
