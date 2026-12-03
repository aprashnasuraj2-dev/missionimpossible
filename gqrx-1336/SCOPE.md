# Scope and issue admission
Goal: one reviewable upstream contribution that solves #1336 and any demonstrably shared lifecycle defects. More lines or issues are not a quality metric. Never use Fixes for an issue without reproducer, causal explanation, regression and reviewable fix.

| Issue | State observed 2026-12-03 | Relationship | Decision |
|---|---|---|---|
| [#1336](https://github.com/gqrx-sdr/gqrx/issues/1336) | open | Primary basic TX support | Mandatory. Human must meaningfully contribute and understand implementation before submission. |
| [#1445](https://github.com/gqrx-sdr/gqrx/issues/1445) | open | SoapyRemote crashes on demod/WAV/UDP changes; teardown overlaps receiver lifecycle, but the reported abort now has an upstream transport fix | DEFERRED from combined PR. Third-party software-only evidence reports the original abort on SoapyRemote 0.5.3 and survival on 0.5.4 after merged SoapyRemote #112; AsciiWolf states it is unclear whether Gqrx still needs a change. Re-admit only after fresh current-stack Gqrx reproduction plus shared-root evidence. |
| [#1467](https://github.com/gqrx-sdr/gqrx/issues/1467) | open | Save As state/config bug | REPRODUCED but EXCLUDED from combined PR. Run 47038060823 reproduces the missing-configversion + live USB/2700 + Save As transition to OFF/0. The root is configuration migration/reload, not TX ownership/transport, and focused PR #1471 already exists. |
| [#1110](https://github.com/gqrx-sdr/gqrx/issues/1110) | open | Sudden device disconnection leaves source stalled; issue discussion explicitly notes current nonblocking whole-flowgraph lifecycle cannot distinguish source termination from user stops | Candidate lifecycle regression: bridge producer activity counter can detect starvation independently of DSP stop/reconfigure. No closure claim without reproduction/recovery evidence. |
| [#1070](https://github.com/gqrx-sdr/gqrx/issues/1070) | open | rtl-tcp/device disconnect freezes or crashes | Candidate lifecycle regression: qualify only if the same transport boundary/watchdog prevents or cleanly surfaces the failure. Backend process-terminating exceptions may remain outside Gqrx control. |
| [#890](https://github.com/gqrx-sdr/gqrx/issues/890) | open | UHD exceptions escaping Qt event handlers | Watch item for TX error containment; do not claim same root cause unless driver exceptions are reproduced and caught at the controller boundary. |
| [#1442](https://github.com/gqrx-sdr/gqrx/issues/1442) | open | Remote F command changes receive frequency with a filter offset | REJECTED from combined scope. Maintainer explicitly confirmed F sets receiver frequency, not hardware frequency; reporter accepted the explanation. |
| [#1461](https://github.com/gqrx-sdr/gqrx/issues/1461) | open | GNU Radio/UHD dependency crash on macOS | Compatibility watch only. |
| [#1430](https://github.com/gqrx-sdr/gqrx/issues/1430) | open | gr-osmosdr/Boost dependency problem | Dependency watch only. |
| [#757](https://github.com/gqrx-sdr/gqrx/issues/757) | closed | Historical device release problem | Regression/reference evidence only; never claim closure. |
| [#1429](https://github.com/gqrx-sdr/gqrx/issues/1429) | open | Windows audio enumeration | Deferred unless a common cause is demonstrated. |

#1445 competing proposals #1476, #1477, #1479, #1482, #1485, #1492, #1493 were inspected only for public design claims/review state; no code was copied. #1467 has proposed #1471; its PR description was read after independent source tracing and is treated as corroboration, not implementation source.

Admission gates: issue open; expected behavior grounded in maintainer/project evidence; baseline/reproducer available; root cause demonstrated; overlaps the same architectural change or a necessary state-safety invariant; regression before/after; no merged duplicate; no extra mandatory dependency without strong reason; human reviewer understands the change. Fail any gate => omit or split. Upstream may request separate PRs; one combined PR is a goal, not permission to force unrelated fixes.

Optional CW, split, CTCSS/DCS, LimeSDR and bladeRF remain deferred.


## Session 002 admission closure

The three explicitly requested adjacent issues now have evidence-backed disposition:
- #1445: DEFERRED. No fresh current-stack Gqrx + SoapyRemote/RSPdx reproduction was available; historical third-party reports indicate newer SoapyRemote may contain the original abort. No common-root closure claim.
- #1467: REPRODUCED but EXCLUDED. Exact software reproducer exists in run 47038060823, but root cause is independent configuration migration/reload and focused PR #1471 already covers it.
- #1442: REJECTED as intended semantics based on maintainer explanation.

Therefore the combined production PR remains centered on #1336 unless a later independently reproduced defect proves a necessary shared root with the same TX ownership change.
