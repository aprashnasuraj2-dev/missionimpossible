# TX burst-drain qualification — run 47046630892

Production candidate: `3bd22379b800f32dfa14a1afd8db66aa8198567d`
Workflow run: `47046630892`
Workflow commit: `1f2e6e2f08b6d0c284d5ef2f55691e133f1197d0`
Conclusion: success
Window: 2026-12-03T05:59:32Z — 2026-12-03T06:05:08Z

## Qualification history

- Run 47045492204 failed: the first drain/oracle combination did not establish a silent post-history tail.
- Run 47045936928 failed with a concrete 48 kHz counterexample: 256 SSB drain samples left final-tail peak 0.0027494.
- Commit 966844cc908ca7e2e2a30351ba312fde737a1e08 made the TX PFB use `output_multiple(1)`, derived drain from actual PFB history, and added end-marker/boundary tests.
- Run 47046190294 succeeded for that intermediate design.
- Commit e9e7adc17bb88bbfa4dbb4fcee6c3b3a3cf44fa8 increased SSB history displacement from 256 to 257 samples.
- Commit 3bd22379b800f32dfa14a1afd8db66aa8198567d aligned the drain-budget test with the full 257-sample Hilbert history.
- Run 47046630892 is the final qualification for the current drain candidate.

## Observed sanitizer metrics

All five CTests executed and passed; no ASan/UBSan finding appeared in inspected output.

| Output rate | Drain inputs | Output samples | Payload-equivalent output | Final magnitude |
|---:|---:|---:|---:|---:|
| 48,000 | 257 | 9,857 | 9,600 | 0 |
| 96,000 | 269 | 19,738 | 19,200 | 0 |
| 480,000 | 269 | 98,690 | 96,000 | 0 |
| 1,920,000 | 269 | 394,760 | 384,000 | 0 |
| 2,400,000 | 269 | 493,451 | 480,000 | 0 |

End-marker tests place energy in the final 16 payload samples and verify measurable energy survives beyond the nominal payload boundary while the final sample returns to zero. This proves software burst completeness for the tested graph and rates; it does not prove device/driver buffers are drained or RF is off.

## Artifact digests

- sanitizer: 15690213755 — sha256:83947469dc97b76cf808879a0f951c7ea82a880a1d0639d7a917360b013970f1
- Qt5/20.04 examples and all remaining 12 matrix artifacts are retained on run 47046630892; the complete artifact ID/digest set was captured during qualification.

Acceptance consequence: TX-05 qualifies as PASS_SOFTWARE. LIFE-06 remains PARTIAL because hardware/driver tails and end-to-end latency distributions are not qualified.
