# Engineering session register

## Session 001 — baseline and repository setup
Pinned upstream/fork base `5f5c9afc6f4d27eabdc45dcf2d9c050781de5555`, established the evidence repository, mapped baseline source and CI structure, and recorded local environment limitations.

## Session 002 — lifecycle architecture and prototypes
Mapped receiver graph mutations, device release behavior and gr-osmosdr sink identity risks. Established explicit half-duplex ownership as the preferred architecture. Built bounded-queue/state-machine prototypes and recorded sanitizer/concurrency evidence.

## Session 003 — production foundations
Added the TX transition state machine, stable descriptor normalization and fail-closed acquisition policy. Established supported identity rules for UHD, HackRF and Soapy PlutoSDR and deterministic rejection for ambiguous/RX-only descriptors.

## Session 004 — TX DSP and settings
Implemented AM, USB, LSB and NFM modulation, voice-band conditioning, mode-specific validation and baseband rate conversion. Added deterministic reference tests and documented modulation constraints.

## Session 005 — sink ownership and graph lifecycle
Introduced `tx_sink_session`, exact reuse of the acquired sink block, finite graph sessions, gain/frequency/rate readback checks, bounded drain behavior and failure injection around acquisition/cleanup.

## Session 006 — audio epoch and capture lifecycle
Added finite per-PTT audio epochs, bounded pre-roll, overflow/underflow behavior and microphone capture lifecycle handling. Hardened cleanup-pending behavior so uncertain scheduler ownership is not reported reusable.

## Session 007 — application integration
Integrated the TX worker/runtime into MainWindow, GUI TX controls, Ctrl+Space, rigctl PTT, session-only arming, per-input TX opt-in, remote-owner arbitration and shutdown ordering. Added targeted GUI/remote/runtime tests.

## Session 008 — transactional RX handoff and final hardening
Implemented exact RX source snapshot/release/rebuild/restore semantics, including decimation=1 I/Q recording topology. Hardened descriptor truth, pre-roll cleanup, modulation validation, invalid-mode rejection, RF-before-audio shutdown, remote socket teardown, and active-WAV protection.

- Engineering source: `e8671bec7d8a73868ccd28ae87f0c801c99e60b5`
- Clean review candidate: `d0f2231dc6f358588d15ac81510b8e97e004dea2`
- Shared tree: `8f2bbc05a03954c9781f1f22dc5e49afad22805e`

### Exact specialized runtime evidence
- RX transactional handoff — run `47090995184`: PASS_SOFTWARE.
- I/Q topology — run `47090995208`: PASS_SOFTWARE.
- Live receiver descriptor — run `47092158296`: PASS_SOFTWARE.
- WAV-policy plus UDP/IQ handoff — run `47093717551`: PASS_SOFTWARE.

The final stream-policy run recorded active-WAV PTT denial before RX mutation, 59,166 WAV frames at 48 kHz stereo PCM16, 21 pre-handoff UDP packets / 21,504 bytes, 77 post-handoff UDP packets / 78,848 bytes, and 323,554 I/Q complex samples.

Foundation run `47090995177` has exact-candidate sanitizer success and additional Linux matrix results. Native review-branch CI `47088420799` and Build `47088420777` were still queued at the latest recorded checkpoint.

These are software results only. Physical device ownership, driver buffering, RF-off latency and emission behavior are not established by this evidence.
