# Squash-ready review candidate provenance

## Purpose

The engineering branch intentionally preserves the complete investigation and hardening history. That history reached 168 commits ahead of upstream and is useful as forensic evidence, but it is not an ideal upstream review surface.

A separate review branch was therefore created without rewriting the engineering branch.

## Exact mapping

- Upstream base: `5f5c9afc6f4d27eabdc45dcf2d9c050781de5555`
- Engineering branch: `feature/gqrx-1336-tx-lifecycle`
- Engineering source SHA: `e8671bec7d8a73868ccd28ae87f0c801c99e60b5`
- Review branch: `review/gqrx-1336-tx-support`
- Review candidate SHA: `d0f2231dc6f358588d15ac81510b8e97e004dea2`
- Shared tree SHA: `8f2bbc05a03954c9781f1f22dc5e49afad22805e`
- Review candidate parent: `5f5c9afc6f4d27eabdc45dcf2d9c050781de5555`

The engineering and review commit trees were fetched independently and compared exactly; both resolve to the same tree SHA. The review commit contains the complete final engineering tree as one coherent commit on upstream master.

## Evidence rule

Tree equality is provenance evidence only. It does **not** allow exact-SHA CI claims to be transferred automatically.

The final upstream-review candidate must qualify on exact SHA `d0f2231dc6f358588d15ac81510b8e97e004dea2`.

Current exact review-candidate workflows:

- Production CI: `47088420799`
- Production Build: `47088420777`
- Foundation matrix + ASan/UBSan: `47090995177`
- RX handoff runtime: `47090995184`
- IQ topology runtime: `47090995208`
- Receiver descriptor runtime: `47092158296`
- WAV/UDP stream handoff runtime: `47092158303`

At creation time these were queued. Do not mark the review candidate software-qualified until raw exact-head logs are inspected.

## Submission gate

This branch is review-only preparation. No upstream PR, BountyHub submission, maintainer contact, or issue comment has been made. Meaningful human understanding/review/sign-off remains mandatory, and physical SDR validation remains pending/unverified.


## Latest review-tree mapping

After the WAV-active handoff safety fix, engineering `e8671bec7d8a73868ccd28ae87f0c801c99e60b5` and review `d0f2231dc6f358588d15ac81510b8e97e004dea2` independently resolve to the same tree `8f2bbc05a03954c9781f1f22dc5e49afad22805e`. The review commit remains a single commit directly on upstream `5f5c9afc6f4d27eabdc45dcf2d9c050781de5555`.
