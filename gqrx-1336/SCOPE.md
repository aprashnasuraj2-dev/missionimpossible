# Scope and issue admission

## Primary scope

Issue [#1336](https://github.com/gqrx-sdr/gqrx/issues/1336) is the implemented feature target: basic half-duplex TX support with AM, USB, LSB and NFM, explicit TX opt-in, session arming, GUI/keyboard/rigctl PTT, stable same-device identity, transactional RX/TX ownership, bounded audio handling, and fail-closed recovery.

Optional CW, split TX, CTCSS/DCS, LimeSDR and bladeRF enablement remain outside the implemented scope.

## Adjacent issue disposition

| Issue | Relationship | Decision |
|---|---|---|
| [#1445](https://github.com/gqrx-sdr/gqrx/issues/1445) | SoapyRemote lifecycle failure | Deferred. No fresh current-stack reproduction established a remaining Gqrx-owned shared root. |
| [#1467](https://github.com/gqrx-sdr/gqrx/issues/1467) | Save As/configuration migration defect | Reproduced independently but excluded because its root is configuration migration/reload rather than TX ownership. |
| [#1442](https://github.com/gqrx-sdr/gqrx/issues/1442) | Remote frequency semantics | Excluded after upstream discussion established intended receiver-frequency behavior. |
| [#1110](https://github.com/gqrx-sdr/gqrx/issues/1110) | Device disconnect lifecycle | Reference/watch item only. |
| [#1070](https://github.com/gqrx-sdr/gqrx/issues/1070) | rtl-tcp/device disconnect | Reference/watch item only. |
| [#890](https://github.com/gqrx-sdr/gqrx/issues/890) | UHD exception containment | Reference/watch item only. |
| [#1461](https://github.com/gqrx-sdr/gqrx/issues/1461) | macOS GNU Radio/UHD dependency crash | Compatibility watch only. |
| [#1430](https://github.com/gqrx-sdr/gqrx/issues/1430) | gr-osmosdr/Boost dependency | Compatibility watch only. |
| [#757](https://github.com/gqrx-sdr/gqrx/issues/757) | Historical device release problem | Historical regression reference only. |
| [#1429](https://github.com/gqrx-sdr/gqrx/issues/1429) | Windows audio enumeration | Deferred unless a common cause is demonstrated. |

## Admission rule

A related defect is admitted only when all of the following are demonstrated:

1. reproducible current behavior;
2. an evidence-backed causal explanation;
3. a shared root with the TX lifecycle or a necessary state-safety invariant;
4. a deterministic regression test;
5. no unrelated dependency or architecture expansion.

The implemented production scope therefore remains centered on #1336.
