# Driver identity and sink-construction feasibility — Session 006

Date: 2026-12-03
Production candidate inspected: `ce94b923fa249d476adcf229298ba456fcdb79b9`
No physical SDR was used. The analysis is based on upstream/project APIs and local qualification evidence.

## Verified gr-osmosdr 0.2.0 behavior

Gqrx's Ubuntu 20.04 baseline uses gr-osmosdr 0.2.0. Source tag `osmocom/gr-osmosdr@v0.2.0` was inspected so this is not inferred from current master only.

### Generic sink fallback
`lib/sink_impl.cc` scans the argument list for a recognized backend key such as `uhd`, `hackrf`, or `soapy`. If none is present, it enumerates all compiled sink families, appends the **first discovered sink device**, and proceeds. This behavior also exists on current master.

Consequence: a descriptor that contains only stable generic keys such as `driver=plutosdr,uri=...` is not an explicit osmosdr sink selector. It can silently enter first-device fallback.

### HackRF identity
`lib/hackrf/hackrf_common.cc` discovery truncates an available HackRF serial to its final six characters and emits `hackrf=<six-char-serial>`. If no serial is available it emits bare `hackrf` and comments that a serial is required to choose a specific device.

Consequence: the current foundation's requirement for a serial-bearing `hackrf=` selector is aligned with gr-osmosdr discovery. A bare HackRF selector must remain fail-closed for TX.

### UHD identity
Both `uhd_source_c::get_devices()` and `uhd_sink_c::get_devices()` build descriptors from the same `uhd::device::find()` address map, prefixed by `uhd,`. The map exposes `serial` where available and may expose address keys for network devices.

Consequence: using a minimal `uhd,serial=...` or explicitly qualified address locator is defensible, but the construction path must still revalidate that the selected sink corresponds to the RX identity.

### Soapy identity and capability
In gr-osmosdr 0.2.0, both `soapy_source_c::get_devices()` and `soapy_sink_c::get_devices()` call generic `SoapySDR::Device::enumerate()`, then inject `soapy=<enumeration-index>`. The sink list does **not** filter enumeration by TX channel count before returning descriptors. TX-specific API calls use `SOAPY_SDR_TX` only after a device has been made.

Consequence: `soapy=N` is a backend/enumeration marker, not proof of TX capability, and the index is not a stable identity. Capability must be checked explicitly.

## Verified SoapyPlutoSDR behavior

Current `pothosware/SoapyPlutoSDR` `PlutoSDR_Registration.cpp` blob `26b64c98706c8377e5ecafe45d0c396605dfefd4` was inspected.

Its registry name is `plutosdr`. Discovery supplies:
- `device=PlutoSDR`
- `uri=<libiio URI>` for discovered contexts, or `hostname=<host>` for explicit network fallback
- a display `label`

Before accepting a discovered context, it verifies that `ad9361-phy`, `cf-ad9361-lpc`, and the TX device `cf-ad9361-dds-core-lpc` are all present.

Consequence: `driver=plutosdr` plus `uri`/explicit `hostname` is a meaningful stable Pluto locator. It should be used for identity matching, while the eventual osmosdr construction descriptor must additionally carry the `soapy` backend marker.

## Candidate foundation mismatch discovered

Current `src/applications/gqrx/tx_device_identity.h` classifies Soapy Pluto only when `driver=plutosdr` and a stable locator are present, which is good. But its returned `normalized_args` string omits `soapy`; e.g. it yields `driver=plutosdr,uri=...`.

That string is safe as an **identity key** but unsafe as direct input to `osmosdr::sink::make()` because gr-osmosdr 0.2.0's sink factory sees no recognized backend and can enumerate/select the first sink device.

This is a foundation/API-contract defect to fix before any real sink integration. It does not mean the current candidate transmits to the wrong device because no production TX sink construction exists yet.

## Required architecture split

Future code should model at least:
1. **stable identity key** — reorder-resistant, excludes labels and enumeration indices;
2. **explicit construction descriptor** — contains a recognized osmosdr backend marker plus the stable selector;
3. **capability result** — backend/device-specific evidence that a TX channel and required ranges are available;
4. **post-construction verification** where the backend permits it.

For Soapy Pluto specifically, the construction descriptor must never degrade to generic `driver=plutosdr,uri=...` without a `soapy` marker.

## Counterexample
A single-machine setup with only one TX-capable SDR may appear to work even with an incomplete descriptor because gr-osmosdr fallback happens to choose the intended radio. That success would not establish identity safety; adding/reordering another TX-capable device can change the selected sink.
