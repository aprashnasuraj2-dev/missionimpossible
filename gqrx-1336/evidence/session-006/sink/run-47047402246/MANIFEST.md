# Fail-closed TX sink boundary qualification — runs 47046958592 / 47047402246

Production candidate: `305ff7dce3f5244abdfd0fa6e78b85e4c5063e76`
Feature commit: `89137385c5a96c206395a65ec906d17d33859564`
Link-fix commit: `305ff7dce3f5244abdfd0fa6e78b85e4c5063e76`

## Negative portability evidence

Run 47046958592 failed on newer GNU Radio environments because the new foundation test linked gr-osmosdr without explicitly linking the GNU Radio runtime dependency needed by tx_sink_session.cpp. Representative linker failure:

`undefined reference to symbol '_ZTIN2gr11hier_block2E'`
`libgnuradio-runtime.so... DSO missing from command line`

Ubuntu 20.04 happened to succeed via different transitive linkage. That inconsistency was treated as a real portability defect, not ignored.

Commit 305ff7dce3f5244abdfd0fa6e78b85e4c5063e76 adds the explicit GNU Radio blocks/runtime linkage required by the test.

## Final qualification

Run 47047402246 completed success across Ubuntu 20.04/22.04/24.04/26.04 × PulseAudio/PortAudio/Gr-audio plus Ubuntu 24.04 ASan+UBSan. Each cell checked out exact candidate 305ff7dce3f5244abdfd0fa6e78b85e4c5063e76, required exactly five CTests and passed 5/5.

Representative Qt5 evidence: Ubuntu 20.04, CMake 3.16.3, Qt 5.12.8, foundation test linked and passed.
Representative Qt6 evidence: Ubuntu 22.04, CMake 3.22.1, Qt 6.2.4, foundation test linked and passed.
Sanitizer: gqrx_tx_foundation_test including tx_sink_session.cpp built and passed; no ASan/UBSan finding appeared in inspected output.

## Proven software properties

- Unsupported/RX-only descriptors are rejected before factory open; `rtl=0` yields zero factory calls.
- Empty, index-only and mixed-backend descriptors fail closed.
- UHD, HackRF and Soapy Pluto descriptors are normalized to stable construction descriptors without RX-only/cosmetic arguments.
- The exact normalized descriptor is what the fake sink factory receives.
- Invalid settings are rejected before open.
- Actual returned sample rate is validated and used for post-open settings validation.
- Manual-gain mode and device-reported gain range are required.
- Normalized gain 0..1 is mapped to the advertised dB range; nonfinite/out-of-range normalized controls and invalid ranges are rejected.
- Any failure after a sink may have opened is classified `uncertain`, not falsely `not_acquired`.
- Repeated acquire while ownership is held is rejected; release clears software ownership state.

These tests do not prove a real USRP/HackRF/Pluto was selected, that physical ownership is exclusive, or that RF ceased after releasing the software handle. Those remain hardware/lifecycle gates.

## Run 47047402246 retained artifacts

Sanitizer: 15691477626 — sha256:5b7c2e9b0951c3f743771489f6bd75e3da9592ab1ea75e23d9711155189223

Matrix artifacts:
- 15692210379 — sha256:3d77e3f5efd1ca18649b8c06757b63702e0896ff71cf1456388d77a20789307e
- 15691755681 — sha256:bd4a34a80f82385819352f6e4401e545fa5e4e3045b2918088e5c158be2e2883
- 15691747219 — sha256:338fbba034ae17ab6691a5929b78812f9506c9cd7673c8ea4ebc42edb77f3b6c
- 15691690667 — sha256:117ede87f4d6f559afbbd19755cf8910ea5b5a88a2c9993995a67621f0462a7d
- 15691672189 — sha256:74c4b3e5d0dbbe3422e6d26923bbf4391b1b6af0d3f6bc9ce7a4dc83b3de601f
- 15691657341 — sha256:abd460bb18b9ee9a22e839ffcb344d10ee2fe0b9ff3ad159f65f4727e576c640
- 15691572437 — sha256:fb7b060d09a0697305b4f9f1fe6e997038be944743322bb7b4848e11d542252b
- 15691532533 — sha256:13f39181aaba636601c833ab513545e9daef27c48192b1b7d31fffc5b88ae74b
- 15691486414 — sha256:7650f848186b8426fcb267d709ec8e87770b7e4402eb3889145c7f6655e0e883
- 15690867688 — sha256:4db60091d797d1c6ca054ba4c0386b1941c93fe1bcffb9738c780a20eb3aac8b
- 15690813151 — sha256:a132d1dcd4187191ce51f4e40efc743e1fa23516e91aef0ebda954a0280b713c
- 15690593227 — sha256:a2fd5c43859ab8a9142356efa13f9eb4c67b4ea4d3f9a42d4445cc2d658329e5

Acceptance consequence: TX-06, DEV-04 and DEV-05 qualify as PASS_SOFTWARE. DEV-01/02/03/07/08 and all RF-off claims remain unqualified.
