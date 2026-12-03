/* Draft only: not yet compiled in the Gqrx toolchain. */
#include "iq_transport_bridge.h"

#include "dsp/bounded_sample_queue.h"

#include <atomic>
#include <chrono>
#include <memory>

#include <gnuradio/gr_complex.h>
#include <gnuradio/io_signature.h>
#include <gnuradio/sync_block.h>

class iq_transport_bridge_state
{
public:
    explicit iq_transport_bridge_state(std::size_t capacity_samples) :
        queue(capacity_samples),
        consumer_running(false)
    {
    }

    bounded_sample_queue<gr_complex> queue;
    std::atomic<bool> consumer_running;
};

class iq_transport_bridge_sink : public gr::sync_block
{
public:
    explicit iq_transport_bridge_sink(
        const std::shared_ptr<iq_transport_bridge_state> &state) :
        gr::sync_block("iq_transport_bridge_sink",
                       gr::io_signature::make(1, 1, sizeof(gr_complex)),
                       gr::io_signature::make(0, 0, 0)),
        d_state(state)
    {
    }

    int work(int noutput_items,
             gr_vector_const_void_star &input_items,
             gr_vector_void_star &output_items) override
    {
        (void)output_items;
        const auto *input = static_cast<const gr_complex *>(input_items[0]);
        d_state->queue.push(input, static_cast<std::size_t>(noutput_items));
        return noutput_items;
    }

private:
    std::shared_ptr<iq_transport_bridge_state> d_state;
};

class iq_transport_bridge_source : public gr::sync_block
{
public:
    explicit iq_transport_bridge_source(
        const std::shared_ptr<iq_transport_bridge_state> &state) :
        gr::sync_block("iq_transport_bridge_source",
                       gr::io_signature::make(0, 0, 0),
                       gr::io_signature::make(1, 1, sizeof(gr_complex))),
        d_state(state)
    {
    }

    bool start() override
    {
        d_state->queue.clear();
        d_state->consumer_running.store(true);
        return true;
    }

    bool stop() override
    {
        d_state->consumer_running.store(false);
        d_state->queue.wake_all();
        return true;
    }

    int work(int noutput_items,
             gr_vector_const_void_star &input_items,
             gr_vector_void_star &output_items) override
    {
        (void)input_items;
        if (!d_state->consumer_running.load())
            return WORK_DONE;

        auto *output = static_cast<gr_complex *>(output_items[0]);
        const std::size_t copied = d_state->queue.wait_pop_for(
            output,
            static_cast<std::size_t>(noutput_items),
            d_state->consumer_running,
            std::chrono::milliseconds(10));

        /*
         * A stop request may arrive while wait_pop_for() is copying samples.
         * Returning WORK_DONE means those copied bytes are not published to
         * downstream blocks. The next start() clears the queue before any new
         * output is produced, so stopped-period IQ cannot replay.
         */
        if (!d_state->consumer_running.load())
            return WORK_DONE;

        return static_cast<int>(copied);
    }

private:
    std::shared_ptr<iq_transport_bridge_state> d_state;
};

iq_transport_bridge::iq_transport_bridge(std::size_t capacity_samples) :
    d_state(std::make_shared<iq_transport_bridge_state>(capacity_samples)),
    d_sink(gnuradio::get_initial_sptr(new iq_transport_bridge_sink(d_state))),
    d_source(gnuradio::get_initial_sptr(new iq_transport_bridge_source(d_state)))
{
}

gr::basic_block_sptr iq_transport_bridge::producer_sink() const
{
    return d_sink;
}

gr::basic_block_sptr iq_transport_bridge::consumer_source() const
{
    return d_source;
}

void iq_transport_bridge::clear()
{
    d_state->queue.clear();
}

void iq_transport_bridge::resize(std::size_t capacity_samples)
{
    d_state->queue.resize(capacity_samples);
}

std::size_t iq_transport_bridge::size() const
{
    return d_state->queue.size();
}

std::size_t iq_transport_bridge::capacity() const
{
    return d_state->queue.capacity();
}

std::uint64_t iq_transport_bridge::dropped() const
{
    return d_state->queue.dropped();
}

std::uint64_t iq_transport_bridge::total_pushed() const
{
    return d_state->queue.total_pushed();
}
