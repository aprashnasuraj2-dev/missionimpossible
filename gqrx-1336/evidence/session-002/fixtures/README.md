# Deterministic exact-base RX fixture kit

Purpose: repeatable software-only inputs for the pinned baseline; no hardware/runtime claim.

Observed local fixture checks on 2026-12-03:
- `python3 -m py_compile generate_fixture.py remote_probe.py udp_capture.py` -> exit 0
- generator -> exit 0
- 480,000 complex samples, 3,840,000 bytes per stream
- am_1khz.cf32 SHA256 `285bdb2e258429487ea5c2e85afbfc30ad73ef050bbeed522b7c3a6f4960cc0a`
- am_2khz.cf32 SHA256 `cc1b1c90187cecced6ddb74eab07f7330a3e5d1f7538ca27402345107a303ad4`

Generate: `python3 generate_fixture.py --out generated --seconds 2.0`

Real baseline sequence still required: launch exact pinned Gqrx with baseline-a.conf; run remote_probe; verify WAV/IQ outputs; capture UDP while toggling streaming; switch A→B→A; execute Save As and compare live state; cleanly stop and record exit/logs. UDP toggle, source switch and Save As require GUI automation or human UI control and are not claimed as executed here.
