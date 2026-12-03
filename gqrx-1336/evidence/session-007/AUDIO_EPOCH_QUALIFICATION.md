# Session 007 audio epoch qualification

## Failed precursor — run 47048986290

Candidate `b29fad2a0cd8884b63e007250977287c2d020c09`. Twelve Linux matrix jobs succeeded. Sanitizer job `144055794957` failed at qualification infrastructure: six tests were registered but the build command had not built the new epoch test executable. This failure is retained and was not reclassified.

## Clean final candidate — run 47049444520

Candidate `e911b5d5602117f04a90e25817d7771ffce95c5e`. Twelve Linux matrix jobs plus sanitizer all succeeded with exactly six CTests. Sanitizer job `144057348319` explicitly built `gqrx_tx_audio_epoch_test`, passed all six CTests and the standalone epoch executable.

This establishes software epoch isolation only. Driver/device queues, physical T/R turnaround, hardware padding and RF-off remain unverified.
