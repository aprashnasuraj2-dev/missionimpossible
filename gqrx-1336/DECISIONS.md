# Decisions
D001 Records/evidence in missionimpossible/gqrx-1336; production only in fork. User direction.
D002 Pin exact base and tree, rebase only with explicit requalification.
D003 Exact upstream base 5f5c9af has successful upstream CI across Linux Qt5/Qt6 audio backends, macOS and Windows. Local dependency-equipped Gqrx build remains unavailable; distinguish external exact-base build evidence from local testing.
D004 Separate software and physical evidence; never infer physical RF-off from software state.
D005 TX identity is fail-closed. osmosdr::sink::make must never receive an empty/ambiguous device string because gr-osmosdr otherwise enumerates and can select the first TX-capable device.
D006 Architecture V2 uses two boundaries: (a) source-transport isolation from normal RX DSP rewiring to address #1445-class transport teardown; (b) explicit release/reacquire of the physical RX/TX device for half-duplex PTT. Source isolation alone does not solve HackRF ownership.
D007 Optional features deferred; breadth means coherent issue closure, not feature bloat.
D008 No fabricated author identity, DCO, tests, timing, hardware results or review comments.
D009 If TX stop/release or RX reacquisition is uncertain, enter FAULT/lockout rather than report RX restored. A software state is not proof of RF-off.
D010 Eligibility unresolved; AI assistance must be disclosed and a human must make meaningful engineering contribution, understand the final diff and perform any personal sign-off.
D011 #1445 remains the strongest adjacent candidate. #1467 has independently traced state/config defects but is conditional. #1442 is explicitly rejected from scope as intended behavior per maintainer.
D012 Preserve other missionimpossible projects; additive project directory and one project-specific workflow only.
D013 Public repo: publish no credentials/private device identifiers; retain provenance and hashes.
D014 No PR/comment/claim and no over-the-air physical testing by this agent.
D015 Do not copy competing PR code. Public approaches may identify failure modes, but implementation is derived from upstream/project APIs and independently tested.
D016 Do not hard-code contest-sdr device-specific silence padding (HackRF 20 symbols, bladeRF 5, LimeSDR 80; USRP/Pluto none in that historical code). Treat these as historical validation variables, not portable constants.
D017 Keep Gqrx's existing gr-osmosdr dependency model for TX if feasible: native UHD/HackRF sinks and generic Soapy sink can cover mandatory families. Avoid adding GNU Radio Soapy as a hard dependency solely for TX.
D018 Stable TX identity must survive release/reacquire. Native HackRF must have a serial-bearing selector; UHD must have a stable serial/address selector; Soapy Pluto must have driver=plutosdr plus a stable locator such as URI/hostname/serial. Enumeration index alone (soapy=N) is insufficient.
D019 Ring-buffer/state-machine prototype results are architecture evidence only. They do not qualify production Gqrx paths.
D020 The #1467 value gain=-60 is the slider's internal tenths-of-dB representation of -6.0 dB; serialization itself is not the defect. The relevant defect is state application when QSlider::setValue does not emit because the requested value equals the current value.

D021 The generic bounded queue retains drain-capable semantics. An attempted change that made running=false take precedence over buffered data caused a consumer-drain deadlock in local testing. Stale-sample suppression therefore belongs at the bridge boundary: the GNU Radio source checks stop state after wake/copy, returns WORK_DONE without publishing copied samples, and clears the queue on next start.
D022 Keep source-transport isolation narrowly scoped: existing receiver::tb remains the DSP graph; a new source_tb owns only osmosdr::source -> bridge sink. This minimizes the ~120 existing tb operations that need semantic changes.
D023 Use GNU Radio gr::audio::source for TX microphone input because its factory API is stable on GNU Radio 3.8 and 3.10 and gr-audio is already a required Gqrx component. Do not base new TX on the unused custom pa_source without separately repairing its fixed-buffer/channel behavior.

