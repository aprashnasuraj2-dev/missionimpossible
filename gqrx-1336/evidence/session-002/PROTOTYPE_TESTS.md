# Session 002 dependency-free prototype evidence

These results validate design primitives only. They are NOT Gqrx candidate tests and do not use GNU Radio, Qt or SDR hardware.

Sources under experiments/source-bridge-prototype:
- bounded_ring_buffer.h SHA256 9f007d0051a13115042477e4d1dbe5f03dbedb002829f48fad5daeb15600f62e
- radio_transition.h SHA256 e24e3815c721314d436aa19c8a737089e42c4548c444670db1816568ceef50fc
- test_prototypes.cpp SHA256 14e4253ad2cd499ac7d702e3b8941a2a775c6b4f6774bd4bff4a87a020eea020

Normal command:
c++ -std=c++14 -O2 -Wall -Wextra -Werror -pthread test_prototypes.cpp -o test_prototypes
./test_prototypes
Observed output: prototype tests: PASS
Binary SHA256 f498caf586cf9045dce830282613f86331d85444d64a3dd7e16796136300fb13
Log SHA256 30d611f9fa7a8d9ddb4efece5d1501e3ef7a75782068370576d9eabefe33e10a

The test source executes:
- ring basic, oversized push, resize and stop wakeup cases;
- concurrent producer/consumer with 200,000 monotonically increasing sequence values, asserting consumed + dropped = 200,000 and preserved monotonic order;
- 1,000 successful RX->TX->RX ownership cycles;
- injected failures at stop/release RX, acquire/start TX;
- injected failures at stop/release TX, acquire/start RX;
- ownership invariants disallow simultaneous RX/TX ownership and running-without-ownership.

ASan + UBSan command:
c++ -std=c++14 -O1 -g -Wall -Wextra -Werror -pthread -fsanitize=address,undefined -fno-omit-frame-pointer test_prototypes.cpp -o test_prototypes_asan_ubsan
ASAN_OPTIONS=detect_leaks=1 UBSAN_OPTIONS=print_stacktrace=1 ./test_prototypes_asan_ubsan
Observed: prototype tests: PASS; no sanitizer finding in output.
Binary SHA256 da74cb9f3c92ec716435b511929ab1aae48b8906f80213799ba536f8660bb092
Log SHA256 9876629ea67c155fcc8d86ffa49239cacf446524fe26dd873f39160bedfd41e3

TSan command:
c++ -std=c++14 -O1 -g -Wall -Wextra -Werror -pthread -fsanitize=thread test_prototypes.cpp -o test_prototypes_tsan
TSAN_OPTIONS=halt_on_error=1 ./test_prototypes_tsan
Observed: prototype tests: PASS; no TSan finding in output.
Binary SHA256 4a0fadceb90984a4f5124f21bc86fac12f1dd101e480d7ac1896c6f16a221384
Log SHA256 db4beb59111e11b2840c2de07fa4fd2d7d07239204241674e566854882dd08da

Caveat: prototype state recovery does not prove radio RF-off, driver buffer flushing, Gqrx graph correctness or UI-thread behavior.
