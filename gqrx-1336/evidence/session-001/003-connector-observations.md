# Connector observations (transcribed summaries, not raw shell output)

2026-12-03. Read-only GitHub connector calls succeeded.

- `get_repo(repository_full_name="aprashnasuraj2-dev/gqrx")`: default branch master, public, push permission true. No mutation performed.
- `fetch` at `https://api.github.com/repos/gqrx-sdr/gqrx/branches/master` and `https://api.github.com/repos/aprashnasuraj2-dev/gqrx/branches/master`: both SHA `5f5c9afc6f4d27eabdc45dcf2d9c050781de5555`, tree `71e09e4cb27cc2e036c9f1c500dcd6db136aed86`.
- `fetch_pr_comments` for 1475,1480,1483,1484,1486,1487,1491,1494,1496 returned respectively 15,0,0,2,0,1,0,0,0 timeline entries; no entry authored by argilo found in returned timelines. Separate review-thread verification pending.
- `fetch_file` at pin: CMakeLists.txt blob `18ea653031241b459566461a834a824c32213867`; ci.yml `5e85729b624b7f51c98023a82fa206b1d450201c`; build.yml `6fdde15291ad02106ec73b3f374ffe60e42fff2d`; receiver.cpp `9bdf979ff348dba991d8c45b58d2a890fd7688bc`; receiver.h `d3e8834c795c87e6abe02c70d344c82f6fb90e7f`; mainwindow.h `5151bb2c15ef732bb4ed6eed83ffcedbdedfc169`; remote_control.cpp `d76b313f2b758302fa0598afda29a8279f34b99a`. Relevant excerpts inspected, not complete source audit.

These are reference observations, not test or measurement evidence. Raw shell evidence is in separate log files.