D024 Exclude #1467 from the combined PR while focused PR #1471 remains open and mergeable; we independently confirmed its root cause, but duplicating unrelated state fixes would weaken reviewability.
D025 Add #1110/#1070 only as candidate lifecycle regressions. The bridge's monotonic producer counter can distinguish source starvation from an intentionally stopped DSP consumer; actual disconnect recovery still requires reproduction and may be backend-limited.
D026 PTT ownership is explicit and requester-scoped. Same-owner repeated key/unkey requests are idempotent; different requesters cannot steal or release an active PTT owner. Fault state retains owner identity to prevent a second requester from taking over uncertain hardware state.
D027 Remote rigctl PTT must not execute blocking device transitions on the Qt UI thread. A future controller must serialize transitions on a worker and correlate deferred command responses with requester IDs; disconnect of the owning requester triggers unkey/cancellation policy.

D028 TX sink locators are normalized to a minimal stable identity before any future osmosdr::sink::make call: UHD keeps only uhd + serial/addr; HackRF keeps only hackrf serial selector; Soapy Pluto keeps soapy + normalized driver=plutosdr + stable URI/hostname/serial keys. Enumeration indices and RX-only tuning/buffer/subdevice arguments are not forwarded.

D029 Fix DSP test contracts before implementation. Initial software oracle uses AM depth 0.5, voice passband 300-3000 Hz, NFM full-scale deviation 5 kHz, 75 us FM pre-emphasis, and normalized full-scale complex output. These are initial compatibility defaults, not regulatory claims or hardware measurements.
D030 Treat the UI control as TX gain, not calibrated TX power, because gr-osmosdr exposes frontend gain in dB rather than watts. Hamlib RFPOWER 0..1 may map to the device-reported gain range, with the sink's returned actual dB value treated as authoritative.
D031 Shared tx_settings validates finite frequency/rates, normalized MICGAIN/TX gain, audio/voice Nyquist constraints and NFM Carson-rule sample-rate feasibility before any future sink start. Hardware frequency/rate limits still come from the selected sink and must be checked separately.

D032 Supersede D011 for #1445 scope: defer #1445 from the combined TX PR until a fresh Gqrx reproduction on the current SoapyRemote stack demonstrates a remaining Gqrx-owned failure and common root cause. Historical architectural overlap alone is insufficient to claim closure after merged SoapyRemote fixes #112/#113.

D033 Clarify/supersede D028 representation: stable device identity and osmosdr sink-construction arguments are distinct objects. The stable key must exclude reorder-prone enumeration indices and cosmetic settings. The construction descriptor must still contain an explicit backend marker (uhd/hackrf/soapy) plus the stable locator so gr-osmosdr cannot enter its no-device fallback path. In particular, a Pluto identity string of only driver=plutosdr,uri/hostname=... is NOT safe to pass directly to osmosdr::sink::make because gr-osmosdr 0.2.0 recognizes the Soapy backend by presence of the 'soapy' key.


D034 Exact pinned baseline runtime is now software-qualified by hosted run 47038060823: file-backed RX, remote state, IQ/WAV recording, UDP, A→B→A source replacement/FFT, Save As controls and clean shutdown all executed successfully. This is software evidence only and does not relax any physical SDR gate.

D035 #1467 is directly reproduced on the pinned baseline when the actual legacy trigger is present: missing configversion + live USB/2700 + Save As changes demodulation to OFF/0. A configversion=4 control preserves state. Keep #1467 excluded from the combined TX PR because its root is configuration migration/reload, not TX ownership/transport, and focused PR #1471 already exists.

D036 Do not require RX source-transport isolation for the #1336 production path without new evidence. Current pinned RX survives deterministic A→B→A source replacement, and #1445 is not reproduced on a current SoapyRemote stack. The bounded queue/source-isolation foundation is therefore removable from the final TX diff if actual TX integration does not need it. Historical architecture overlap is not sufficient reason to retain dead complexity.

D037 The preferred #1336 half-duplex direction remains an explicit separate TX flowgraph plus release/reacquire of the selected RX device, with one serialized ownership controller. contest-sdr supports this as historical architecture evidence, but its fixed 50 ms sleeps and per-device padding values are not qualified Gqrx constants and must not be copied as universal policy.


