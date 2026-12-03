# Live upstream and contribution-policy recheck

Date: 2026-12-03

## Verified upstream state

Repository: `gqrx-sdr/gqrx`

Live `master` is still exactly:

`5f5c9afc6f4d27eabdc45dcf2d9c050781de5555`

Commit message: `Switch CMake generator to MSYS`
Commit author/committer date: 2026-11-23T20:37:48Z.

Therefore the production branch remains based on the current upstream master; no rebase drift exists at this checkpoint.

## Issue #1336 live state

Issue `gqrx-sdr/gqrx#1336` remains open and was last reported by GitHub as updated 2026-11-12T06:43:10Z.

The original feature request still asks for:
- basic AM/SSB/NFM TX;
- GUI PTT plus keyboard PTT;
- Hamlib rigctl PTT;
- TX power and microphone/input gain where supported;
- initial USRP/UHD, HackRF One and PlutoSDR support;
- explicit rejection/disablement for RX-only devices;
- ability to disable TX completely/per device;
- optional telemetry only where the driver/device supports it.

Maintainer `argilo`'s concrete technical concerns remain:
- burst start/end samples can be dropped;
- buffered tail samples can reappear on the next transmission;
- padding/settling can be device-specific;
- T/R switching can be slow;
- GNU Radio latency must be controlled;
- many SDRs require external amplification/filtering and software alone cannot imply clean over-air RF;
- merge consideration depends on maintainability and performance.

The bounty owner also explicitly states that new submissions should be actual human-developed work rather than more vibe-coded PRs, ideally with SDR hardware testing. This is a submission/eligibility gate, not evidence that software-side automated qualification is invalid.

## Mission consequence

No upstream post, issue comment, PR, BountyHub claim or maintainer contact was made by this mission.

The mission can continue engineering and software qualification autonomously, but final submission readiness requires:
1. substantive human review/understanding of the final diff and architecture;
2. truthful disclosure of AI assistance if applicable;
3. physical SDR behavior to remain PENDING/UNVERIFIED until actually measured;
4. no claim that software tests prove RF cleanliness, exact T/R latency or driver-buffer drain.
