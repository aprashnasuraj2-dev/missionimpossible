# Mixed-backend identity qualification — run 47041009241

Exact production candidate: `b84072a4f690bcc689079671dccc8da0175918b9`.

Result: all 12 Linux matrix jobs (Ubuntu 20.04/22.04/24.04/26.04 × PulseAudio/PortAudio/Gr-audio) and the Ubuntu 24.04 ASan+UBSan job completed successfully. The strict workflow required full Gqrx build plus exactly three executed CTests in every matrix cell. Sanitizer raw log for job `144029040465` was inspected: the actual three `gqrx_tx_*` targets built, exactly 3 tests were discovered, and 3/3 passed with no ASan/UBSan finding in the test output.

Job IDs: sanitizer 144029040465; 26/Pulse 144029040713; 22/Port 144029040808; 22/Gr 144029040816; 22/Pulse 144029040821; 20/Port 144029040865; 26/Port 144029040958; 24/Port 144029040968; 20/Gr 144029040977; 20/Pulse 144029040979; 24/Gr 144029040982; 24/Pulse 144029041058; 26/Gr 144029041093.

Artifacts (ID, name, digest):
- 15688950052 feature-foundation-10-Portaudio sha256:1fa1a709fd82132b08f8272acac555f939cb38baf360bea4e4e0b4775a2af9e9
- 15688765136 feature-foundation-4-Portaudio sha256:72e9108505ce53732cf6d29f2c4562db751d4f6146bb647e3180f36df7667bea
- 15688670032 feature-foundation-8-Gr-audio sha256:b6a9ccdfc00c2ad80f1a456ec721a9e7469cae13b4cdeb065a7f9c579e96edbb
- 15688665941 feature-foundation-11-Gr-audio sha256:c4ff23eaf889fa93fa0c6f520cc4c9605ec6fbbe69753ff8b628c385cae6238a
- 15688490163 feature-foundation-1-Portaudio sha256:3780a30544521b52a3b682f86c8f7638ab5e797427c29011a51c44ccafd8aa4c
- 15688485364 feature-foundation-0-Pulseaudio sha256:22aeaf0dd72fbe7f80e0cd10569921bb5d1a3159ef995e73e8da78796ca8fc34
- 15688283929 feature-foundation-3-Pulseaudio sha256:a02342b8e1cdf5d9787f84d0f4eb52fc30a9718adc97a8eac74f4235ad8005f4
- 15688269315 feature-foundation-7-Portaudio sha256:0f83340bdf8893eeb71a19c9249870ab27c031c8a17c23fa296f6bd46c48ead3
- 15687894142 feature-foundation-6-Pulseaudio sha256:056329f963efe7774671e0c40a04ea9aec1382728b4bc5fd2844ad16e05246a5
- 15687444783 feature-foundation-sanitizer sha256:aa90fe42148370d5ece64999bce4faba0d8aa7dab2687cf438b8dee8bad8e924
- 15687413984 feature-foundation-9-Pulseaudio sha256:5395ac0bc607d83a5e78e1de33e2b075a4b024696dcdaa0dcb73b1a2d14b4d67
- 15687303947 feature-foundation-2-Gr-audio sha256:36ae6c3c651732f0e552e4f49312044e744abd57f6ccf695eba41b4f70ee3164
- 15686849353 feature-foundation-5-Gr-audio sha256:7fba63914ccedcd8e4e1f47168429b23fdda47beac2e70e36f9ef6bf957698e5

This run qualifies the mixed-source-backend rejection logic in software only. It does not validate RF transmission or physical device identity.
