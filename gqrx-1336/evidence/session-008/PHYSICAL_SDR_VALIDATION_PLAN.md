# Physical SDR validation plan — Gqrx #1336 TX

> **Procedure only. No physical validation has been performed by this AI-assisted session.**
>
> PHYSICAL SDR VALIDATION: PENDING / UNVERIFIED

## Safety boundary

Use a conducted or otherwise properly shielded test setup. Do not use uncontrolled over-the-air transmission as a development test.

Recommended signal path:

SDR TX port -> suitable fixed attenuator / dummy-load path -> calibrated receiver or spectrum analyzer

Choose attenuation, power rating and instrument limits for the actual SDR and configured gain. Verify the test instrument cannot be overdriven before keying. Follow the hardware vendor's RF safety requirements.

## Record before testing

For every device:

- Gqrx candidate SHA: `933832a7bb7fd6e901ea7389589141313bd30b51`;
- SDR make/model and serial;
- backend path (UHD / native HackRF / Soapy PlutoSDR);
- firmware/FPGA version where applicable;
- gr-osmosdr version;
- UHD/libhackrf/SoapySDR/Pluto plugin versions;
- OS/kernel/USB topology;
- antenna/subdevice setting;
- RX and TX requested/actual sample rate;
- test frequency;
- TX normalized gain and device-reported applied gain;
- instrument model, calibration date/state, attenuation chain.

## Test 1 — no spontaneous TX

1. Start Gqrx with TX allowed for the profile but session arm off.
2. Observe the conducted RF path while loading/reloading the configuration.
3. Exercise normal RX controls and remote-control connection.
4. Exit Gqrx.

Pass criterion: no observed transmit event attributable to Gqrx.

## Test 2 — explicit arming gate

1. Keep session arm off.
2. Attempt GUI PTT, keyboard PTT and remote PTT.
3. Enable session arm.
4. Repeat.

Pass criterion: no RF event while disarmed; when armed, only an explicit qualified PTT can begin TX.

## Test 3 — RX -> TX transition

For each supported modulation mode:

1. Run RX at a recorded frequency/rate/gain/antenna/bandwidth.
2. Feed a deterministic audio marker with a distinct onset.
3. Key once.
4. Measure:
   - time from PTT request to first RF energy;
   - first recovered audio marker position;
   - TX center frequency;
   - occupied spectrum;
   - applied gain behavior.

Do not infer timing from software timestamps alone; use the external RF observation.

## Test 4 — TX -> RX transition

1. Feed deterministic end-of-speech marker.
2. Release PTT.
3. Measure:
   - last expected speech/marker at RF;
   - time from release request to RF-off;
   - any residual/stale RF samples after expected completion;
   - time to usable RX recovery.

Record driver/device-specific tails separately from the known software drain.

## Test 5 — repeated epoch isolation

Run at least 100 PTT cycles with alternating distinguishable audio markers A/B.

For every cycle record:

- whether the correct first marker appears;
- whether previous-epoch audio appears;
- whether the correct last marker appears;
- RF-on/off timestamps;
- RX recovery success;
- any device reopen failure.

A single stale replay, wrong-device open or false ownership report is a failure requiring diagnosis.

## Test 6 — restored RX hardware state

Before keying, record live hardware readbacks. After unkey, record them again.

Verify within justified device tolerances:

- sample rate;
- center frequency;
- frequency correction;
- gain mode;
- manual named gains when applicable;
- antenna;
- analog bandwidth.

Also verify Gqrx decimation/IQ-balance/run state and active IQ-recording topology.

## Test 7 — IQ recording counterexample

With decimation=1 and IQ recording active:

1. Start recording.
2. Key/dekey repeatedly.
3. Verify no crash/stale graph edge.
4. Verify recording resumes from the restored RX source rather than an old source object.

Repeat with decimation >=2.

## Test 8 — remote owner lifecycle

Using a real TCP/rigctl client:

- remote key -> release;
- remote key -> client disconnect;
- disconnect during key transition;
- repeated key/release;
- local PTT contention;
- unsupported RX mode;
- session disarmed.

Pass criterion: no client disconnect leaves RF keyed indefinitely; ownership/result reporting remains consistent.

## Test 9 — shutdown

Test:

- normal RX shutdown;
- shutdown while keyed;
- shutdown during key transition;
- shutdown after deliberately induced recoverable failure;
- if safely reproducible, shutdown from a sticky ownership fault.

External RF measurement is authoritative for RF-off. Record whether any backend teardown blocks and whether RF ceases before microphone-device teardown completes.

## Test 10 — device removal / reopen failures

Only if safe for the specific hardware/driver:

- remove/disable the device before a key attempt;
- induce TX-open failure;
- induce RX-reopen failure after TX;
- reconnect and restart application.

Pass criterion: software never claims a known-good RX/TX ownership state when hardware ownership is uncertain. Re-key remains denied in sticky fault.

## Test 11 — RF quality/limitations

For AM/USB/LSB/NFM, measure enough of the conducted spectrum to document:

- carrier/sideband behavior;
- NFM deviation/bandwidth;
- harmonics/spurs visible in the actual RF chain;
- whether external filtering/amplification is required.

Do not convert the existing 48 kHz/software-baseband metrics into RF emission claims.

## Reporting template

For each device produce:

| Field | Value |
|---|---|
| Candidate SHA | |
| Device/backend | |
| Serial/selector | |
| Driver versions | |
| Requested/actual rate | |
| Frequency | |
| Applied gain | |
| PTT cycles | |
| RX->TX median / max | |
| TX->RF-off median / max | |
| First-marker loss | |
| Tail loss | |
| Stale replay count | |
| RX restore failures | |
| Shutdown failures | |
| RF spectral notes | |
| Result | PASS / FAIL / INCONCLUSIVE |

Attach raw instrument captures/logs and exact software logs. Preserve failures rather than rerunning until only green evidence remains.