D038 Receiver stop is not hardware release. On the pinned tree, `receiver::stop()` only executes GNU Radio `stop(); wait()` and leaves the `osmosdr::source::sptr src` alive. The existing source-close mechanism is inside `set_input_device()`: disconnect source edges and, for GNU Radio >=3.8.2, `src.reset()`. TX ownership handoff must therefore use an explicit source release/reacquire primitive rather than treating graph stop as device release.

D039 Never call `osmosdr::sink::make()` with an empty or unrecognized backend descriptor. Current gr-osmosdr `sink_impl` checks whether any known sink backend key is present; if none is present, it enumerates supported TX backends and appends the first discovered device. A Gqrx TX factory must make that fallback path structurally unreachable.

D040 Device discovery already preserves machine identity separately from UI labels. `CIoConfig` gets `osmosdr::device::find()`, removes only `label`, serializes the remaining device address, exposes it as `input/device`, and saves the exact edit text. TX qualification may therefore parse the actual configured RX descriptor; it must not infer identity from the display label.

D041 Fail closed on mixed backend markers across the full RX backend namespace, not only multiple sink-capable markers. A descriptor containing an RX-only marker plus a TX-capable marker (for example `rtl=0,hackrf=<serial>`) is ambiguous and must be denied even though gr-osmosdr's sink selection could choose the TX-capable key.


D042 Keep the qualified AM/USB/LSB/NFM modulation domain at 48 kHz and perform device-rate conversion on complex baseband after modulation. The 257-tap Hilbert software measurements meet the 300 Hz SSB edge at 48 kHz; moving the same filter directly to MHz-class rates would not preserve that qualification.

D043 A green finite-source resampler test is not proof of burst completeness. Run 47044414830 showed a concrete 96 kHz counterexample: 9,600 input audio samples imply 19,200 output samples at 2× rate, but the finite GNU Radio graph produced 16,384 before completion, a 2,816-sample / 14.67% deficit. PTT teardown must therefore implement an explicit bounded drain/flush phase and measure epoch boundaries; GNU Radio graph stop/wait is not treated as a resampler flush.

D044 TX burst completion is an explicit software protocol, not a side effect of GNU Radio stop/wait. The qualified TX-local PFB uses output_multiple(1); the drain budget displaces all 257 SSB Hilbert-history samples, adds the PFB filter history when present, and tests an end marker that must survive past the nominal payload boundary before the graph returns to zero. Driver/device buffering is outside this software proof.

D045 Treat a sink open/configuration failure according to what software can actually prove. A validation/identity failure before factory open is not_acquired; any constructor/configuration failure after hardware may have been touched is uncertain and must drive the transition controller to fail closed. Dropping a software sink handle is necessary cleanup, not proof of RF-off.

D046 A TX sink must be built from the normalized explicit construction descriptor only. The requested rate/frequency/gain are not authoritative after configuration: software must validate the actual returned sample rate/frequency/gain, revalidate modulation against the actual rate, require manual gain and a finite ordered gain range, and preserve uncertainty on post-open failures.

D047 For PTT epoch isolation, prefer lifetime isolation over persistent queues: create a fresh audio/gate/baseband/sink graph per successful key, drain it explicitly on unkey, and destroy it after drain. A later epoch must be tested against an independently fresh graph. This proves software stale-state isolation only; device/driver queues remain hardware-validation concerns.

D048 RX hardware release must detach every edge retaining the osmosdr source before src.reset(). In particular, with decimation=1 and IQ recording active, both src->iq_swap and src->iq_sink retain the real source. With decimation>=2, src->input_decim is the only source edge and the downstream input_decim->iq_sink edge may remain. A half-duplex handoff that disconnects only the ordinary DSP edge can falsely claim release.


D049 Do not use GNU Radio's generic selector as the portable microphone-to-zero dekey primitive. In GNU Radio 3.8.1 the selector forecast requires input for every connected input, while the GNU Radio 3.10.9 implementation forecasts only the selected input. A dead/stalled microphone can therefore prevent the 3.8 selector from producing an otherwise available zero tail. Keep dekey tail generation inside the TX-specific bounded epoch source.

D050 Do not interpret `gr::audio::source(..., ok_to_block=false)` as a universal bounded-shutdown guarantee. The inspected PortAudio source honors the flag by returning when insufficient samples are ready, but the inspected ALSA source in GNU Radio 3.8.1 and 3.10.9 still calls blocking `snd_pcm_readi`. Audio capture teardown and RF-tail completion must therefore be decoupled, and physical/backend teardown timing remains unverified.

