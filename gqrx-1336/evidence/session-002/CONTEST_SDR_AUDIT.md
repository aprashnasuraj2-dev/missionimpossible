# argilo/contest-sdr audit — Session 002

Repository `argilo/contest-sdr`, observed master `38728b6576ae5dc344159663c31320fb1b232c3b`.
Read README.md and B200, HackRF, Pluto, bladeRF, Lime transceiver wrappers.

Facts:
- RX is stopped/waited before TX and restarted afterward.
- wrappers use 50 ms sleeps around TX execution.
- HackRF CW tail: 20 zero samples.
- bladeRF CW tail: 5 zero samples.
- LimeSDR CW tail: 80 zero samples.
- inspected B200 and Pluto wrappers have no analogous explicit tail-zero append.
- architecture uses separate RX/TX flow graphs.

Inference only: device-specific historical padding argues for per-device validation rather than one universal Gqrx constant.

No contest-sdr or competing PR implementation code was copied.
