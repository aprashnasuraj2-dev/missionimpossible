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

## TX modulation graph direction

Audio input is 48 kHz mono from `gr::audio::source`, with normalized microphone gain and explicit 300-3000 Hz voice conditioning before modulation. The final graph must use APIs common to GNU Radio 3.8 and 3.10.

AM: conditioned audio is limited to [-1,1]; the initial envelope target is `(1 + 0.5 * audio) / 1.5`; convert to complex baseband with zero Q, then complex-resample to the sink rate. Candidate acceptance: modulation depth 0.50 +/- 0.01 for a deterministic 1 kHz full-scale tone, complex peak <=1.001, and upper/lower AM sideband powers within 0.2 dB after transient removal.

USB/LSB: use a 257-tap Hamming `gr::filter::hilbert_fc` at 48 kHz. USB uses the analytic orientation verified by measured tone polarity; LSB uses conjugation/sign reversal rather than a second independent filter. Independent reproduction of GNU Radio firdes Hilbert math predicts 47.846621 dB worst image rejection over 300-3000 Hz, so the predeclared candidate floor is >=40 dB opposite-sideband rejection at 300, 1000 and 3000 Hz and >=40 dB residual-carrier suppression. If actual polarity differs, fix orientation rather than weakening the metric.

NFM: voice conditioning and limiting, then 75 us pre-emphasis compatible with GNU Radio historical nbfm_tx and Gqrx receiver defaults. `frequency_modulator_fc` sensitivity is `2*pi*5000/quad_rate`. Candidate acceptance: 1 kHz tone at 0.5 normalized level produces 2500 Hz peak deviation within +/-1%, complex magnitude ripple <=0.1%, and 99% occupied bandwidth is measured and reported. The initial software compatibility guard is <=20 kHz for 5 kHz maximum deviation and 3 kHz voice bandwidth; this is not a regulatory emission-mask claim.

All modes use deterministic vector/file sources in tests, reject invalid rate/gain/mode before any RF-capable sink starts, and do not rely on microphone or physical hardware for DSP correctness tests.


## Session 002 scope correction
The transport-isolation architecture remains technically useful for reducing unnecessary source teardown and for future #1110/#1070 qualification, but it is no longer evidence by itself for claiming #1445. The reported #1445 abort has third-party evidence of being contained by newer SoapyRemote; therefore #1445 is deferred unless a fresh current-stack Gqrx reproducer demonstrates a remaining failure owned by Gqrx and a before/after regression proves this architecture fixes it.


## GNU Radio compatibility floor
The implementation target is the common GNU Radio 3.8.1 / 3.10.9 API surface proven by the upstream baseline matrix. Block factory return types must not hard-code the 3.10 `std::shared_ptr` representation. Rational resampling must follow Gqrx's existing pre-3.9 / 3.9+ guard pattern. See `evidence/session-006/GNURADIO_COMPATIBILITY.md`.


## Baseline closure and architecture simplification

Run `47038060823` closes the software RX baseline on the exact pin. File-backed source replacement A→B→A completed with distinct expected FFT signatures, while recording, UDP and remote state paths also ran successfully. This is a counterexample to treating ordinary source replacement itself as proven broken.

Accordingly, Boundary 1 (the bounded RX transport bridge) is no longer a prerequisite for #1336. It remains a possible future design for independently reproduced disconnect/SoapyRemote problems, but retaining it in the TX PR without a consumer would increase state, buffering and review surface without evidence-backed benefit. The current production foundation `bounded_sample_queue.h` should therefore be removed before the final TX implementation unless a concrete integration requirement emerges.

For #1336, the narrower architecture is:
1. preserve the existing RX flowgraph while RX owns the selected hardware;
2. on qualified PTT, serialize the transition, stop/wait RX and release the RX source/device object;
3. acquire an osmosdr TX sink using a fail-closed construction descriptor tied to the same stable hardware identity;
4. run the TX graph and report TX only after sink start succeeds;
5. on unkey, stop and release TX, then reacquire/reconfigure/restart RX;
6. any exception or uncertain teardown/reacquisition enters FAULT and denies re-key.

This direction matches contest-sdr's separate RX/TX ownership pattern at the architectural level only. Device-specific settling/padding remains a physical-qualification variable. No universal 50 ms sleep or historical zero-padding length is promoted into Gqrx from that project.


## Exact ownership boundary from pinned receiver and gr-osmosdr

Pinned Gqrx keeps `src` as a long-lived `osmosdr::source::sptr`. `receiver::stop()` stops and waits for the top block but does not reset that pointer, so it cannot establish exclusive TX ownership by itself. The current `set_input_device()` path demonstrates the release sequence already known to work in Gqrx: stop/wait if running, disconnect the source edge(s), then reset the source pointer on GNU Radio >=3.8.2 before constructing a replacement source.

