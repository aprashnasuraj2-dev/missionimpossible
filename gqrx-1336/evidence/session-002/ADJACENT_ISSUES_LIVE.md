# Adjacent issue qualification — 2026-12-03

## #1445
Open. Third-party issue evidence reports a fake-driver/SoapyRemote reproduction: 0.5.3 aborts with the original-style runtime_error; 0.5.4 including merged SoapyRemote #112 returns an error and survives. AsciiWolf says merged SoapyRemote #112/#113 may already address the original issue and is unsure whether further Gqrx changes are needed.
Decision: defer from combined TX PR. Re-admit only after a fresh current-stack Gqrx reproducer demonstrates a remaining Gqrx-owned failure plus common-root evidence. This is third-party evidence, not our reproduction and not RSPdx physical validation.

## #1467
Open; focused PR #1471 is open and mergeable. Its explanation matches our prior independent trace of configversion/demod migration and unchanged-QSlider audio gain application.
Decision: keep excluded from TX PR.

## #1442
Excluded: maintainer states remote F intentionally addresses receiver frequency rather than raw hardware center frequency.
