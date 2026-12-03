# Session 008 receiver source handoff design

Date: 2026-12-03

This note records the implementation contract derived from the pinned/current Gqrx receiver code and gr-osmosdr API. It is design evidence, not a claim that the adapter has already been implemented or tested.

## Verified source facts

- `receiver::stop()` stops and waits the existing top block but keeps the `osmosdr::source::sptr` alive.
- For decimation 1, the ordinary DSP edge is `src -> iq_swap`. If IQ recording is active there is an additional direct `src -> iq_sink` edge.
- For decimation >=2, the only direct source edge is `src -> input_decim`; recorder and DSP edges are downstream of `input_decim`.
- Current `set_input_device()` explicitly destroys/recreates the source. On GNU Radio <3.8.2 it uses a temporary file source to work around GNU Radio issue #3184 before constructing the replacement.
- Existing device-facing receiver methods dereference `src`; therefore a null/detached source interval cannot safely race independent source/device mutations.
- The gr-osmosdr source API exposes readback for sample rate, center frequency, frequency correction, gain mode, named gain values, antenna and analog bandwidth. IQ-balance mode is maintained by Gqrx but has no corresponding source getter.
- Soapy source enumeration injects a `soapy=<index>` key and passes the resulting argument dictionary to `SoapySDR::Device::make`. This reinforces that the stored RX descriptor and the normalized stable TX locator serve different purposes; TX must not use the volatile index as identity.

## Transaction object

The receiver-side handoff should use caller-owned state equivalent to:

- configured RX descriptor;
- actual source sample-rate readback;
- actual source center-frequency readback;
- source frequency-correction readback;
- automatic/manual gain mode;
- if manual: every named gain-stage readback;
- current antenna, when non-empty;
- analog-bandwidth readback;
- Gqrx IQ-balance enabled flag;
- whether the receiver top block was running;
- current decimation;
- whether IQ recording is active.

No PTT snapshot is stored implicitly in the receiver after the call; the transition/runtime owner retains it for the epoch.

## Preflight

Snapshot all required values before `tx_transition` assigns a PTT owner or calls `stop_rx()`. Validate values for finite/range sanity. Getter/validation failure leaves RX untouched and is reported by `prepare_tx()`; it is not FAULT.

## Release algorithm

Precondition: the top block has already been stopped/waited and current decimation/recording topology still matches the snapshot.

1. If decimation >=2, disconnect `src -> input_decim`.
2. If decimation ==1, disconnect `src -> iq_swap`; if IQ recording is active also disconnect `src -> iq_sink`.
3. On GNU Radio >=3.8.2, reset the physical source pointer.
4. On GNU Radio <3.8.2, preserve Gqrx's #3184 close workaround. For decimation >=2 the existing `input_decim -> iq_swap` edge must be temporarily removed before attaching the dummy file source to `iq_swap`, then restored after the dummy source is stopped/disconnected. For decimation 1, the ordinary `iq_swap` input is already free. The direct IQ-recorder edge must remain detached so dummy samples are not written as physical-IQ data.
5. After release, no physical source is represented as owned by RX.

Any disconnect/workaround exception after release starts is ownership-uncertain and maps to the existing fail-closed transition path.

## Reacquire/restore algorithm

1. Revalidate snapshot invariants before any hardware factory call.
2. Construct a new `osmosdr::source` from the exact saved RX descriptor. Do not call ordinary `set_input_device()`, because its fallback dummy source could make a failed handback look operational.
3. Restore sample rate directly on the detached new source and read it back. Use that actual rate to update the receiver's software rate-dependent blocks without reissuing a permissive hardware setter.
4. Restore frequency correction, then center frequency, and verify readback.
5. Restore gain mode. If manual, replay saved named stages and verify each readback. If AGC was active, restore AGC and do not convert automatic gain readings into manual values.
6. Restore non-empty antenna and verify it.
7. Restore analog bandwidth and verify it.
8. Replay the Gqrx IQ-balance mode; gr-osmosdr supplies no mode getter, so this state can only be replayed, not hardware-readback-verified through the generic API.
9. Assign the configured source to the receiver, update cached actual rate/frequency values, then reconnect the source edges matching the unchanged decimation/IQ-recording topology.
10. `start_rx()` starts the graph only if the preflight snapshot said RX was running.

A failure after source construction is classified as uncertain rather than ordinary `not_acquired`; source destruction is attempted, but software cannot prove driver/device teardown from an exception alone.

## Readback comparison

Because the saved values were themselves actual device readbacks, restoring the same values should not require broad user-request tolerances. Use tight finite comparisons with an absolute floor only to absorb floating representation:

- sample rate / analog bandwidth: max(1 Hz, |saved| * 1e-9);
- center frequency: max(1 Hz, |saved| * 1e-9);
- frequency correction: 1e-6 ppm absolute;
- gain stage values: 1e-6 dB absolute;
- gain mode: exact boolean;
- antenna: exact string.

