# RCS control diagnostics — clean hosted execution

Workflow: .github/workflows/rcs-control-diagnostics.yml
Branch: session/rcs-engineering analysis-002

## Run 1 — behavior/evidence baseline
Run ID: 46646646747
Head SHA: 657bb0b440054944c210a3723f2080d928437f9c
Conclusion: success
Run URL: https://github.com/aprashnasuraj2-dev/missionimpossible/actions/runs/46646646747
Job ID: 142639571406
Artifact ID: 15487438617
Artifact name: rcs-control-diagnostics
Artifact digest: sha256:2cb5d44fb54f1977d66c9e2fdeca291842858626524d7b5063864f6eed3ec4c5
Artifact expires: 2027-03-01T12:29:32Z

Environment:
- Ubuntu 26.04.1 LTS runner image 20261122.9.1
- Python 3.13.18
- Temurin OpenJDK 17.0.21.1+2
- Kotlin compiler 1.9.0
- Git 2.56.1

Executed results:
- tools/test_validate_checkpoint_ledger.py: 12 tests, OK.
- tools/validate_checkpoint_ledger.py: validation passed, 103 checkpoints, manifest verified=True.
- Exact EapAkaService.kt Git blob verified as 2a8790fcf4c704e73c199d4cfb188108eea318f0.
- tools/verify_eap_protocol_boundaries.py: overall success; exact source 3/14 expected-regression failures, exact-end-only 1/14, mandatory-only 2/14, combined temporary guard 0/14.
- tools/verify_sim_response_boundaries.py: overall success; exact source 10/15 expected-regression failures, temporary semantic-length guard 0/15.
- No Android instrumentation, physical-device, live-SIM, or live-RCS execution occurred.

SHA-256 recorded by the run:
- tools/validate_checkpoint_ledger.py: 91547aeb1eea6c1fda2739a2bdff14f029eb32979a0f3b36184724de61b50a08
- tools/test_validate_checkpoint_ledger.py: 5a1950feeb10cdac3b4075e424dc74d94274f6e768232ce3cbdaa0d32abb2068
- tools/verify_eap_protocol_boundaries.py: 7b23e85c4810d6acd195807cc8f5c5482f2b30e563c726b25c4f293de5f9a82d
- tools/verify_sim_response_boundaries.py: f559d20fae3e2e3ef71ef9705750b499f3a141bedf9eec433edc4917efa71bae
- fetched exact EapAkaService.kt: 5ed7b48ecda9a7a1b563f743326d019cbb35f0de09914322f09b45eb400f553b
- eap protocol output: cd9575fb6f72b8dcf6d5b225ec47381c26bcf6e44b186f64e2ab54de4c79fbf6
- USIM response output: d771c34732caa1e9b7782972bb9dc60cd7e2dff1ae0064e426813af4919b45cd

## Run 2 — reproducibility after protocol-compliance documentation
Run ID: 46646718180
Head SHA: 243d8b9de9f317cd080356a3aaa657be78d4c9c6
Conclusion: success
Run URL: https://github.com/aprashnasuraj2-dev/missionimpossible/actions/runs/46646718180

This second run confirms the diagnostic workflow remained green after the research note commit. It does not add Android or physical-device validation.
