# Superseded candidate qualification findings — 9d54ce5 / 71970ea

Date: 2026-12-03

## Candidate 9d54ce5232a75e854fbb569fa14b0c46b509b7cc

This candidate cleared the earlier GNU Radio header and DockRDS compile blockers. Exact runtime workflows then reached real execution.

Observed positive runtime results before supersession:
- RX handoff run `47082834595`: success.
- receiver descriptor run `47082834755`: success.
- IQ topology run `47082834737`: success.

Observed stream result:
- stream run `47082834624` built and executed the runtime driver;
- driver printed `receiver WAV+UDP handoff runtime: PASS`;
- pre/post UDP captures contained data;
- WAV analyzer found a 44-byte header-only file (0 frames), so stream qualification correctly failed.
- a USB/SSB-mode harness retry `47084181446` showed the same 0-frame WAV, so AM mode was not the cause.
- upstream and candidate `receiver::start_audio_recording()/stop_audio_recording()` implementations are source-identical; a direct upstream-vs-candidate WAV A/B diagnostic was added and remains the authority for whether this is a TX regression or a direct-harness baseline limitation.

Foundation run `47082834693` exposed four failure classes:
1. stale state-machine test expected normal `stop_tx` after a post-effect `start_tx` exception, while production intentionally uses emergency `abort_tx`;
2. AM microphone-gain test measured peak-to-peak across DC-carrier/resampler transients rather than steady-state modulation tone;
3. fresh PFB epoch test required exact terminal sample count/vector equality even though high-ratio finite scheduling can expose a one-sample tail variation while the payload-middle data and stale-tone suppression remain identical;
4. `remote_ptt_test` intermittently segfaulted because `RemoteControl::stop_server()` closed sockets while iterating `rc_sockets`, and synchronous `disconnected()` callbacks erased from the same set.

Engineering commit `76af3e6738ae975207cdb6acaf056de79a3c9402` fixed the real socket reentrancy bug and corrected the three test oracles.

## Candidate 71970ea4b495e91298b0326cc5b86fc7f44a73e7

Exact sanitizer and Linux 26/Gr-audio diagnostics showed the correction set worked:
- `gqrx_tx_baseband_test`: PASS
- `gqrx_tx_graph_session_test`: PASS
- `gqrx_remote_ptt_test`: PASS
- `gqrx_tx_runtime_test`: PASS
- audio epoch/capture, settings, modulator, DSP reference and GUI tests: PASS

Only `gqrx_tx_foundation_test` remained failing at a second stale exception injection. That loop injected a `stop_tx` exception on a failed-start cleanup path that no longer calls `stop_tx`; therefore the injected failure never occurred and RX recovered normally. Engineering commit `2493dd3ca37c1681980f21e92581e1b861fda292` changes that oracle to inject `abort_tx`, which is the cleanup operation actually used.

No production runtime code changed in the 71970ea -> current review-candidate step.

## Current exact review candidate

- Review SHA: `f898a9d1690302a21b0b198be671b4afafb2a2ca`
- Engineering SHA: `2493dd3ca37c1681980f21e92581e1b861fda292`
- Shared tree: `1c4ab451ea9756bfa6fc07b3252d2e39334e57cb`
- Upstream parent: `5f5c9afc6f4d27eabdc45dcf2d9c050781de5555`
- Qualification pin: `13c49610c9e4932050d0f6ec3b8a3aa1d695ccd9`

Final exact-head qualification remains required. These superseded results are diagnostic evidence only.
