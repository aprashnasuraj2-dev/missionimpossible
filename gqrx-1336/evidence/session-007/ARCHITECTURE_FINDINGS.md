# Session 007 architecture findings

## Verified facts

1. GNU Radio 3.8.1 selector forecasting requests data from all connected inputs; GNU Radio 3.10.9 selector forecasting requests only the active input.
2. GNU Radio PortAudio source checks `ok_to_block` before blocking reads; the inspected ALSA source in both 3.8.1 and 3.10.9 still uses blocking `snd_pcm_readi` and does not turn that constructor flag into a universal nonblocking PCM open.
3. Gqrx receiver source ownership can also be retained by the direct I/Q recording edge at input decimation 1.
4. A fresh software audio epoch and a fresh TX DSP graph exclude Gqrx-owned stale state but say nothing about driver/device buffers.

## Derived design consequences

- Do not use generic selector failover as the cross-version dekey mechanism.
- Keep microphone capture lifetime separable from the finite TX graph through a bounded epoch state.
- Do not declare RF-off merely because the software TX graph or sink handle was destroyed.
- Detach every real-source edge before claiming RX hardware release.
- Keep device-specific padding/settling outside the generic software drain budget until physically measured.
