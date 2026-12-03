# IQ source-topology runtime result

Date: 2026-12-03
Candidate: `dbe0bf3423063d33f24dfeba5954f675caf2b249`

Verified from raw hosted workflow output:
- exact candidate SHA checked out;
- receiver driver completed source switch A -> B while IQ recording;
- decimation changed 1 -> 2 -> 1 while recording;
- driver printed `receiver IQ topology runtime: PASS`;
- recorded sample count: 501715 complex samples;
- first-window envelope power: 1 kHz = 0.022500000140491593; 2 kHz ≈ 1.68e-19;
- final-window envelope power: 1 kHz ≈ 3.30e-33; 2 kHz = 0.02250000012478357;
- analyzer printed `IQ recorder producer migrated across source/decimation changes: PASS`.

Interpretation: the corrected graph rehomes IQ recording from the old source to the new live producer and survives decimation topology changes in the deterministic software fixture.

Boundary: no RF hardware was involved. This does not prove physical device ownership, driver-buffer drain or T/R timing.
