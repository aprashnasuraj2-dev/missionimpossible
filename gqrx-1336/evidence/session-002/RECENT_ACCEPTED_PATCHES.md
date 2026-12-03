# Recent accepted-patch audit — 2026-12-03

Repository: `gqrx-sdr/gqrx`.
Purpose: establish observed upstream merge/review norms before preparing a large TX contribution.

| PR | Merge date | Author | Changed files | Diff size | Formal reviews | Relevant maintainer behavior |
|---:|---|---|---|---:|---:|---|
|1473 Update CI|2026-10-27|argilo|.github/workflows/build.yml; .github/workflows/ci.yml|+31/-26|0|argilo identified an upstream runner-image failure, waited, then applied the suggested workaround and merged after CI passed.|
|1459 invalid FFT/waterfall range fallback|2026-08-06|argilo|resources/news.txt; src/qtgui/plotter.cpp|+9/-2|0|Narrow two-file behavior fix.|
|1447 AppStream metadata update|2026-03-13|AsciiWolf|dk.gqrx.gqrx.appdata.xml|+0/-4|0|Single-file metadata-only merge.|
|1444 metadata small fixes|2026-01-05|ghost|.github/workflows/ci.yml; dk.gqrx.gqrx.appdata.xml|+3/-2|0|argilo reported validation incompatibility on older Ubuntu and held merge while CI issues were unresolved.|

Facts:
- These sampled accepted changes are small and scoped.
- #1473 and #1444 show maintainer willingness to block merge on CI/validation ambiguity rather than reinterpret failures away.
- No formal review objects were present in this sample, so absence of formal review on competing TX PRs is not by itself evidence of rejection.

Inference:
- A TX change will be much larger than these sampled merges, increasing review cost materially.
- Strong subsystem boundaries, a clean validation ledger, and avoiding unrelated #1445/#1467 changes are therefore strategically important.

Counterexample:
- The sample does not prove upstream rejects large PRs; it only shows recent accepted work was narrow and CI-conscious. A large cohesive feature can still be appropriate if its architecture and evidence justify the size.
