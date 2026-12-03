# Superseded review candidate failure — 8613ea502998c77d4e290c9ace6451e05cf08718

Date: 2026-12-03

## Exact observed failure

Replacement review candidate `8613ea502998c77d4e290c9ace6451e05cf08718` fixed the prior GNU Radio test-header portability error. RX handoff run `47081938806`, job `144167847965`, checked out the exact SHA and progressed farther into the full Gqrx build.

The build then failed in production source:

```
src/applications/gqrx/mainwindow.cpp:1163:26:
error: no matching function for call to ‘DockRDS::setEnabled(bool)’

src/applications/gqrx/mainwindow.cpp:1182:26:
error: no matching function for call to ‘DockRDS::setEnabled(bool)’
```

The runtime harness did not execute.

## Diagnosis

`DockRDS` declares its own no-argument Qt slot:

```cpp
void setEnabled();
```

That declaration hides the inherited `QDockWidget/QWidget::setEnabled(bool)` overload during C++ name lookup. The TX suspend/resume code intended to disable and restore the entire RDS dock widget, not invoke the RDS decoder-control slot.

## Narrow correction

Engineering commit:

`838fe4ed40d5937937c88d32c31b9a3a3bd31a1d` — `fix(tx): qualify DockRDS widget enable calls`

Only the two demonstrated call sites changed:

```diff
-uiDockRDS->setEnabled(false);
+uiDockRDS->QDockWidget::setEnabled(false);

-uiDockRDS->setEnabled(true);
+uiDockRDS->QDockWidget::setEnabled(true);
```

No ownership, DSP, device-selection, or runtime-state-machine logic changed.

New squash-ready review candidate:

- review SHA: `9d54ce5232a75e854fbb569fa14b0c46b509b7cc`
- engineering SHA: `838fe4ed40d5937937c88d32c31b9a3a3bd31a1d`
- shared tree: `35d0211c232d6f4da3ab8bdbd8f870bcd8266fb3`
- upstream parent: `5f5c9afc6f4d27eabdc45dcf2d9c050781de5555`

Exact-head qualification restarted. No earlier result is promoted as final-candidate evidence.
