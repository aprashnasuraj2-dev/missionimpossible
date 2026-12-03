# Observed upstream state — 2026-12-03
Primary issue https://github.com/gqrx-sdr/gqrx/issues/1336 open. API body includes GUI/keyboard PTT, Hamlib, AM/SSB/NFM, USRP/UHD, HackRF, Pluto, no TX for RX-only hardware, disable TX, capability-dependent telemetry. Optional CW, LimeSDR, bladeRF, tones/split.
Maintainer comment https://github.com/gqrx-sdr/gqrx/issues/1336#issuecomment-1939206043: dropped start/end samples, buffered replay, slow transitions and GNU Radio latency; maintainability/performance required. contest-sdr https://github.com/argilo/contest-sdr full notes audit pending.
Creator https://github.com/gqrx-sdr/gqrx/issues/1336#issuecomment-6661936474 identifies #1475 as probably most complete; https://github.com/gqrx-sdr/gqrx/issues/1336#issuecomment-6794514758 suggests separate top block but defers to maintainer; https://github.com/gqrx-sdr/gqrx/issues/1336#issuecomment-6805099238 specifies Stripe through BountyHub and actual human developers, ideally hardware owners. Direct listing/deadline/split terms not verified.
Known PRs individually retrieved via GET /repos/gqrx-sdr/gqrx/pulls/N:
| PR | State | Merged | Head |
|---|---|---|---|
|1475|open|false|894fdf72b8986ba41e280c145b7916984aa5a05b|
|1478|closed|false|861f7319ba2a12ad98ecb70cd6cfa102c128265a|
|1480|open|false|7c4c880138f9afddef513068bee7d4aae5a1467d|
|1483|open|false|87f2f51c5524a0c022b2279ea395c0e96c5c1d10|
|1484|open|false|bf915ded1644addc489a441780828a963d87d7f5|
|1486|open|false|a9a726342bcc986d7504864c946f0de0611b7e2c|
|1487|open|false|5786e4d85d9e4f6d02786764905caf717f37e4a1|
|1491|open|false|906aa1c9c40d532bfd16a3d1fe366abdbe1e5c95|
|1494|open|false|d87eca9dd4f7418d6696a4bb12d9385d89b156a6|
|1496|open|false|b344a5111a4daaa682fd573816ce98bcf7fbf6ad|
Search PRs for 1336 state all returned these ten; not proof no unlinked TX PR exists. #1494 identifies fallback concern; #1475 head correction reported Nov 15, not independently reproduced. Normalized timeline counts for 1475/1480/1483/1484/1486/1487/1491/1494/1496 were 15/0/0/2/0/1/0/0/0; no argilo authored entries seen there; separate review thread audit pending.
Pinned source excerpts: receiver.cpp stop around line 168; set_input_device around 182; dummy source or src.reset around 214–223; source creation around 227. CMake FORCE_QT5/6 around 125, GNU Radio/osmosdr around 140; CI build matrix and packaging dependencies inspected. No actual build.
Adjacent issue details and admission in SCOPE.md. No competitor code reused.