If a real supported device proves a wider deterministic quantization requirement, change the tolerance only from physical evidence; do not silently widen it to make tests pass.

## Concurrency boundary

During the detached interval, source selection, input rate, decimation, RF frequency, correction, gain/AGC, antenna, analog bandwidth, IQ balance and IQ-recording topology must be rejected or serialized. This is not optional defensive coding: several current receiver methods dereference `src` and several graph-mutating methods assume the ordinary source edge exists.

Software-only demod/filter/audio state can remain in the retained RX graph, but any decision to allow it during TX must be explicit and tested. The safest first integration is to serialize all receiver graph reconfiguration until RX has been reacquired.

## Test strategy

The adapter requires three evidence layers:

1. **Pure/fake transaction tests:** snapshot validation, exact restore order, readback mismatch, exception classification and unchanged-topology guards.
2. **Real software source runtime:** repeat release/reacquire on the deterministic file source, including decimation 1 with IQ recording and decimation >=2, proving graph restart and no stale/duplicate source edge. This is software lifecycle evidence only.
3. **Physical supported radios:** USRP/HackRF/Pluto exclusive ownership, same-device reacquisition, real settings preservation, T/R timing, driver queues and RF-off. This remains PENDING/UNVERIFIED until human hardware testing.


## Descriptor-truth and cached-state counterexamples

A source-code counterexample blocks using `input_devstr` as-is for PTT identity. `receiver::set_input_device()` assigns the requested string before source construction. If `osmosdr::source::make(device)` throws, the method creates Gqrx's dummy file source, reconnects it and then rethrows, but the member still names the failed requested device. Therefore the following state is possible without undefined behavior:

- persisted/requested descriptor: TX-capable radio A;
- `input_devstr`: still radio A;
- live `src`: dummy file source;
- caller was notified that source selection failed.

If PTT later normalizes `input_devstr`, it could acquire radio A for TX even though RX no longer owns radio A. That violates the same-device ownership invariant. The minimal receiver correction is to update `input_devstr` only after successful real source construction and clear it whenever the dummy fallback becomes the live source. The persistent user setting remains owned by MainWindow/QSettings and is unaffected.

A second counterexample exists for sample-rate truth. `receiver::set_input_rate()` catches a hardware setter failure or zero return and, for compatibility with historical/null-source behavior, assigns the requested value to `d_input_rate` so downstream DSP can continue. Consequently `d_input_rate` is not always proof of the actual hardware rate. PTT preflight must read `src->get_sample_rate()` and reject handoff when that actual rate materially disagrees with the software rate used by the retained RX graph. Reacquisition must likewise use verified readback before reconnecting the graph.

For center frequency, `set_rf_freq()` stores the request and calls `set_center_freq()` without immediate readback, while `get_rf_freq()` refreshes from the source. Handoff snapshot therefore uses the source readback and treats it as the value to preserve.


## Direct-source topology bug discovered during adapter qualification

Pinned/current receiver logic exposes a concrete graph inconsistency when IQ recording is active.

At decimation 1, the live source has:
- `src -> iq_swap`
- `src -> iq_sink` when IQ recording is active.

However, the current `set_input_device()` and `set_input_decim()` source-detach paths only disconnect `src -> iq_swap`. They do not detach the direct recorder edge before source destruction/topology change. Likewise, when decimation changes across the 1/<2 boundary, the recorder producer is not explicitly moved between `src` and `input_decim`.

Engineering consequence:
- a source-switch or decimation change during IQ recording can leave the recorder attached to the old source/topology;
- a TX release path that copied the same detach logic would be unsafe;
- source switching and TX handoff need one shared definition of the input-chain edges.

The preferred production refactor is a pair of internal receiver helpers that disconnect/reconnect the whole input chain for the current `d_decim` and `d_recording_iq` state. For decimation >=2 this includes `src -> input_decim`, `input_decim -> iq_swap`, and, when active, `input_decim -> iq_sink`. For decimation 1 it includes `src -> iq_swap` and, when active, `src -> iq_sink`.

The old GNU Radio <3.8.2 close workaround may temporarily bypass the decimator with a dummy source, but it must never feed the recorder. The recorder edge therefore remains detached during the workaround and is restored only when the real source/topology has been rebuilt.

Required regression:
1. start deterministic file RX at decimation 1;
2. start IQ recording;
3. switch source and verify recording continues from the new source;
4. change decimation to >=2 and back to 1 while recording, verifying graph continuity and file growth;
5. stop recording and prove clean shutdown;
6. repeat source release/reacquire once the TX handoff seam exists.

This remains software lifecycle evidence only; it does not validate RF hardware.
