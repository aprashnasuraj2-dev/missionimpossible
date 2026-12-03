# Session 003 source findings

## Issue #1467
Two separate behaviors were traced at pinned upstream base.

1. Save As / demodulation:
- storeSession() writes receiver/demod as the current named modulation string.
- storeSession() does not write configversion.
- MainWindow destructor writes configversion=4, but Save As can occur before destructor.
- saveConfig() copies the current INI then immediately loadConfig() on the copy.
- DockRxOpt::readSettings() chooses named-string decoding only when configversion >= 3; otherwise it applies QVariant::toInt() and indexes old2new.
- A named value such as "WFM (stereo)" with absent configversion converts through the legacy path and can become mode 0 / Demod Off.

This is a source-proven migration/state bug. A robust fix must also bounds-check legacy numeric values rather than indexing old2new with an unchecked conversion.

2. Audio gain:
- DockAudio stores the slider integer directly.
- -60 means -6.0 dB, so the serialized value itself is correct.
- readSettings() calls setAudioGain(), which only calls QSlider::setValue().
- Qt does not emit valueChanged when setting the slider to its existing value, so programmatic state application can be skipped.
- receiver constructor already initializes AF gain to -6.0 dB, so this is a state-synchronization weakness, not proof that the reporter's saved -60 value is numerically wrong.

No Qt patch has been committed yet because a full Qt build/test environment is unavailable.

## Issue #1442
Rejected from combined scope. Maintainer confirmed the Hamlib-compatible F command intentionally sets receiver frequency, not hardware center frequency. No fix should be manufactured for this behavior.

## TX audio source
GNU Radio gr::audio::source has the same factory API on maint-3.8 and maint-3.10:
    source::make(int sampling_rate, const std::string device_name="", bool ok_to_block=true)
This is preferable to adding a new audio dependency. Gqrx's existing PulseAudio source block is currently unused and has fixed-buffer/channel assumptions; it should not become the TX foundation without separate repair.

## TX modulation compatibility
Verified public C++ APIs on GNU Radio maint-3.8 and maint-3.10:
- gr::analog::frequency_modulator_fc
- gr::filter::hilbert_fc
- gr::blocks::float_to_complex / complex_to_float
Gqrx already ships resampler_ff and resampler_cc wrappers around pfb_arb_resampler, so TX can reuse existing filtering/resampling infrastructure instead of adding a new resampling dependency.

The built-in NBFM transmitter is not exposed as the expected stable C++ header in those branches, so the planned NFM path should use frequency_modulator_fc with explicit deviation/sensitivity and separately validated audio filtering/pre-emphasis if required.
