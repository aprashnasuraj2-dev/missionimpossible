# Architecture V2 — qualified design direction, not yet production implementation

## Verified current architecture
At pinned base 5f5c9af, receiver owns one GNU Radio top block and the physical osmosdr::source. receiver::stop() stops/waits the graph but does not destroy the source. set_input_device() explicitly disconnects and destroys/recreates the source. set_demod() stops/waits the whole graph, disconnects all blocks, reconnects and restarts it. WAV/IQ/sniffer/audio paths also mutate the same top block.

This explains the architectural exposure behind #1445: ordinary DSP changes can stop or rewire the graph that directly owns a SoapyRemote transport. It does not prove every reported crash originates in Gqrx; before/after reproduction remains required.

## Boundary 1: RX transport isolation
Use a dedicated source transport graph:
    osmosdr::source -> bounded IQ bridge sink
and a DSP graph:
    bounded IQ bridge source -> existing decimation/FFT/demod/audio/record paths

Normal demod/recorder/sniffer rewiring then operates on the DSP graph without repeatedly stopping the remote hardware transport. The bridge is bounded and drop-oldest so a slow/restarting DSP consumer cannot cause unbounded memory growth or backpressure into remote transport. Clear the bridge on discontinuity boundaries so old samples do not replay.

This is a hypothesis until real Gqrx integration and #1445 qualification pass.

## Boundary 2: explicit half-duplex ownership
Source isolation does NOT make a half-duplex device safe for TX. PTT must explicitly stop the RX transport, disconnect and release the RX source object, acquire a TX sink for the same stable identity, configure/start it, then reverse the sequence on unkey.

State model:
    RX -> SWITCHING_TO_TX -> TX -> SWITCHING_TO_RX -> RX
Any uncertain teardown/reacquisition -> FAULT. FAULT denies re-key. Requested state and confirmed state are separate.

Failure rules:
- Failure before TX starts: best-effort RX recovery is allowed; report the primary error.
- TX start failure: stop/release any partially created sink before RX recovery.
- TX stop or TX release failure: do not claim RF-off; enter FAULT.
- RX reacquire/start failure after TX: enter FAULT; do not claim RX restored.
- Window close/device change/audio loss/remote disconnect must converge on the same cancellation/ownership controller.

## Device identity
gr-osmosdr sink_impl falls back to enumerating TX devices if no supported backend key is present. Therefore:
- Never pass empty/arbitrary RX strings directly to osmosdr::sink::make.
- Parse with osmosdr::device_t and require exactly one supported backend.
- HackRF: require serial-bearing hackrf=<id>; plain hackrf is ambiguous and denied.
- UHD: require stable serial/address selector sufficient to reacquire the same radio.
- Soapy Pluto: require soapy plus driver=plutosdr and stable URI/hostname/serial. Remove presentation/index-only fields from the normalized TX locator; soapy=N alone is denied.
- RX-only/file/unknown/multi-backend strings are not TX capable.

Mandatory target backends can stay within the existing gr-osmosdr dependency: native UHD and HackRF sinks plus generic Soapy sink for PlutoSDR. Hardware support still depends on how gr-osmosdr was built and which driver modules are installed.

## Bridge requirements
Prototype uses a mutex/condition-variable bounded circular buffer with drop-oldest semantics, clear(), resize(), dropped counter and stop wakeup. Production capacity must be time-derived from actual input rate and a documented latency budget, with hard byte/sample bounds. No arbitrary large FIFO.

Generation/epoch clearing is mandatory at graph reconfiguration and PTT boundaries. Mock/software tests can prove no application-queue replay; only hardware tests can prove driver/device buffers do not replay.

## TX DSP direction
Input: microphone/audio source or deterministic test source.
Modes: AM, USB, LSB, NFM only. Use stable GNU Radio blocks available in supported versions, explicit level limiting and rate conversion. No CW/tones/split initially.
Sink: osmosdr::sink configured with normalized exact identity.
TX off by default; controls hidden/disabled for unsupported or administratively disabled TX.

## Related issues
#1445 remains architecture-aligned.
#1467 is a small state/config defect, not the same transport root cause; include only if its tests and patch remain reviewably independent inside the same submission.
#1442 is not a bug and is excluded.

## Counterexamples that remain gates
- A passing mock sink does not prove the physical radio stopped transmitting.
- Source isolation can reduce SoapyRemote teardown but cannot grant half-duplex ownership.
- Successful osmosdr sink construction does not prove it selected the intended radio unless stable identity is verified.
- A bounded queue can still add latency up to its bound; capacity must be measured and justified.
- Successful base CI does not qualify candidate runtime behavior.