D051 A software epoch proof is not a hardware stale-buffer proof. Fresh `tx_audio_epoch_state` plus a fresh DSP graph per successful key transition is sufficient to exclude reuse of Gqrx-owned audio/filter history. Driver queues, device FIFOs, hardware-specific start/end padding and RF-off still require device-specific physical validation; no generic contest-sdr padding constant is promoted into Gqrx.


D052 PTT preflight is side-effect-free and precedes ownership mutation. TX settings/device identity validation and the RX hardware-state snapshot may fail or throw while RX is still healthy; those failures must leave the controller in RX with no PTT owner and must not call stop/release operations. Sticky FAULT is reserved for failures after a transition may have changed graph or hardware ownership.

D053 The runtime TX graph must connect to the exact sink object already acquired and validated by `tx_sink_session`; it must not call a second sink factory or rediscover hardware. Expose the session-owned gr-osmosdr sink as a GNU Radio block only for graph wiring, while lifetime remains owned by the session.


D054 RX handback state is explicit caller-owned transaction data, not hidden persistent receiver state. Preflight snapshots the exact configured descriptor, actual sample rate, actual center frequency, frequency correction, gain mode and manual named-stage gains, antenna, analog bandwidth, IQ-balance mode, run state, decimation and IQ-recording state. Source release/reacquire may proceed only while the decimation/recording topology still matches that snapshot.

D055 While the physical RX source is detached, device/source-mutating receiver operations must be serialized or rejected by the same transition owner. Existing receiver methods assume `src` is non-null, so a production PTT path must not expose a detached interval while independent UI/RPC source changes can run. Demod/filter/audio policy may be handled separately, but source selection/rate/frequency/correction/gain/antenna/bandwidth/IQ-balance/decimation/IQ-recording mutations cannot race the handoff.

D056 RX reacquisition is strict and transactional. Construct the exact saved descriptor without the ordinary `set_input_device()` dummy-source fallback, restore hardware settings before reconnecting the source, verify device readback against the preflight snapshot, then reconnect the saved source-edge topology. Any post-construction failure is ownership-uncertain and must fail closed. The pre-3.8.2 dummy-source sequence is permitted only as Gqrx's historical device-close workaround during release; it is never evidence that the original RX device was restored.


D057 The configured RX descriptor is a safety fact only after source construction succeeds. Pinned `receiver::set_input_device()` currently assigns `input_devstr` before attempting `osmosdr::source::make(device)`; on construction failure it substitutes the dummy file source and throws while leaving `input_devstr` naming the failed requested radio. A TX preflight must never use that stale string as proof of current RX hardware identity. The production fix should commit `input_devstr` only after successful real-source construction and clear it when fallback dummy source becomes active.

D058 PTT preflight must compare the receiver's software-rate state against the actual source readback before release. Existing `set_input_rate()` intentionally falls back to the requested value in `d_input_rate` when the hardware setter returns zero, so cached DSP rate can differ from the device's actual rate after a failed set. TX handoff must reject this inconsistent state rather than snapshotting one rate and silently restoring another. The same principle applies to center-frequency preservation: snapshot and verify actual source readback rather than trusting the last requested cached value.


D059 The receiver's direct-source topology must be managed as a complete invariant, including the active IQ recorder edge. When `d_decim == 1` and IQ recording is active, the live source has two direct consumers: `iq_swap` and `iq_sink`. Source switching, decimation changes and TX source release must detach both; reconstruction must reconnect the recorder to the producer appropriate for the new decimation. When `d_decim >= 2`, the recorder edge is `input_decim -> iq_sink` and must be rehomed if decimation changes. Reusable connect/disconnect helpers are preferred over duplicating incomplete edge logic.

D060 A TX handoff must not inherit the current source-switching bug where decimation/source changes can leave IQ recording attached to the old producer. Correcting that graph invariant is a prerequisite, not opportunistic scope expansion, because the same edge set must be detached and restored for RX hardware release/reacquire.
