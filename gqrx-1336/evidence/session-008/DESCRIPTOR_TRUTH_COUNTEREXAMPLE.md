# Descriptor truth counterexample

Date: 2026-12-03
Production code inspected: `aprashnasuraj2-dev/gqrx@379eeac99f4d815b2f49b1ade767048f727a7da3`

Verified source behavior:
1. `receiver::set_input_device(device)` writes `input_devstr = device` before attempting to construct the source.
2. It destroys/releases the previous source.
3. If `osmosdr::source::make(device)` throws, it stores the error, constructs Gqrx's dummy file source, reconnects the graph and later throws the original error.
4. The failure path does not clear or replace `input_devstr`.
5. Inside receiver.cpp the member is otherwise used only for old/new logging and the optional Airspy-kernel check; persistent configuration is separately held by MainWindow/QSettings.

Safety consequence:
A later TX path cannot treat `input_devstr` as evidence of the currently live RX hardware until this invariant is repaired. A supported TX descriptor can be stale while the live RX source is the dummy file source.

Related rate-state counterexample:
`receiver::set_input_rate()` may assign the requested rate into `d_input_rate` after the hardware setter returned zero/failed. PTT snapshot must compare actual source readback with the software graph rate and reject an inconsistent handoff.

This is source-code evidence. A dedicated runtime regression should still be added when the production fix lands.
