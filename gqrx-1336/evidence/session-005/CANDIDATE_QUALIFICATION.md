# Candidate qualification history — Session 005

Production branch: `feature/gqrx-1336-tx-lifecycle`
Candidate qualified here: `ce94b923fa249d476adcf229298ba456fcdb79b9`
Parent application/foundation candidate: `078dc497d07b1b28cee4f6ce5d26a773ac7481dd`

## Why the test-only production commit was necessary
Hosted qualification uses `CMAKE_BUILD_TYPE=Release`. At 078dc497 the three TX tests used `<cassert>` exclusively. Release compilation removes assert expressions under `NDEBUG`; hosted logs showed assertion-only variables becoming unused. Therefore the apparent CTest pass did not prove the predicates were evaluated.

Commit `ce94b923fa249d476adcf229298ba456fcdb79b9` is test-only:
- adds `tests/test_check.h`
- mechanically replaces `assert(...)` with always-active `TEST_CHECK(...)`
- changes no application source or runtime behavior.

## Run history

| Run | Mission head | Result | What it proved / did not prove |
|---:|---|---|---|
|47025393031|4a9ba75eb9168e861936f6f9fa967fa9f595b781|failure|All six app builds/configures succeeded at 078dc497; upload failed because ':' in artifact names. Release assert tests were vacuous, so their pass is not credited.|
|47026613074|8ec45c180d4a1bb1183cfc669e521d29421dd046|success|ce94 candidate built all six and artifacts uploaded. Qt6 jobs executed 3 tests. Ubuntu 20.04 artifacts explicitly say `Total Tests: 0` because CTest 3.16 did not honor the workflow's `--test-dir build` usage as intended; Qt5 test pass not credited.|
|47027433965|1dc3f7fc846a379c4da3798b3e77909c90b49152|failure, zero jobs|Mission workflow YAML was corrupted during the CTest command edit. This is a harness-definition failure, not a candidate result.|
|47027550591|d6f966f82b77cbcb957d82dec14bf5c1262d719b|success|First fully creditable six-job run: exact ce94 candidate, full app build, Total Tests: 3, all three active tests executed/passed, artifact upload success in every job.|

## Run 47027550591 matrix

| Job ID | Environment | App build | Registered/executed tests | Artifact SHA256 |
|---:|---|---|---|---|
|143984090031|Ubuntu 20.04 / Qt5 / PulseAudio|PASS|3 / 3 PASS|07b3d1cb58135a501c8dced3225e513339c44821374ca0569eb80bac8be8d478|
|143984089678|Ubuntu 20.04 / Qt5 / PortAudio|PASS|3 / 3 PASS|fc2abfdad270ecbea9c27f2fab0dd429b87d71d76604ee232fb2c1b8dca0382d|
|143984089587|Ubuntu 20.04 / Qt5 / Gr-audio|PASS|3 / 3 PASS|a7a1221f6ba8220c72d6e1eb8eb616bbcec928b516204c8bcf4a6ef1ea558990|
|143984089272|Ubuntu 24.04 / Qt6 / PulseAudio|PASS|3 / 3 PASS|0d586f497d4e3e75d6d9cf856b518ab7c17561e1bd157fcad07d55e58fece8a9|
|143984089494|Ubuntu 24.04 / Qt6 / PortAudio|PASS|3 / 3 PASS|07406574cc24fa2e4684a6ba469d05ddd4931e245b080ed9078e7bde089bee68|
|143984089739|Ubuntu 24.04 / Qt6 / Gr-audio|PASS|3 / 3 PASS|d6c0a589b0514ce084bc82f768893cedb715b50f7da5bf58e8d2479a78bf4e2c|

Every job log includes:
- `HEAD=ce94b923fa249d476adcf229298ba456fcdb79b9`
- `[100%] Built target gqrx`
- `Total Tests: 3`
- `100% tests passed, 0 tests failed out of 3`
- no `TEST_CHECK failed`
- successful artifact upload.

## Qualification boundary
Verified fact: current candidate foundations compile inside the full application on the six tested Linux configurations and the three dependency-free tests genuinely execute in Release builds.

Not verified:
- actual GNU Radio transmit graph
- modulation output from GNU Radio blocks
- device acquisition/release or real sink construction
- T/R transition latency, stale buffer isolation or dropped-sample behavior
- Windows/macOS candidate build
- physical USRP/HackRF/Pluto behavior
- RF-off measurement.

Counterexample: a completely correct dependency-free state machine can still be integrated incorrectly into the real GNU Radio/Qt lifecycle. Therefore this run is necessary but not sufficient for upstream readiness.
