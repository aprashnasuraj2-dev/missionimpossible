# IQ transport bridge integration draft

Status: **unqualified draft**. The code in this directory is based on verified GNU Radio 3.8/3.10 lifecycle APIs, but it has not been compiled because the current execution container lacks GNU Radio/gr-osmosdr/Qt development headers. It must not be copied into the production branch until a real build is available.

## Intended graph split

Current:
    osmosdr::source -> [input decim] -> iq_swap -> ... all inside receiver::tb

Proposed:
    source_tb:
        osmosdr::source -> iq_transport_bridge::producer_sink()

    existing receiver::tb (DSP):
        iq_transport_bridge::consumer_source()
            -> [input decim]
            -> iq_swap
            -> FFT / DDC / demod / audio / record / UDP

Normal demod and recorder rewires continue to use receiver::tb. They no longer stop the remote hardware source transport.

## Minimal receiver changes

1. Add `gr::top_block_sptr source_tb`, `std::unique_ptr<iq_transport_bridge> input_bridge`, and retain `tb` as the DSP graph.
2. Constructor:
   - create both top blocks;
   - create the osmosdr source exactly as today;
   - size the bridge from a documented latency budget;
   - connect `src -> bridge.producer_sink()` in source_tb;
   - connect_all() starts with `bridge.consumer_source()` instead of `src`.
3. receiver::start():
   - start source_tb first;
   - then start tb;
   - if tb start throws/fails, stop source_tb and keep d_running false.
4. receiver::stop():
   - stop/wait tb first;
   - stop/wait source_tb second;
   - clear bridge;
   - keep the source object allocated (same behavior as current stop).
5. set_demod():
   - stop/wait only tb;
   - bridge consumer stop wakes promptly;
   - disconnect/reconnect DSP blocks;
   - tb start clears queue in bridge source start(), discarding stopped-period samples;
   - source_tb remains running.
6. set_input_device():
   - stop both graphs;
   - disconnect source_tb from old src;
   - destroy old source exactly as the current device-change path requires;
   - create new source, reconnect source_tb;
   - clear bridge;
   - restart source_tb then tb when previously running.
7. set_input_rate()/decimation:
   - operations that only change DSP may stop/restart tb;
   - any operation requiring source reconfiguration must serialize source_tb access;
   - bridge capacity is recomputed only after the effective hardware input rate is known.
8. IQ recording:
   - record from the DSP-side pre-processing point as today; never reconnect directly to the hardware source from tb after the split.
9. RDS and sniffer paths:
   - stop/reconfigure only tb.
10. PTT:
   - stop tb, then source_tb;
   - clear bridge;
   - disconnect and release src before creating TX sink;
   - on unkey, reacquire exact RX identity, reconnect/start source_tb, then start tb;
   - any uncertain release/reacquire enters FAULT.

## Capacity policy still unresolved

Do not use an arbitrary huge FIFO. Capacity must be:
    ceil(input_sample_rate * latency_budget_seconds)
with documented minimum/maximum sample and byte bounds. A 20 ms budget is a candidate for testing, not a committed value.

For complex<float>, bytes = samples * 8. Examples:
- 8 Msps * 20 ms = 160,000 samples ~= 1.22 MiB
- 20 Msps * 20 ms = 400,000 samples ~= 3.05 MiB

At 20 Msps, every extra 10 ms is ~1.53 MiB of IQ buffering. This is why capacity is a latency decision, not merely a memory decision.

## Required bridge qualification before production promotion

- GNU Radio 3.8 and 3.10 compile with Gqrx CMake.
- Start/stop the consumer graph repeatedly while producer graph remains live.
- Prove no pre-stop marker appears after consumer restart.
- Prove top_block::stop()/wait() completes within a predetermined timeout.
- Measure queue occupancy/drop counter and end-to-end latency.
- ASan/UBSan and TSan on the actual block paths.
- File/fixture producer test, then SoapyRemote reproduction for #1445.
- Confirm no RX recording/FFT/demod regression.


## Source activity / disconnect watchdog contract

The bridge exposes a monotonic `total_pushed()` counter. A watchdog compares producer progress, not queue size: queue size can be zero while a healthy consumer drains promptly, and can be non-zero after a producer has died.

No timeout is hard-coded in the bridge. A higher-level monitor supplies an observation interval and a backend-aware threshold derived from measured scheduler/device behavior. The watchdog is suspended during intentional PTT ownership transfer, device changes, shutdown and explicit source restart. Counter regression is treated as a new transport generation, not as liveness.

On confirmed starvation the controller marks RX transport unhealthy, stops claiming healthy RX state, serializes recovery through the same ownership controller used by PTT, catches backend exceptions, clears the bridge generation before DSP restart, and reports reacquisition failure instead of retry-looping indefinitely.

This creates an observable mechanism for #1110/#1070 qualification, but it is not a claimed fix until real disconnect behavior is reproduced and measured.
