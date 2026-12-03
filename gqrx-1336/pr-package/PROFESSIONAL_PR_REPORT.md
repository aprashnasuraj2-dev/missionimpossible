# Gqrx #1336 — Professional Pull Request Report

## Candidate

- Upstream: `gqrx-sdr/gqrx`
- Base: `master` at `5f5c9afc6f4d27eabdc45dcf2d9c050781de5555`
- Review branch: `aprashnasuraj2-dev:review/gqrx-1336-tx-support`
- Review commit: `d0f2231dc6f358588d15ac81510b8e97e004dea2`
- Engineering source: `e8671bec7d8a73868ccd28ae87f0c801c99e60b5`
- Shared tree: `8f2bbc05a03954c9781f1f22dc5e49afad22805e`
- Review shape: one squash-ready commit directly on the upstream base

## Objective

Implement basic, maintainable half-duplex TX support for Gqrx without weakening receiver ownership, device identity or error handling.

The result supports AM, USB, LSB and NFM transmit operation through GUI, keyboard and rigctl control surfaces while keeping TX opt-in, session-armed and fail-closed.

## Major engineering areas

### 1. Transactional device ownership

The receiver now exposes a TX-specific transactional source handoff path.

Preflight snapshots the current source descriptor and applied hardware state before any ownership mutation. Release disconnects all source edges that can retain the physical source, including the special decimation=1 + I/Q recording topology.

Reacquisition reconstructs the same source, restores state, reconnects topology and only reports RX ownership after required state has been verified.

### 2. Stable TX identity policy

A dedicated normalization layer prevents arbitrary RX strings from being passed directly into `osmosdr::sink::make()`.

The policy supports stable selectors for UHD, HackRF and PlutoSDR and rejects ambiguous, unstable, mixed-backend or RX-only descriptors.

### 3. Exact sink ownership

`tx_sink_session` is responsible for opening, configuring and validating the TX sink.

The GNU Radio TX graph receives the exact already-owned block. No second TX sink is opened for graph construction.

### 4. Finite TX graph and DSP

TX modulation operates in a 48 kHz voice domain before complex rate conversion to the hardware rate.

Implemented modes:

- AM
- USB
- LSB
- NFM

The DSP path includes explicit voice filtering, limiting/validation, mode-specific modulation, finite graph drain and fresh per-PTT state.

### 5. Bounded audio epoch

Each PTT operation receives a fresh bounded audio epoch.

The queue provides:

- fixed maximum capacity
- bounded pre-roll
- overflow accounting
- silence on underflow
- explicit close/drain state
- no cross-epoch software replay

### 6. Microphone/RF lifecycle separation

Microphone capture is persistent enough to preserve bounded pre-roll but is not treated as RF ownership.

Cleanup-pending scheduler state is explicitly represented so uncertain GNU Radio capture cleanup cannot be mistaken for a healthy reusable capture.

### 7. GUI and rigctl integration

A dedicated Transmit dock provides:

- session arm
- PTT
- mode
- microphone gain
- TX hardware gain
- audio-device selection
- status/capability feedback

Ctrl+Space drives the same PTT path with keyboard auto-repeat disabled.

Rigctl PTT is asynchronous and owner-aware. Remote disconnect, rapid dekey and competing ownership paths converge on the same lifecycle controller.

### 8. Configuration safety

TX requires explicit per-input opt-in.

TX UI is hidden for profiles that are not opted in or whose live device descriptor cannot be safely normalized.

The moment-to-moment RF arm is intentionally not stored in configuration.

Configuration changes that could mutate the detached RX source are blocked during TX ownership transitions.

### 9. Recording policy

I/Q recording remains supported through source handoff, with dedicated topology handling.

WAV recording is protected differently: TX preflight rejects PTT while an RX WAV recording is active, because stopping the RX graph would close the GNU Radio WAV sink. This avoids silent recording truncation.

### 10. Fault and shutdown behavior

Ownership-affecting failures are classified according to whether the hardware state remains definite or becomes uncertain.

Uncertain states are sticky and reject re-key.

Shutdown performs RF graph cleanup before microphone backend teardown and preserves the rule that cleanup attempts must not falsely claim RX restoration.

## Testing assets added

The branch contains focused tests for:

- transition state machine
- descriptor normalization
- TX settings
- sink session
- modulation
- baseband/rate conversion
- epoch buffering
- graph session
- runtime coordinator
- microphone capture
- TX dock
- remote PTT

Additional runtime qualification harnesses cover:

- receiver descriptor truth
- RX transactional handoff
- I/Q topology migration
- WAV policy
- UDP/IQ handoff behavior

## Review strategy

The development history was intentionally preserved separately from the upstream review surface.

The review branch is a single commit directly on the pinned upstream base while sharing the exact final Git tree with the engineering branch. This gives maintainers a clean diff without losing the detailed diagnostic history.

## Scope control

The PR deliberately avoids unrelated receiver changes and optional TX features that would expand the review surface without strengthening the core half-duplex lifecycle.

Excluded from this PR:

- CW
- split
- CTCSS/DCS
- LimeSDR/bladeRF enablement
- calibrated RF-power semantics
- backend-specific telemetry

## Recommended reviewer focus

1. RX/TX ownership truth and fail-closed transitions
2. descriptor identity normalization
3. source-edge completeness during handoff
4. exact sink reuse
5. graph drain and epoch isolation
6. remote dekey/disconnect races
7. session arming and per-device opt-in
8. WAV rejection / I/Q preservation policy
9. shutdown ordering
10. absence of accidental TX fallback paths