The TX side has a dangerous convenience fallback that must remain unreachable. `osmosdr::sink::make(args)` parses the argument list and checks for a recognized sink backend key. If none is found, `sink_impl` enumerates all compiled sink implementations and appends the first discovered transmitter. Consequently, descriptor validation is a safety boundary, not cosmetic validation: empty, unsupported, malformed, and mixed-backend strings must fail before sink construction.

Gqrx discovery gives us a better input than labels. `CIoConfig` calls `osmosdr::device::find()`, removes only the presentation `label`, serializes the remaining key/value address and stores that string as `input/device`. UHD discovery includes UHD's returned device address and label; HackRF's backend resolves selectors longer than one character as serial suffixes; Soapy enumeration exports the driver's kwargs and adds a volatile `soapy=<index>`. For supported Soapy Pluto devices, normalization must discard the volatile index value while retaining stable driver plus URI/hostname/serial selectors.

Descriptor qualification must consider the entire known source-backend namespace. A string that combines `rtl` or another RX-only marker with `hackrf`, `uhd` or `soapy` is not a trustworthy statement that RX and TX refer to one physical device and is therefore denied.


## RX hardware-state snapshot for transactional PTT handback

Pinned `receiver` keeps only part of the device-facing state in members. The underlying `osmosdr::source` API supplies the missing getters needed for a same-device handback: sample rate, center frequency, frequency correction, gain mode, named gain values, current antenna and analog bandwidth.

A TX-specific release/reacquire path must therefore snapshot hardware state immediately before source reset. The intended restore order is:
1. construct the exact saved RX descriptor while the source edge is detached;
2. restore sample rate first; `receiver::set_input_rate()` is usable while detached because it operates on `src` and the downstream rate-dependent blocks, not on the source edge;
3. restore frequency correction and RF center frequency;
4. restore gain state: if manual gain was active, replay named gain stages and keep manual mode; if AGC was active, restore AGC rather than replaying instantaneous automatic gain readings as manual settings;
5. restore antenna and analog bandwidth where represented by the source API;
6. reconnect the source to the existing downstream chain;
7. restart the graph only if it was running before PTT.

Failure to construct the source or to restore a required state is not equivalent to ordinary user device-switch fallback. The TX handback must report failure/uncertain ownership to the transition controller and enter FAULT; it must not substitute Gqrx's dummy file source and call RX restored. Software DSP state (decimation, DC/IQ correction, demodulator, recording/UDP topology) remains in the existing receiver graph and should survive the detached interval, but that preservation still requires deterministic PTT tests once the lifecycle adapter exists.


## Source-edge completeness and TX epoch isolation addendum

A second source edge exists when I/Q recording is active. `receiver::start_iq_recording()` connects the recorder after `input_decim` when decimation >=2, but connects `src` directly to `iq_sink` when decimation is 1. The ordinary `set_input_device()` replacement path disconnects the DSP source edge but does not explicitly disconnect that direct recorder edge. A TX ownership handoff must not assume `src.reset()` releases the hardware until every edge retaining the real source has been detached. For decimation 1 with I/Q recording, both `src -> iq_swap` and `src -> iq_sink` must be removed before reset, then restored after successful RX reacquisition. For decimation >=2, `src -> input_decim` is the only real-source edge; the downstream `input_decim -> iq_sink` edge can remain intact.

Software epoch isolation should prefer graph lifetime over another persistent audio queue. A fresh TX top block/baseband chain for each successful key transition gives each PTT epoch a fresh modulator and resampler history. The unkey path must append the explicit DSP drain budget before stopping that graph; destroying the graph after drain prevents software filter history from being reused by a later epoch. A deterministic regression must key two distinct software bursts and prove the second burst is byte/sample-equivalent to an independently fresh second burst. This proves software-side stale-state isolation only; driver/device buffers still require physical validation and any device-specific padding remains outside the generic DSP contract.


## Session 008 preflight and owned-sink integration

The ownership state machine now has a side-effect-free `prepare_tx()` boundary before it assigns a PTT owner or enters SWITCHING_TO_TX. This boundary is the correct place to validate the requested TX settings/descriptor and capture the current RX hardware-state snapshot. A preflight failure is a rejected key request while RX remains authoritative; it is not a hardware-uncertainty FAULT. Once `stop_rx()` begins, failures are treated with the existing fail-closed transition rules because graph/hardware state may have changed.

The TX sink boundary now exposes the GNU Radio block held by the already-qualified `tx_sink_session`. Runtime graph construction must use that exact block. Opening a second sink for graph wiring would defeat the identity and post-open validation already performed by the session and could select or own a different physical transmitter.

The next receiver adapter must keep snapshot, detach, reset, reconstruct, restore, reconnect and optional restart as one transactional handoff. Snapshot reads occur during preflight. Reacquisition must verify actual restored values rather than assuming setter requests were accepted. In particular, the ordinary `receiver::set_input_rate()` compatibility fallback that substitutes the requested rate after a failed hardware setter is not sufficient evidence for PTT handback; the adapter must compare device readback before reporting acquisition success.
