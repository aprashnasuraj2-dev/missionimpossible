# Session 003 continuation evidence

Production branch: feature/gqrx-1336-tx-lifecycle

Additional commits:
- 570f94687def1ad85f04ee70c6a2acfcb84bc7e4 requester PTT ownership
- 9ef48fc63b4caf0fdc9ce295becc36dd8b012077 producer activity accounting

Local requester-ownership test hashes:
- tx_transition.h SHA256 7c895d075027ee7e6859042e484ff224d9fa0cb58cede7a351f5f801e164b215
- tx_foundation_test.cpp SHA256 4b83edfcfa4b6cbb488eb716b83969dc58021270d924f4cf1409f39386c0416c
- optimized/ASan/TSan outputs each: tx foundation tests: PASS

Local activity-counter test hashes:
- bounded_sample_queue.h SHA256 068e436f62f457b821499ce641e2add5e880bffeeafec7abad9ce8ae3744e6a0
- tx_foundation_test.cpp SHA256 fdf9fbd7b97001510c671c98ca0d8ab4a17cc5949a5bd95488eeb22048fcaa26
- optimized/ASan/TSan outputs each: tx foundation tests: PASS

Rejected experiment:
Changing wait_pop/wait_pop_for to refuse buffered samples whenever running=false caused the concurrent drain test to hang: the consumer loop observed queued data but the queue refused to return it. This was not committed. Correct design: retain generic queue drain semantics; IQ bridge source checks its own running flag after wake/copy and returns GNU Radio WORK_DONE without publishing copied samples, then clears the queue on the next start.

Hamlib current documentation confirms:
- T set_ptt accepts 0=RX, 1=TX, 2=TX mic, 3=TX data; t queries PTT.
- L/l levels include MICGAIN and RFPOWER; both are normalized 0.0–1.0.
This is protocol research, not a remote-control implementation test.
