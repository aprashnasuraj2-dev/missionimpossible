# Squash-ready review candidate provenance

## Purpose

The engineering branch intentionally preserves the complete investigation and hardening history. That history reached 168 commits ahead of upstream and is useful as forensic evidence, but it is not an ideal upstream review surface.

A separate review branch was therefore created without rewriting the engineering branch.

## Exact mapping

- Upstream base: `5f5c9afc6f4d27eabdc45dcf2d9c050781de5555`
- Engineering branch: `feature/gqrx-1336-tx-lifecycle`
- Engineering source SHA: `2493dd3ca37c1681980f21e92581e1b861fda292`
- Review branch: `review/gqrx-1336-tx-support`
- Review candidate SHA: `f898a9d1690302a21b0b198be671b4afafb2a2ca`
- Shared tree SHA: `1c4ab451ea9756bfa6fc07b3252d2e39334e57cb`
- Review candidate parent: `5f5c9afc6f4d27eabdc45dcf2d9c050781de5555`

The engineering and review commit trees were fetched independently and compared exactly; both resolve to the same tree SHA. The review commit contains the complete final engineering tree as one coherent commit on upstream master.

## Evidence rule

Tree equality is provenance evidence only. It does **not** allow exact-SHA CI claims to be transferred automatically.

The final upstream-review candidate must qualify on exact SHA `f898a9d1690302a21b0b198be671b4afafb2a2ca`.

Current exact review-candidate workflows:

- Production CI: `47086290846`
- Production Build: `47086290859`
- Foundation matrix + ASan/UBSan: `47086408049`
- RX handoff runtime: `47086408067`
- IQ topology runtime: `47086408298`
- Receiver descriptor runtime: `47086408099`
- WAV/UDP stream handoff runtime: `47086408187`

At creation time these were queued. Do not mark the review candidate software-qualified until raw exact-head logs are inspected.

## Submission gate

This branch is review-only preparation. No upstream PR, BountyHub submission, maintainer contact, or issue comment has been made. Meaningful human understanding/review/sign-off remains mandatory, and physical SDR validation remains pending/unverified.
