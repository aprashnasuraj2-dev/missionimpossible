# Superseded review candidate failure — 933832a7bb7fd6e901ea7389589141313bd30b51

Date: 2026-12-03

## Scope

This file preserves the first exact-head qualification failure of the squash-ready review surface. The failed candidate is superseded; no pass credit is transferred from it.

Superseded review SHA: `933832a7bb7fd6e901ea7389589141313bd30b51`

## Exact observed failures

Four management runtime workflows reached the same build failure before their runtime harnesses executed:

- RX handoff runtime run `47079817899`, job `144160505297`
- Receiver descriptor runtime run `47079818054`, job `144160504955`
- IQ topology runtime run `47079818051`, job `144160506938`
- WAV/UDP handoff runtime run `47079817922`, job `144160506370`

Every raw log checked out exact candidate `933832a7bb7fd6e901ea7389589141313bd30b51`, then failed compiling:

```
tests/tx_graph_session_test.cpp:24:10:
fatal error: gnuradio/blocks/vector_sink_c.h: No such file or directory
```

The process exited with code 2. None of these four jobs reached the runtime harness, so they provide no evidence for or against RX handoff, descriptor truth, IQ topology, or stream handoff behavior.

## Diagnosis

This was a test-suite GNU Radio portability defect. Other TX tests in the same tree already include the portable `<gnuradio/blocks/vector_sink.h>` header while using the `gr::blocks::vector_sink_c` alias. `tx_graph_session_test.cpp` alone retained the obsolete specialized header name.

## Narrow correction

Engineering commit:

`f82eca6ab06fcf4c69632767f49c62113727c402` — `test(tx): use portable GNU Radio vector sink header`

Only `tests/tx_graph_session_test.cpp` changed:

```diff
-#include <gnuradio/blocks/vector_sink_c.h>
+#include <gnuradio/blocks/vector_sink.h>
```

No production runtime code changed.

A new one-commit review candidate was constructed directly on unchanged upstream:

- review SHA: `8613ea502998c77d4e290c9ace6451e05cf08718`
- engineering SHA: `f82eca6ab06fcf4c69632767f49c62113727c402`
- exact shared tree: `86e1e125c01e884d115887745a3900a6c14ddede`
- upstream parent: `5f5c9afc6f4d27eabdc45dcf2d9c050781de5555`

Exact-head qualification is restarted from the new review SHA. No earlier result is promoted as final-candidate evidence.
