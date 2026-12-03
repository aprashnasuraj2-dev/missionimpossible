# GNU Radio / gr-osmosdr compatibility surface — Session 006

Date: 2026-12-03
Purpose: qualify the implementation API floor before adding a real GNU Radio TX graph.
No production TX graph is implemented by this evidence.

## Real version floor from the baseline matrix

The exact upstream Gqrx baseline compiles on:
- Ubuntu 20.04: GNU Radio 3.8.1.x, gr-osmosdr 0.2.0, Qt 5.12.8
- Ubuntu 24.04: GNU Radio 3.10.9.2, gr-osmosdr 0.2.5, Qt 6.4.2

Therefore a TX implementation must target the common API surface or use explicit version guards. Compiling only against GNU Radio 3.10 is not sufficient.

## APIs verified in both GNU Radio v3.8.1.0 and v3.10.9.2

Header inspection confirmed these factory APIs exist on both lines:
- `gr::analog::frequency_modulator_fc::make(float sensitivity)`
- `gr::analog::sig_source_*::make(...)`
- `gr::blocks::float_to_complex::make(size_t vlen=1)`
- `gr::blocks::multiply_const_ff/cc::make(...)`
- `gr::filter::hilbert_fc::make(unsigned int ntaps, ...)`
- `gr::audio::source::make(int sampling_rate, const std::string &device_name="", bool ok_to_block=true)`

These are viable building blocks for NFM, test tones, SSB analytic-signal construction, gain control and microphone input.

## Shared-pointer compatibility

GNU Radio 3.8 headers expose block `sptr` aliases using Boost shared pointers; 3.10 uses standard shared pointers.

Implementation rule:
- prefer `auto` for local block factory results;
- avoid spelling a concrete shared-pointer implementation in cross-version code;
- use the block's declared `sptr` type only where a member type is required.

Counterexample: code that compiles on 3.10 with an explicitly written `std::shared_ptr<...>` can fail on 3.8 even when the underlying block exists.

## Rational resampling

The pinned Gqrx tree already demonstrates the compatibility pattern in `src/dsp/rx_rds.*`:
- GNU Radio < 3.9: include `gnuradio/filter/rational_resampler_base.h` and use `rational_resampler_base_ccf`
- GNU Radio >= 3.9: include `gnuradio/filter/rational_resampler.h` and use `rational_resampler_ccf`

TX microphone resampling should reuse the same version-guard strategy rather than inventing a second compatibility layer.

## Existing Gqrx link surface

Pinned CMake already requests GNU Radio components:
`analog audio blocks digital filter fft network`
and links analog/blocks/digital/filter/audio on both old and new lines. No new external library is required merely to instantiate the common modulation/audio blocks above.

This does **not** prove that the eventual TX topology is correct, low-latency, or sample-boundary-safe. It only removes a class of API/packaging uncertainty.

## gr-osmosdr construction warning

See `evidence/session-006/DRIVER_IDENTITY_FEASIBILITY.md`: gr-osmosdr 0.2.0 will first-device-fallback if no recognized backend key is present. The future sink factory must therefore use a deliberately constructed descriptor, not the stable identity key directly.

## Next implementation gate

Before any sink integration:
1. complete pinned baseline runtime qualification (including UDP, source-change and Save As);
2. correct the candidate identity/construction representation;
3. add multi-device/fallback tests;
4. compile that correction on the six-job Qt5/Qt6 backend matrix;
5. only then introduce GNU Radio TX blocks.
