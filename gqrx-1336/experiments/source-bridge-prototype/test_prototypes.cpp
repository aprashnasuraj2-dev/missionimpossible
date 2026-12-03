#include "bounded_ring_buffer.h"
#include "radio_transition.h"

#include <algorithm>
#include <atomic>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <string>
#include <thread>
#include <vector>

static void test_ring_basic()
{
    bounded_ring_buffer<int> q(4);
    const int a[] = {1,2,3};
    q.push(a, 3);
    int out[8] = {};
    assert(q.pop(out, 2) == 2);
    assert(out[0] == 1 && out[1] == 2);
    const int b[] = {4,5,6,7};
    q.push(b, 4);
    assert(q.size() == 4);
    assert(q.dropped() == 1);
    assert(q.pop(out, 8) == 4);
    const int expected[] = {4,5,6,7};
    assert(std::equal(out, out+4, expected));
}

static void test_ring_oversized_push()
{
    bounded_ring_buffer<int> q(3);
    const int a[] = {1,2};
    q.push(a, 2);
    const int b[] = {10,11,12,13,14};
    q.push(b, 5);
    int out[3] = {};
    assert(q.pop(out, 3) == 3);
    const int expected[] = {12,13,14};
    assert(std::equal(out, out+3, expected));
    assert(q.dropped() == 4);
}

static void test_ring_resize()
{
    bounded_ring_buffer<int> q(6);
    const int a[] = {1,2,3,4,5};
    q.push(a, 5);
    q.resize(3);
    int out[4] = {};
    assert(q.pop(out, 4) == 3);
    const int expected[] = {3,4,5};
    assert(std::equal(out, out+3, expected));
    assert(q.dropped() == 2);
    q.resize(10);
    assert(q.capacity() == 10);
}

static void test_ring_stop_wakeup()
{
    bounded_ring_buffer<int> q(8);
    std::atomic<bool> running(true);
    std::atomic<bool> returned(false);
    std::thread consumer([&](){
        int out = 0;
        assert(q.wait_pop(&out, 1, running) == 0);
        returned.store(true);
    });
    std::this_thread::sleep_for(std::chrono::milliseconds(10));
    running.store(false);
    q.wake_all();
    consumer.join();
    assert(returned.load());
}

static void test_ring_concurrent()
{
    bounded_ring_buffer<std::uint64_t> q(1024);
    std::atomic<bool> running(true);
    std::atomic<std::uint64_t> consumed(0);
    std::atomic<bool> ordering_ok(true);
    std::thread consumer([&](){
        std::uint64_t last = 0;
        bool have_last = false;
        std::uint64_t out[97];
        while (running.load() || q.size() != 0)
        {
            const auto n = q.wait_pop(out, 97, running);
            for (std::size_t i = 0; i < n; ++i)
            {
                if (have_last && out[i] <= last)
                    ordering_ok.store(false);
                last = out[i];
                have_last = true;
                consumed.fetch_add(1);
            }
        }
    });
    for (std::uint64_t base = 1; base <= 200000; base += 113)
    {
        std::uint64_t batch[113];
        const std::size_t n = static_cast<std::size_t>(std::min<std::uint64_t>(113, 200001-base));
        for (std::size_t i = 0; i < n; ++i) batch[i] = base+i;
        q.push(batch, n);
    }
    running.store(false);
    q.wake_all();
    consumer.join();
    assert(ordering_ok.load());
    assert(consumed.load() + q.dropped() == 200000);
}

struct fake_ops : radio_transition_ops
{
    enum op { none, stop_rx_op, release_rx_op, acquire_tx_op, start_tx_op,
              stop_tx_op, release_tx_op, acquire_rx_op, start_rx_op } fail_at = none;
    bool rx_owned = true;
    bool tx_owned = false;
    bool rx_running = true;
    bool tx_running = false;
    std::vector<op> calls;

    bool maybe(op which, std::string &error)
    {
        calls.push_back(which);
        if (fail_at == which) { error = "injected"; return false; }
        return true;
    }
    bool stop_rx(std::string &e) override { if(!maybe(stop_rx_op,e))return false; rx_running=false; return true; }
    bool release_rx(std::string &e) override { if(!maybe(release_rx_op,e))return false; if(rx_running){e="running";return false;} rx_owned=false; return true; }
    bool acquire_tx(std::string &e) override { if(!maybe(acquire_tx_op,e))return false; if(rx_owned||tx_owned){e="ownership";return false;} tx_owned=true; return true; }
    bool start_tx(std::string &e) override { if(!maybe(start_tx_op,e))return false; if(!tx_owned){e="no tx";return false;} tx_running=true; return true; }
    bool stop_tx(std::string &e) override { if(!maybe(stop_tx_op,e))return false; tx_running=false; return true; }
    bool release_tx(std::string &e) override { if(!maybe(release_tx_op,e))return false; if(tx_running){e="running";return false;} tx_owned=false; return true; }
    bool acquire_rx(std::string &e) override { if(!maybe(acquire_rx_op,e))return false; if(tx_owned||rx_owned){e="ownership";return false;} rx_owned=true; return true; }
    bool start_rx(std::string &e) override { if(!maybe(start_rx_op,e))return false; if(!rx_owned){e="no rx";return false;} rx_running=true; return true; }
};

static void assert_never_dual(const fake_ops &o)
{
    assert(!(o.rx_owned && o.tx_owned));
    assert(!(o.tx_running && !o.tx_owned));
    assert(!(o.rx_running && !o.rx_owned));
}

static void test_transition_success_cycles()
{
    fake_ops ops;
    radio_transition sm(ops);
    for (int i=0; i<1000; ++i)
    {
        assert(sm.key());
        assert(sm.current_state() == radio_transition::state::tx);
        assert_never_dual(ops);
        assert(sm.unkey());
        assert(sm.current_state() == radio_transition::state::rx);
        assert_never_dual(ops);
    }
}

static void test_key_failures()
{
    const fake_ops::op failures[] = {
        fake_ops::stop_rx_op, fake_ops::release_rx_op,
        fake_ops::acquire_tx_op, fake_ops::start_tx_op
    };
    for (auto fail : failures)
    {
        fake_ops ops;
        ops.fail_at = fail;
        radio_transition sm(ops);
        assert(!sm.key());
        assert_never_dual(ops);
        assert(sm.current_state() == radio_transition::state::rx ||
               sm.current_state() == radio_transition::state::fault);
        if (sm.current_state() == radio_transition::state::rx)
            assert(ops.rx_owned && ops.rx_running && !ops.tx_owned && !ops.tx_running);
    }
}

static void test_unkey_failures_fail_closed()
{
    const fake_ops::op failures[] = {
        fake_ops::stop_tx_op, fake_ops::release_tx_op,
        fake_ops::acquire_rx_op, fake_ops::start_rx_op
    };
    for (auto fail : failures)
    {
        fake_ops ops;
        radio_transition sm(ops);
        assert(sm.key());
        ops.fail_at = fail;
        assert(!sm.unkey());
        assert(sm.current_state() == radio_transition::state::fault);
        assert_never_dual(ops);
    }
}

int main()
{
    test_ring_basic();
    test_ring_oversized_push();
    test_ring_resize();
    test_ring_stop_wakeup();
    test_ring_concurrent();
    test_transition_success_cycles();
    test_key_failures();
    test_unkey_failures_fail_closed();
    std::cout << "prototype tests: PASS\n";
    return 0;
}
