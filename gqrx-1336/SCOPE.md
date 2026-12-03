# Scope and issue admission
Goal: one reviewable upstream contribution that solves #1336 and any demonstrably shared lifecycle defects. More lines or issues are not a quality metric. Never use Fixes for an issue without reproducer, causal explanation, regression and reviewable fix.

| Issue | State observed 2026-12-03 via GitHub API | Relationship | Decision |
|---|---|---|---|
| [#1336](https://github.com/gqrx-sdr/gqrx/issues/1336) | open | Primary basic TX support | Mandatory, human-authored implementation with AI assistance |
| [#1445](https://github.com/gqrx-sdr/gqrx/issues/1445) | open | SoapyRemote crashes on demod, WAV recording, UDP changes; shared graph teardown risk | Highest adjacent candidate; reproduce baseline and show same ownership/graph fix applies, else isolate |
| [#1467](https://github.com/gqrx-sdr/gqrx/issues/1467) | open | Save As silences RX, gain persistence defect; relevant to restoration/persistence | Conditional; reproduce both symptoms independently and prove shared state handling |
| [#1442](https://github.com/gqrx-sdr/gqrx/issues/1442) | open | Remote frequency offset question | Investigate expected Hamlib semantics; may be intended behavior, not confirmed bug |
| [#1461](https://github.com/gqrx-sdr/gqrx/issues/1461) | open | GNU Radio/UHD dependency crash on macOS | Compatibility watch; not claimable without root cause in Gqrx |
| [#1430](https://github.com/gqrx-sdr/gqrx/issues/1430) | open | gr-osmosdr/Boost build problem | Dependency watch; no automatic Gqrx fix |
| [#757](https://github.com/gqrx-sdr/gqrx/issues/757) | closed | Historical device release problem | Regression reference only; never claim closure |
| [#1429](https://github.com/gqrx-sdr/gqrx/issues/1429) | open | Windows audio enumeration | Defer unless unavoidable common cause |

#1445 already has competing PRs #1476, #1477, #1479, #1482, #1485, #1492, #1493 (public PR list); #1467 has a proposed #1471. Recheck live states before implementation. Do not copy competitor code. A shared graph boundary is a hypothesis, not proof of common root cause.

Admission gates: issue open; reproducible baseline; expected behavior grounded in upstream docs or maintainer; root cause demonstrated; overlaps same architectural change; regression before/after; no new mandatory dependency or unacceptable complexity; no duplicate merged fix; human reviewer understands implementation. Fail any gate => separate research or omit. Upstream may prefer separate PRs; record that decision rather than forcing unrelated changes. Optional CW, split, tones, LimeSDR and bladeRF deferred.
