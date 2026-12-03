# Gqrx #1336 engineering and validation record

This directory contains engineering notes, qualification harnesses, evidence, and review material for the Gqrx transmit-support work associated with issue #1336.

- Production fork: https://github.com/aprashnasuraj2-dev/gqrx
- Upstream: https://github.com/gqrx-sdr/gqrx
- Pinned upstream base: `5f5c9afc6f4d27eabdc45dcf2d9c050781de5555`
- Engineering branch: `feature/gqrx-1336-tx-lifecycle`
- Engineering head: `e8671bec7d8a73868ccd28ae87f0c801c99e60b5`
- Clean review branch: `review/gqrx-1336-tx-support`
- Review candidate: `d0f2231dc6f358588d15ac81510b8e97e004dea2`
- Shared engineering/review tree: `8f2bbc05a03954c9781f1f22dc5e49afad22805e`

The project focuses on half-duplex RX/TX ownership, stable device identity, bounded microphone/DSP epochs, GUI/keyboard/rigctl control, recording-safe handoff behavior, shutdown ordering, and deterministic software qualification.

Use `SCOPE.md`, `DESIGN_NOTE.md`, `DECISIONS.md`, `ACCEPTANCE.tsv`, `VALIDATION.md`, `SESSION_REGISTER.md`, and `evidence/session-008/` as the technical record.

Keep this repository limited to engineering facts, reproducible evidence, and documented limitations.
