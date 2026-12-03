# Draft upstream PR — Gqrx basic TX support (#1336)

> **PRE-SUBMISSION DRAFT ONLY. DO NOT POST YET.**
>
> Candidate: `d0f2231dc6f358588d15ac81510b8e97e004dea2`
>
> Current status: exact-head RX handoff, IQ topology, live descriptor, and separated WAV-policy/UDP+IQ runtime qualifications are green. The exact foundation matrix/sanitizer is partially complete with the sanitizer job already green; remaining matrix cells and native cross-platform CI/Build are still running/queued. Physical SDR validation is unavailable and remains pending/unverified. Meaningful human review/sign-off is still required.

## Proposed title

Add fail-closed basic half-duplex TX support

## Proposed summary

This change adds deliberately limited, opt-in half-duplex transmit support for AM, USB, LSB and NFM while keeping the existing receive architecture intact.

The implementation treats RX/TX as an explicit ownership transfer rather than opening a second transmitter beside the live receiver. A PTT epoch snapshots the live RX device state, stops and releases the RX source, acquires a TX sink tied to the same stable device identity, runs a finite fresh TX flowgraph, drains the software DSP on release, then reconstructs and verifies RX state before reporting receive ownership restored.

TX is disabled by default. A profile must explicitly allow TX, the selected live input descriptor must normalize to a supported stable identity, and the session-only TX arm must be enabled. Unsupported, ambiguous, RX-only and discovery-only descriptors fail before sink construction.

## Scope

Implemented required/basic scope:

- AM, USB, LSB and NFM TX DSP;
- PTT from the TX dock and Ctrl+Space;
- Hamlib-compatible remote PTT;
- explicit per-input TX opt-in plus session-only arming;
- fail-closed device identity policy for:
  - single-channel UHD with stable serial/address, preserving explicit subdevice selection;
  - HackRF with stable serial suffix;
  - Soapy PlutoSDR with backend-honored URI/hostname;
- exact RX -> TX -> RX ownership transfer;
- bounded microphone pre-roll and per-PTT epoch isolation;
- finite software DSP drain before normal dekey;
- remote-owner arbitration and automatic remote-disconnect dekey request;
- shutdown RF cleanup before microphone backend teardown;
- explicit WAV policy: PTT is rejected while RX WAV audio recording is active, while I/Q recording remains supported across the transactional source handoff;
- focused unit/integration/runtime tests and sanitizer qualification infrastructure;
- documentation of hardware-dependent limitations.

Explicitly out of scope:

- CW, tones, split operation;
- bladeRF/LimeSDR enablement without separate qualification;
- calibrated RF-power control;
- universal device settling sleeps/padding;
- claims about physical RF-off latency or hardware buffer behavior without measurements;
- unrelated issues #1445, #1467 and #1442.

## Architecture

### 1. Side-effect-free preflight

Before ownership is mutated, the runtime validates TX settings and the live RX descriptor, attaches a bounded pre-roll epoch, snapshots actual RX hardware readbacks, and rejects unsupported conditions without stopping RX.

### 2. Transactional RX release

After preflight, the RX top block is stopped/waited and the physical source edges are detached. The implementation handles both source topologies, including the important decimation=1 + active IQ-recording case where both `src -> iq_swap` and `src -> iq_sink` are direct source edges.

The source is then released. GNU Radio <3.8.2 keeps Gqrx's existing dummy-source close workaround.

### 3. Fail-closed TX acquisition

The RX descriptor is parsed with gr-osmosdr's grammar and normalized to a stable, supported TX identity. Empty, mixed-backend, unstable and unsupported descriptors never reach `osmosdr::sink::make()`.

There is one sink factory/open site. The finite TX graph connects the exact GNU Radio block already owned and configured by `tx_sink_session`; it never opens a second TX device for graph wiring.

Actual returned sample rate, frequency and gain are checked against the device's advertised ranges/readback tolerances. Any failure after hardware may have been opened is classified conservatively as uncertain ownership.

### 4. Finite fresh TX epoch

Each successful key creates a fresh finite TX flowgraph:

microphone capture service
-> bounded per-PTT audio epoch
-> microphone gain
-> 300-3000 Hz voice FIR
-> AM/USB/LSB/NFM modulator at 48 kHz
-> arbitrary complex resampler where required
-> already-owned TX sink

