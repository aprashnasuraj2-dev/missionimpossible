# Squash-ready review candidate provenance

## Purpose

The engineering branch intentionally preserves the complete investigation and hardening history. That history reached 168 commits ahead of upstream and is useful as forensic evidence, but it is not an ideal upstream review surface.

A separate review branch was therefore created without rewriting the engineering branch.

## Exact mapping

- Upstream base: `5f5c9afc6f4d27eabdc45dcf2d9c050781de5555`
- Engineering branch: `feature/gqrx-1336-tx-lifecycle`
- Engineering source SHA: `4d80e4f10ed25027a42087d5e62bad4fcb2cf584`
- Review branch: `review/gqrx-1336-tx-support`
- Review candidate SHA: `933832a7bb7fd6e901ea7389589141313bd30b51`
- Shared tree SHA: `443c5cc9cd5fa70c3a5901858a5cc5ddf3e98de0`
- Review candidate parent: `5f5c9afc6f4d27eabdc45dcf2d9c050781de5555`

The engineering and review commit trees were fetched independently and compared exactly; both resolve to the same tree SHA. The review commit contains the complete final engineering tree as one coherent commit on upstream master.

## Evidence rule

Tree equality is provenance evidence only. It does **not** allow exact-SHA CI claims to be transferred automatically.

The final upstream-review candidate must qualify on exact SHA `933832a7bb7fd6e901ea7389589141313bd30b51`.

Current exact review-candidate workflows:

- Production CI: `47079702630`
- Production Build: `47079702588`
- Foundation matrix + ASan/UBSan: `47079817951`
- RX handoff runtime: `47079817899`
- IQ topology runtime: `47079818051`
- Receiver descriptor runtime: `47079818054`
- WAV/UDP stream handoff runtime: `47079817922`

At creation time these were queued. Do not mark the review candidate software-qualified until raw exact-head logs are inspected.

## Submission gate

This branch is review-only preparation. No upstream PR, BountyHub submission, maintainer contact, or issue comment has been made. Meaningful human understanding/review/sign-off remains mandatory, and physical SDR validation remains pending/unverified.
