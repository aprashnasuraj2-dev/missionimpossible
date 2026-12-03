# GNU Radio modulation qualification manifest

Production candidate: `0cbb5bf8d13b2d4cdda35529cf9647ccaab61181`
Production branch: `feature/gqrx-1336-tx-lifecycle`
Final successful workflow run: `47043413211`
Mission workflow commit: `1bf88525c9e477fc773c54fa9b635c6e13beee3c`
Run conclusion: success
Run window: 2026-12-03T05:33:11Z — 2026-12-03T05:37:56Z

## Qualification history

- `47042263209`: failed. Common real portability defect: test included nonexistent GNU Radio typed vector headers.
- `74105b7480461d6b4e549e73e697d1f98f9ead74`: portable-header correction.
- `47042660322`: successful 12-cell Linux matrix + ASan/UBSan with four tests.
- `0cbb5bf8d13b2d4cdda35529cf9647ccaab61181`: test-only metric closure.
- `47043413211`: successful final run with retained numerical modulation metrics.

## Artifact IDs and digests

| Artifact | ID | SHA-256 digest |
|---|---:|---|
| feature-foundation-10-Portaudio | 15690340045 | dfc7faec5f2a30396d9a9bb1038451d71274b013e1a57bcbb2a42cbeffc0c746 |
| feature-foundation-11-Gr-audio | 15689893202 | d6f8e8b2314af96e9237b2aa551bcda5d5d69e8667d495ae68ffd58d40583e49 |
| feature-foundation-4-Portaudio | 15689861363 | 0c6351d2c2ef83ef37404cda7130016fdc816390405585b745b88147ef74d904 |
| feature-foundation-1-Portaudio | 15689716494 | 5eacf02d67cd63a9934e0bdf87486f0dcbc7b53e1e3a17e3683246226369b55b |
| feature-foundation-9-Pulseaudio | 15689706576 | 4500c48065694b00dae5bc8e9a046a1d12bc953fcc9d5c851bde92e8462b70c8 |
| feature-foundation-2-Gr-audio | 15689477311 | 18b01092485334540f5609d62555c2c389310492ff4128aa23a93026af9a1c07 |
| feature-foundation-7-Portaudio | 15689381717 | 00fbe5ac9901d352863f9931b16eee1182032d879bce0af14d1c201c33da8e5d |
| feature-foundation-0-Pulseaudio | 15689362299 | 47e8e6914eada5bfee1733fe2af7d46c649c5cee828a40ccf7d4bbfd07f29f34 |
| feature-foundation-3-Pulseaudio | 15689217590 | 0710d47de24cc5d83c72d7bb45b1025ed93579a9275136527e7ae166d2b31348 |
| feature-foundation-5-Gr-audio | 15689196931 | 83aaf8abbdd76fc090a71a0b97bbb690b4777e42948a6188801843976a392b5f |
| feature-foundation-8-Gr-audio | 15688924828 | a5a7063a54d7dc7b65a237ca5ba523dbcbe970f5d684d82c027c4d79eadd5cf1 |
| feature-foundation-sanitizer | 15688809595 | b682441262a5f0cac368fac9755b9f32041cf812a8f5ddfde28cce827adab96d |
| feature-foundation-6-Pulseaudio | 15688467596 | ed2bb017f1eb74699aea5e0a7e50a89c8a6ae77865e66c17adc4dc336a846827 |

Artifacts are GitHub Actions evidence retained by the workflow. The committed excerpts in this directory preserve representative exact log lines and do not replace the full artifacts.

## Scope

Qualified: deterministic software AM/USB/LSB/NFM modulation at 48 kHz; Qt5/Qt6 Linux full-build compatibility; three practical Linux audio backends; ASan+UBSan for the four registered tests.

Not qualified: complex rate conversion, SDR sink creation, physical identity, half-duplex ownership, GUI/RPC, device T/R timing, stale hardware buffers, device-specific padding, RF chain or RF-off.
