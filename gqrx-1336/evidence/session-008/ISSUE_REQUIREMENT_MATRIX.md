# Live #1336 requirement-to-implementation matrix

Live issue rechecked: 2026-12-03  
Review candidate: `d0f2231dc6f358588d15ac81510b8e97e004dea2`  
Upstream base: `5f5c9afc6f4d27eabdc45dcf2d9c050781de5555`

Status vocabulary:
- **IMPLEMENTED**: production code path exists in the review candidate.
- **SOFTWARE EVIDENCE EXISTS**: relevant earlier/component evidence exists, but exact review-SHA qualification may still be queued.
- **FINAL QUALIFICATION PENDING**: exact review-SHA workflow logs are not yet complete/inspected.
- **HARDWARE PENDING**: cannot be established by software-only evidence.
- **OPTIONAL / OMITTED**: explicitly optional issue scope not included.

| #1336 request | Classification | Candidate mapping | Current truth |
|---|---|---|---|
| Basic AM TX | Required core | 48 kHz AM modulator + finite TX graph | IMPLEMENTED; component software evidence exists; final review-SHA qualification pending |
| Basic SSB TX | Required core | USB + LSB Hilbert-based modulators | IMPLEMENTED; component software evidence exists; final review-SHA qualification pending |
| Basic NFM TX | Required core | NFM modulator with voice conditioning and deviation guard | IMPLEMENTED; component software evidence exists; final review-SHA qualification pending |
| GUI PTT button | Required | Transmit dock PTT | IMPLEMENTED; exact review-SHA GUI/build qualification pending |
| Keyboard PTT | Required | Ctrl+Space -> same DockTxCtl PTT path; auto-repeat disabled | IMPLEMENTED; exact review-SHA qualification pending |
| Hamlib rigctl PTT | Required | RemoteControl owner-aware PTT query/set path | IMPLEMENTED; remote loopback tests exist; final review-SHA qualification pending |
| Mic/input gain | Desired/required UI surface | Session mic gain applied before voice DSP | IMPLEMENTED |
| TX power/gain control | Desired UI surface | Normalized TX hardware-gain control mapped into reported gain range | IMPLEMENTED as **gain**, not calibrated RF power |
| TX power/ALC/SWR telemetry if supported | Conditional | gr-osmosdr generic sink has no portable TX power/ALC/SWR getters | NOT FABRICATED; portable generic API unavailable; backend-specific telemetry deferred |
| USRP via UHD | Required device family | Stable UHD serial/address identity; explicit subdevice preserved; multichannel rejected | SOFTWARE POLICY IMPLEMENTED; HARDWARE PENDING |
| HackRF One | Required device family | Stable HackRF serial-suffix identity | SOFTWARE POLICY IMPLEMENTED; HARDWARE PENDING |
| PlutoSDR | Required device family | Soapy Pluto with backend-honored URI/hostname identity | SOFTWARE POLICY IMPLEMENTED; HARDWARE PENDING |
| Do not enable TX for RX-only devices | Required safety | Unsupported/mixed/unstable descriptors rejected before sink factory | IMPLEMENTED; software tests exist |
| Disable TX completely / per device | Required | `input/tx_enabled` per-profile opt-in | IMPLEMENTED; default off |
| Hide TX UI when disabled/unsupported | Required | capability update hides TX dock action/dock | IMPLEMENTED |
| Session arming | Safety addition | non-persistent `Enable transmit`; cleared on config load/capability loss | IMPLEMENTED |
| Remote must not arm TX itself | Safety addition | remote availability + request path both require session arm | IMPLEMENTED |
| Exclusive RX/TX ownership | Maintainer-critical | transactional source release -> exact sink -> verified RX restore | IMPLEMENTED in software; HARDWARE PENDING |
| Preserve start/end speech | Maintainer-critical | bounded pre-roll + full finite software drain | IMPLEMENTED/SOFTWARE EVIDENCE; physical driver/device tails pending |
| Avoid stale replay | Maintainer-critical | fresh per-PTT epoch/graph + bounded queue | SOFTWARE IMPLEMENTED; physical buffer replay pending |
| Device-specific settling/padding | Maintainer-critical hardware concern | no universal unvalidated sleep/padding constant added | HARDWARE PENDING; measure per device |
| GUI responsiveness | Quality requirement | blocking ownership transitions live on TX worker thread | IMPLEMENTED architecture; timing qualification pending |
| Safe remote disconnect | Quality requirement | owner-disconnect emits/latches dekey path | IMPLEMENTED; software tests exist |
| Safe shutdown | Quality requirement | normal unkey; terminal RF graph cleanup before mic teardown | IMPLEMENTED; physical RF-off pending |
| CW | Optional | not included | OPTIONAL / OMITTED |
| LimeSDR | Optional | not enabled by supported identity policy | OPTIONAL / OMITTED |
| bladeRF | Optional | not enabled by supported identity policy | OPTIONAL / OMITTED |
| DCS/CTCSS | Optional | not included | OPTIONAL / OMITTED |
| Split TX | Optional | not included | OPTIONAL / OMITTED |

## Conditional telemetry rationale

The reviewed gr-osmosdr generic `osmosdr::sink` API exposes sample-rate, center-frequency, correction, gain, antenna, bandwidth and timing/clock methods. It does not expose portable TX power, ALC or SWR readbacks.

Consequently the review candidate does **not** invent unsupported telemetry and does not bypass gr-osmosdr with backend-specific UHD/HackRF/Soapy APIs merely to satisfy a conditional display request. Adding backend-specific telemetry would expand dependencies, identity/state ownership surfaces and test requirements. That remains outside the basic TX scope unless a future requirement justifies the additional backend-specific surface.

## Remaining gates

The issue-level software surface is implemented, but the clean review candidate is not ready to claim completion until:

1. exact SHA `d0f2231dc6f358588d15ac81510b8e97e004dea2` qualification finishes and raw logs are inspected;
2. any concrete failures are fixed and the clean candidate rebuilt/requalified;
3. physical SDR behavior is measured honestly for supported hardware;
4. a human reviewer demonstrates meaningful understanding and signs off on the final engineering state.
