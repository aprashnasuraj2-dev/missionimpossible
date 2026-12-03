# IQ recording topology counterexample

Date: 2026-12-03
Production source inspected: `aprashnasuraj2-dev/gqrx@78c4ca09bd8c53fefa77900294df1f03a821ed86`

Verified source facts:
- `receiver::start_iq_recording()` connects `src -> iq_sink` when `d_decim < 2`, otherwise `input_decim -> iq_sink`.
- `receiver::set_input_device()` currently disconnects only the ordinary DSP path before source replacement; for `d_decim < 2` it disconnects `src -> iq_swap` but not `src -> iq_sink`.
- `receiver::set_input_decim()` similarly changes the ordinary DSP producer but does not explicitly move an active IQ recorder edge between `src` and `input_decim`.
- Therefore the graph edge set used by source switching is incomplete whenever IQ recording is active.

This is source-code evidence. A hosted real-receiver regression must reproduce and verify the corrected topology before acceptance credit is assigned.