The microphone capture service is intentionally separate from the RF graph. Normal RF dekey does not depend on destroying or waiting for the audio backend.

### 5. Dekey and RX restore

On release, new microphone samples are rejected, queued speech is preserved, the full software FIR/modulator/resampler drain is emitted, and the finite TX graph reaches completion before TX sink release.

RX is reconstructed from the saved exact descriptor, hardware configuration is replayed and read back, source topology is reconnected, and the RX graph is restarted only if it had been running before PTT.

If ownership cannot be proven after a side effect, the state machine enters sticky FAULT and denies further TX rather than pretending RX or RF-off is known.

### 6. Shutdown

Orderly shutdown first attempts the normal TX -> RX transition. Whether that succeeds or the runtime is already faulted, a terminal RF graph abort/sink-release attempt occurs before microphone backend teardown. This terminal cleanup does not falsely claim RX restoration.

## Safety / admission gates

TX requires all of the following:

1. current input profile explicitly allows TX;
2. live RX descriptor maps to a supported stable identity;
3. no configured RX LNB/transverter offset;
4. AFSK1200 decoder does not own the RX sniffer;
5. ownership state is not faulted;
6. session-only TX arm is enabled.

Remote PTT cannot arm TX by itself; it uses the same session arm and capability gate.

## Validation to include before posting

The final posted PR must replace this section with exact observed evidence from the frozen candidate only.

Required software evidence for candidate `d0f2231dc6f358588d15ac81510b8e97e004dea2`:

- production CI run `47088420799`;
- production Build run `47088420777`;
- strict 12-cell Linux audio-backend matrix + ASan/UBSan run `47090995177`;
- RX handoff runtime `47090995184`;
- IQ topology runtime `47090995208`;
- live receiver descriptor runtime `47092158296`;
- WAV/UDP handoff runtime `47092158303`.

For every completed run, inspect raw logs rather than relying on the badge:

- exact candidate SHA;
- exact 11-CTest inventory where applicable;
- pass/fail count;
- sanitizer diagnostics;
- runtime PASS markers and fixture/output evidence;
- platform build warnings/errors;
- any skipped or unsupported coverage.

## Physical SDR validation

**PHYSICAL SDR VALIDATION: PENDING / UNVERIFIED**

Do not describe software-only tests as physical ownership/RF proof.

Before claiming real-device readiness, a qualified human should perform conducted/shielded testing with an appropriate dummy load/attenuation and test instrument, recording at minimum:

- exact SDR model/serial/backend/firmware/driver versions;
- RX -> TX and TX -> RX ownership transitions;
- actual RF start and RF-off timing;
- first-syllable and tail preservation;
- stale-buffer replay across repeated PTT;
- restored sample rate, frequency, gain, antenna and bandwidth;
- device reopen reliability;
- shutdown while keyed/faulted;
- spectral behavior and any required external filtering/amplification limitations.

## Known limitations

- Hardware/driver/USB buffering is outside the deterministic software drain contract.
- No universal device-specific settling/padding constant is assumed.
- TX gain is a normalized mapping into the device-reported hardware gain range; it is not calibrated RF power.
- The generic gr-osmosdr `sink` API used by this implementation exposes gain/rate/frequency/antenna/bandwidth controls but no portable TX power, ALC, or SWR telemetry readback. Those conditional GUI telemetry fields are therefore not fabricated; backend-specific telemetry would require a separately designed abstraction and qualification.
- Supported identity policy is intentionally narrower than all gr-osmosdr transmit-capable devices.
- Sticky ownership fault requires restart rather than guessing hardware state.
- Physical emission quality, harmonic suppression and external RF-chain requirements are not established by software tests.

## Human review requirement

The issue/bounty discussion explicitly rejects fully AI-generated submissions and requires meaningful human contribution/understanding; hardware experience is preferred.

Before posting, the human submitter must be able to explain and review:

- the RX/TX ownership state machine and uncertain-ownership cases;
- why the source object must be released, not only the flowgraph stopped;
- every supported descriptor normalization rule;
- the decimation=1 + IQ-recording topology counterexample;
- why the finite RF graph is independent of microphone teardown;
- the software drain versus physical RF-buffer boundary;
- remote ownership/dekey behavior;
- shutdown ordering;
- each remaining hardware limitation.

AI assistance must be disclosed truthfully if required by the submission venue. Do not manufacture human-review or hardware evidence.
