# Stable TX locator normalization evidence

Production commit: 6e2e6e5e199e09090c7b7a4ef736c6e622844200
Parent: 9ef48fc63b4caf0fdc9ce295becc36dd8b012077

Exact committed/local-tested files:
- src/applications/gqrx/tx_device_identity.h
  - git blob: 3c474947f03ccf41862ab7f8cff00b3f059f6f41
  - SHA256: c525cdf0ace16dc193f5f1ea5e662bae4482eb82c2a44c8a42f94adf6990ced7
- tests/tx_foundation_test.cpp
  - git blob: 928808b244ffe6f44cfaa52e047affa6b103607f
  - SHA256: 9a50ae3dfd6e82dcfa4b271311cf1df0ce6542ba1204092484d98c7fa4619d67

Local commands were the same foundation matrix already recorded:
- C++14 optimized with -Wall -Wextra -Werror -pthread
- ASan+UBSan with leak detection and stack traces
- TSan with halt_on_error=1

Observed output in all three normalization runs:
    tx foundation tests: PASS
Captured log SHA256 for each run: 5d36ef7434203a7878e11fc1b2191cfcd40acb9a1fd5c80fa380ffd967dabaf4

Normalization cases exercised:
- UHD serial with RX-only recv_frame_size/subdev -> {uhd, serial}
- HackRF serial with buffer option -> {hackrf serial}
- Soapy Pluto enumeration index + label/buffer + URI/hostname -> index/options removed; driver lowercased; stable URI/hostname retained
- unsupported RTL -> unsupported and normalized map cleared
- classifier still rejects index-only HackRF, unstable Pluto, RX-only/file/unknown and multi-backend strings.

No osmosdr sink is created by this commit. This is RF-inert software evidence, not hardware qualification.
