# Session 003 — production foundation evidence

Date: 2026-12-03. These results cover dependency-free production foundations only. They are not full Gqrx, GNU Radio, Qt or SDR hardware qualification.

## Production branch
Repository: aprashnasuraj2-dev/gqrx
Branch: feature/gqrx-1336-tx-lifecycle
Base: 5f5c9afc6f4d27eabdc45dcf2d9c050781de5555

Commits:
1. ef21bf7384ac74488deba291fae9972a0f3416db — test(tx): add bounded queue and fail-closed transition foundation
2. e28e46f5ec164f4dae7dc47c055f0610dc80bb08 — feat(tx): reject ambiguous transmit device identities
3. aa7c24ad0e76a90ea237713180fce8eab33ba659 — test(tx): bound queue waits for clean graph shutdown

Fork master remains at the pinned upstream base. No PR/comment/claim was created.

## Local foundation tests
Environment: Debian 13 container, C++14, pthreads. Full Gqrx dev dependencies remain unavailable.

After the device-identity commit, optimized, ASan+UBSan and TSan variants all printed:
    tx foundation tests: PASS

After timed-wait addition, commands:
    c++ -std=c++14 -O2 -Wall -Wextra -Werror -pthread -Isrc tests/tx_foundation_test.cpp -o tx_foundation_test
    ./tx_foundation_test
    c++ -std=c++14 -O1 -g -Wall -Wextra -Werror -pthread -Isrc -fsanitize=address,undefined -fno-omit-frame-pointer tests/tx_foundation_test.cpp -o tx_foundation_test_asan_ubsan
    ASAN_OPTIONS=detect_leaks=1 UBSAN_OPTIONS=print_stacktrace=1 ./tx_foundation_test_asan_ubsan
    c++ -std=c++14 -O1 -g -Wall -Wextra -Werror -pthread -Isrc -fsanitize=thread tests/tx_foundation_test.cpp -o tx_foundation_test_tsan
    TSAN_OPTIONS=halt_on_error=1 ./tx_foundation_test_tsan

Observed output in each run: tx foundation tests: PASS.
No sanitizer finding appeared in stdout/stderr.

Timed-wait source hashes:
- bounded_sample_queue.h SHA256 0feb97ffd2b8c29c749d47b8913703fdc3fd0d4fee936f421a0731fabf2d4b17
- tx_foundation_test.cpp SHA256 07bc29308b10ac00ab5e8ca4b7bc281c6222ddc2cf9ed2364e4b46fcb2d5e4b3
- optimized binary SHA256 b9b041c71eab45f83866b7acd5c3ae68817b3f026f763bc0633080c98696a0dd
- ASan/UBSan binary SHA256 a64031a24c799562c866e0f5774caff8a3e0f1ee88239fa443a631cac87d69bc
- TSan binary SHA256 90a4fc5df25cbf5663eac1013294abf870f27fd4391cbdddea8e672333d780cf

The test suite covers:
- drop-oldest queue semantics and newest retention on oversized input
- resize semantics
- 200,000-item concurrent producer/consumer accounting and monotonicity
- indefinite wait wakeup
- bounded wait timeout, immediate data return and stopped-state return
- 1,000 successful RX/TX ownership cycles
- failure injection for RX stop/release, TX acquire/start/stop/release and RX recovery
- no simultaneous RX/TX ownership in the model
- fail-closed FAULT state for uncertain teardown/ownership

## Queue microbenchmark
Synthetic benchmark only; not a Gqrx throughput result and not hardware evidence.
100,000,000 std::complex<float> samples, 8192-sample pushes, queue capacity 1,048,576 samples.

Five observed producer/consumer runs:
- 829.563 Msps / 6.6365 GB/s
- 850.323 Msps / 6.80258 GB/s
- 811.792 Msps / 6.49434 GB/s
- 844.559 Msps / 6.75647 GB/s
- 976.953 Msps / 7.81563 GB/s

The unpaced producer outran the consumer and intentionally exercised drop-oldest behavior; each run satisfied consumed + dropped = 100,000,000. This does not establish Gqrx end-to-end latency or prove the bridge is acceptable at any SDR rate.

Benchmark source SHA256 1ffb5459572c91dcdd4ec68c2265401fe2734833801db2bf2ae6753d99415b34
Binary SHA256 2dc1e223d8d10a257baeef4e5bb953ca2fbbbda5c61e867d6fe82a25f4f499f6
Log SHA256 ddb7f1b096373d5e9c2582afda0e6baa8abb1ed7a8ed4f25d2d16bd439ef559d

## Remaining qualification gap
These tests do not compile or execute the complete Gqrx target. GNU Radio, gr-osmosdr and Qt development headers/libraries remain unavailable locally and the connector cannot trigger the prepared Actions workflow. GNU Radio-dependent production integration must remain unqualified until a real build runner executes it.
