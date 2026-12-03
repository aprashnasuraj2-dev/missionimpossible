# Squash-ready review candidate provenance

## Purpose

The engineering branch intentionally preserves the complete investigation and hardening history. That history reached 168 commits ahead of upstream and is useful as forensic evidence, but it is not an ideal upstream review surface.

A separate review branch was therefore created without rewriting the engineering branch.

## Exact mapping

- Upstream base: `5f5c9afc6f4d27eabdc45dcf2d9c050781de5555`
- Engineering branch: `feature/gqrx-1336-tx-lifecycle`
- Engineering source SHA: `f82eca6ab06fcf4c69632767f49c62113727c402`
- Review branch: `review/gqrx-1336-tx-support`
- Review candidate SHA: `8613ea502998c77d4e290c9ace6451e05cf08718`
- Shared tree SHA: `86e1e125c01e884d115887745a3900a6c14ddede`
- Review candidate parent: `5f5c9afc6f4d27eabdc45dcf2d9c050781de5555`

The engineering and review commit trees were fetched independently and compared exactly; both resolve to the same tree SHA. The review commit contains the complete final engineering tree as one coherent commit on upstream master.

## Evidence rule

Tree equality is provenance evidence only. It does **not** allow exact-SHA CI claims to be transferred automatically.

The final upstream-review candidate must qualify on exact SHA `8613ea502998c77d4e290c9ace6451e05cf08718`.

Current exact review-candidate workflows:

- Production CI: `47081860699`
- Production Build: `47081860630`
- Foundation matrix + ASan/UBSan: `47081938824`
- RX handoff runtime: `47081938806`
- IQ topology runtime: `47081938968`
- Receiver descriptor runtime: `47081938837`
- WAV/UDP stream handoff runtime: `47081938879`

At creation time these were queued. Do not mark the review candidate software-qualified until raw exact-head logs are inspected.

## Submission gate

This branch is review-only preparation. No upstream PR, BountyHub submission, maintainer contact, or issue comment has been made. Meaningful human understanding/review/sign-off remains mandatory, and physical SDR validation remains pending/unverified.
