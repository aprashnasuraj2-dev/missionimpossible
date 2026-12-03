# Scope and issue admission
Goal: one reviewable upstream contribution that solves #1336 and any demonstrably shared lifecycle defects. More lines or issues are not a quality metric. Never use Fixes for an issue without reproducer, causal explanation, regression and reviewable fix.

| Issue | State observed 2026-12-03 | Relationship | Decision |
|---|---|---|---|
| [#1336](https://github.com/gqrx-sdr/gqrx/issues/1336) | open | Primary basic TX support | Mandatory. Human must meaningfully contribute and understand implementation before submission. |
| [#1445](https://github.com/gqrx-sdr/gqrx/issues/1445) | open | SoapyRemote crashes on demod/WAV/UDP changes; current receiver reconfiguration stops or mutates the same top block that owns the remote source | Admitted for continued causal qualification. A source-transport/DSP boundary is now the leading architecture, but issue closure still requires a real/defensible reproducer and before/after regression evidence. |
| [#1467](https://github.com/gqrx-sdr/gqrx/issues/1467) | open | Save As can reload named demodulation through the legacy numeric path when configversion is absent; audio gain setter can fail to emit when slider value is unchanged | Root causes independently traced in upstream source. Conditional admission: include only if small, independently tested state-safety changes remain coherent with TX configuration work. |
| [#1442](https://github.com/gqrx-sdr/gqrx/issues/1442) | open | Remote F command changes receive frequency with a filter offset | REJECTED from combined scope. Maintainer explicitly confirmed F sets receiver frequency, not hardware frequency; reporter accepted the explanation. |
| [#1461](https://github.com/gqrx-sdr/gqrx/issues/1461) | open | GNU Radio/UHD dependency crash on macOS | Compatibility watch only. |
| [#1430](https://github.com/gqrx-sdr/gqrx/issues/1430) | open | gr-osmosdr/Boost dependency problem | Dependency watch only. |
| [#757](https://github.com/gqrx-sdr/gqrx/issues/757) | closed | Historical device release problem | Regression/reference evidence only; never claim closure. |
| [#1429](https://github.com/gqrx-sdr/gqrx/issues/1429) | open | Windows audio enumeration | Deferred unless a common cause is demonstrated. |

#1445 competing proposals #1476, #1477, #1479, #1482, #1485, #1492, #1493 were inspected only for public design claims/review state; no code was copied. #1467 has proposed #1471; its PR description was read after independent source tracing and is treated as corroboration, not implementation source.

Admission gates: issue open; expected behavior grounded in maintainer/project evidence; baseline/reproducer available; root cause demonstrated; overlaps the same architectural change or a necessary state-safety invariant; regression before/after; no merged duplicate; no extra mandatory dependency without strong reason; human reviewer understands the change. Fail any gate => omit or split. Upstream may request separate PRs; one combined PR is a goal, not permission to force unrelated fixes.

Optional CW, split, CTCSS/DCS, LimeSDR and bladeRF remain deferred.
