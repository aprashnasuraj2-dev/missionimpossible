# Squash-ready review candidate provenance

## Purpose

The engineering branch intentionally preserves the complete investigation and hardening history. That history reached 168 commits ahead of upstream and is useful as forensic evidence, but it is not an ideal upstream review surface.

A separate review branch was therefore created without rewriting the engineering branch.

## Exact mapping

- Upstream base: `5f5c9afc6f4d27eabdc45dcf2d9c050781de5555`
- Engineering branch: `feature/gqrx-1336-tx-lifecycle`
- Engineering source SHA: `838fe4ed40d5937937c88d32c31b9a3a3bd31a1d`
- Review branch: `review/gqrx-1336-tx-support`
- Review candidate SHA: `9d54ce5232a75e854fbb569fa14b0c46b509b7cc`
- Shared tree SHA: `35d0211c232d6f4da3ab8bdbd8f870bcd8266fb3`
- Review candidate parent: `5f5c9afc6f4d27eabdc45dcf2d9c050781de5555`

The engineering and review commit trees were fetched independently and compared exactly; both resolve to the same tree SHA. The review commit contains the complete final engineering tree as one coherent commit on upstream master.

## Evidence rule

Tree equality is provenance evidence only. It does **not** allow exact-SHA CI claims to be transferred automatically.

The final upstream-review candidate must qualify on exact SHA `9d54ce5232a75e854fbb569fa14b0c46b509b7cc`.

Current exact review-candidate workflows:

- Production CI: `47082727260`
- Production Build: `47082726984`
- Foundation matrix + ASan/UBSan: `47082834693`
- RX handoff runtime: `47082834595`
- IQ topology runtime: `47082834737`
- Receiver descriptor runtime: `47082834755`
- WAV/UDP stream handoff runtime: `47082834624`

At creation time these were queued. Do not mark the review candidate software-qualified until raw exact-head logs are inspected.

## Submission gate

This branch is review-only preparation. No upstream PR, BountyHub submission, maintainer contact, or issue comment has been made. Meaningful human understanding/review/sign-off remains mandatory, and physical SDR validation remains pending/unverified.
