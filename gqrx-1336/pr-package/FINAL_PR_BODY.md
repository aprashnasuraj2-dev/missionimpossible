# Add fail-closed half-duplex transmit support

Closes #1336

## Summary

This PR adds basic half-duplex TX support to Gqrx for AM, USB, LSB and NFM, with a strong emphasis on deterministic device ownership, explicit user opt-in, bounded audio handling, and fail-closed behavior.

Rather than keeping RX hardware open and creating an unrelated TX device, the implementation treats PTT as an explicit ownership transition:

```
RX -> switching to TX -> TX -> switching to RX -> RX
```

If ownership becomes uncertain after a hardware-affecting operation, the runtime enters a fault state instead of guessing that RX or TX ownership has been restored.

## What this adds

- AM, USB, LSB and NFM transmit modulation
- GUI PTT control
- Ctrl+Space keyboard PTT
- Hamlib/rigctl PTT integration
- Microphone gain control
- TX hardware gain control
- Explicit per-input TX opt-in in Configure I/O Devices
- Session-only TX arming that is never silently persisted
- TX controls hidden for unsupported or non-enabled input profiles
- Support policy for stable UHD, HackRF and PlutoSDR identities
- Transactional RX -> TX -> RX device handoff
- Exact reuse of the already-acquired TX sink in the GNU Radio flowgraph
- Fresh per-PTT audio/DSP epochs
- Bounded microphone pre-roll
- Finite DSP drain on normal dekey
- Remote PTT ownership arbitration and disconnect handling
- Fail-closed shutdown and ownership fault handling
- Dedicated unit, integration and runtime qualification coverage

## Device ownership model

The selected RX device remains authoritative until PTT preflight succeeds.

Before RX is released, the TX path:

1. validates the selected device identity;
2. validates TX settings and modulation parameters;
3. snapshots live RX hardware state;
4. prepares the bounded microphone epoch.

Only after successful preflight does the runtime stop and release the RX source.

The TX sink is then opened using a normalized descriptor derived from the selected RX device. The runtime does not perform fallback TX discovery and does not create a second sink just for graph wiring.

On dekey, the finite TX graph is drained and released before the original RX source is reconstructed and its state restored.

## Fail-closed device identity

TX is deliberately restricted to descriptors that can identify the intended transmitter with a stable selector.

Supported policies include:

- **UHD / USRP** — stable serial/address selectors, with explicit subdevice identity preserved
- **HackRF** — stable serial suffix required
- **PlutoSDR through Soapy** — Pluto driver plus backend-honored URI/hostname selector

Unsupported, ambiguous, discovery-only, mixed-backend, RX-only and index-only descriptors are rejected before TX sink construction.

This avoids gr-osmosdr's generic sink fallback path selecting a different transmitter from the one currently used for RX.

## TX DSP

The voice path uses a fixed 48 kHz modulation domain:

```
microphone
  -> bounded per-PTT audio epoch
  -> microphone gain
  -> voice conditioning
  -> AM / USB / LSB / NFM modulator
  -> complex rate conversion
  -> acquired TX sink
```

Highlights:

- finite 300-3000 Hz voice passband
- AM modulation-depth validation
- Hilbert-based USB/LSB generation
- NFM deviation and Nyquist guards
- explicit rate conversion to the applied hardware sample rate
- bounded DSP tail/drain handling
- fresh flowgraph state for every PTT epoch

Mode-specific validation is performed before the hardware-affecting transition so irrelevant settings cannot create avoidable post-acquisition failures.

## Audio lifecycle

Microphone capture is intentionally decoupled from RF ownership.

The runtime maintains a bounded pre-roll so speech arriving during RX -> TX switching is preserved without allowing unbounded latency.

Capture cleanup is treated conservatively: if GNU Radio scheduler cleanup becomes uncertain, the capture graph is retained for a later cleanup attempt instead of destroying objects that may still be scheduler-owned.

Normal RF dekey does not depend on microphone-device teardown.

## Recording behavior

I/Q recording is explicitly supported across the transactional source handoff, including the decimation=1 topology where both the DSP path and recorder have direct source edges.

RX WAV audio recording has different GNU Radio lifecycle semantics: stopping the RX top block closes the WAV sink. To avoid silently terminating a user's recording, PTT preflight is rejected while WAV recording is active. The RX graph and recording remain untouched.

## GUI and remote control

TX is disabled by default and requires two independent gates:

1. the selected input profile must explicitly allow TX;
2. the session-only Transmit dock arm must be enabled.

The arm state is not persisted across configuration reloads.

The same admission rules apply to:

- GUI PTT
- Ctrl+Space
- rigctl PTT

Remote control cannot arm TX independently.

Remote PTT requests are owner-aware. A release that arrives while a key transition is still in progress is preserved and dispatched as soon as the transition completes. Disconnecting the owning client also converges on the dekey path.

## Shutdown and fault handling

Blocking RX/TX transitions run on a dedicated worker thread rather than the GUI thread.

Shutdown first attempts the normal ownership transition. A terminal TX graph abort/release attempt is performed before microphone backend teardown so RF cleanup does not depend on audio-device shutdown.

If ownership cannot be proven after a side effect, the runtime remains faulted and rejects further key attempts instead of reporting a state it cannot verify.

## Testing and qualification coverage

This PR adds focused automated coverage for:

- TX state-machine transitions and failure injection
- device descriptor normalization and rejection
- TX sink configuration/readback validation
- AM / USB / LSB / NFM modulation
- sample-rate conversion
- finite graph drain
- per-PTT epoch isolation
- microphone pre-roll and cleanup behavior
- receiver descriptor truth
- transactional RX source handoff
- decimation=1 and decimation>=2 I/Q recording topology
- GUI TX gating and session arming
- rigctl PTT, ownership and disconnect handling
- shutdown/fault cleanup
- WAV-recording PTT rejection policy
- UDP/IQ continuity around RX/TX lifecycle transitions

The qualification harness also exercises the supported Linux audio-backend matrix and sanitizer builds.

## Deliberate scope

This keeps the initial TX feature focused and reviewable.

Not included:

- CW
- split TX
- DCS/CTCSS generation
- LimeSDR/bladeRF enablement
- calibrated RF power control
- backend-specific TX power/ALC/SWR telemetry

The generic gr-osmosdr sink API exposes gain, frequency, rate, antenna and bandwidth controls/readbacks, but does not provide a portable TX power/ALC/SWR telemetry interface. The implementation therefore does not invent or mislabel hardware gain as RF power.

## Notes for reviewers

The core design choices are intentional:

- RX and TX never intentionally own the same half-duplex device concurrently.
- Successful sink construction alone is not treated as identity proof.
- The graph uses the exact sink already acquired by the ownership layer.
- Preflight failures leave RX untouched.
- Post-side-effect uncertainty is fail-closed.
- Software DSP drain is kept distinct from backend/device buffering semantics.
- The TX arm is session-only and capability loss disarms it.
- WAV recording is protected by rejecting PTT before RX mutation.
- I/Q recording has explicit handoff topology support.

The implementation is contained in one squash-ready commit for review while the detailed engineering history and qualification evidence remain available separately.
