# Session 004 DSP oracle and settings evidence

## DSP oracle
Commit: 9a880dc09842f6692e6f73c9c5c5ac7a25f2ef42
Files:
- tests/tx_dsp_reference.h SHA256 fea98c85af83ed8114d18e37f2346c666aaa760cebd31e936558b33836502295; git blob 17ace240242d59829b402b2243edf7b59b0fddad
- tests/tx_dsp_reference_test.cpp SHA256 16a499b2ea347ec480b432188e2cbc0c3538ba7bf2e96c8c6bf2b0aec1deff79; git blob 8ce0a74025541ba68575bc53853ca31879f0af7b

Local observed results:
- optimized: tx dsp reference tests: PASS
- ASan+UBSan: tx dsp reference tests: PASS; no reported sanitizer finding
- TSan: tx dsp reference tests: PASS; no reported sanitizer finding
Log SHA256 (each): c7912d5af0d5c174c8ab30155893a6ea9e9986945b4a76b71a6a315cdc973854

Reference checks:
- AM: measured depth 0.5 ± 0.001 in the ideal reference; peak <= 1.000001.
- SSB reference: coherent 1 kHz complex tone; ideal wanted/image and carrier suppression helpers, reference assertions >120 dB to verify the metric itself. This >120 dB is NOT the future GNU Radio acceptance threshold.
- NFM: 1 kHz audio at 0.5 full scale, 5 kHz full-scale deviation -> 2.5 kHz peak instantaneous deviation ±2 Hz; constant envelope within 1e-5.

## TX settings
Commit: 078dc497d07b1b28cee4f6ce5d26a773ac7481dd
Files:
- src/applications/gqrx/tx_settings.h SHA256 cc85ba3245c8df62fc6aeee947911bc513478871689c70558068010668a9f0ad; git blob c73f1907c2dded6e3a78a7e3f79712fb730ed762
- tests/tx_settings_test.cpp SHA256 7be44afe1bc3495d4ce8ee3f9d34767b3275392166c6d96f8f3b6cd1afcbcf05; git blob 4d05b701ed7f942bd0959c7204dc3058b1b39a72

Local observed results:
- optimized: tx settings tests: PASS
- ASan+UBSan: tx settings tests: PASS; no reported finding
- TSan: tx settings tests: PASS; no reported finding
Log SHA256 (each): d44533533727ae4a3ace572adfa99e366e296ed2e07250acf587db1a213ec481

Settings tests cover all four mandatory modes, normalized MICGAIN/TX gain endpoints and invalid values, AM/SSB/NFM sample-rate guards, invalid finite/physical values, and normalized 0..1 mapping to a reported hardware dB gain range.

No RF sink, microphone, GNU Radio block or hardware was exercised by these tests.
