/* Draft only: not yet compiled in the Gqrx toolchain. */
#ifndef GQRX_IQ_TRANSPORT_BRIDGE_H
#define GQRX_IQ_TRANSPORT_BRIDGE_H

#include <cstddef>
#include <cstdint>
#include <memory>

#include <gnuradio/basic_block.h>

class iq_transport_bridge_state;

/**
 * Bounded hand-off between a continuously running hardware source graph and
 * the reconfigurable receiver DSP graph.
 *
 * This draft is intentionally kept outside the production repository until it
 * compiles against Gqrx's supported GNU Radio versions.
 */
class iq_transport_bridge
{
public:
    explicit iq_transport_bridge(std::size_t capacity_samples);

    gr::basic_block_sptr producer_sink() const;
    gr::basic_block_sptr consumer_source() const;

    void clear();
    void resize(std::size_t capacity_samples);
    std::size_t size() const;
    std::size_t capacity() const;
    std::uint64_t dropped() const;
    std::uint64_t total_pushed() const;

private:
    std::shared_ptr<iq_transport_bridge_state> d_state;
    gr::basic_block_sptr d_sink;
    gr::basic_block_sptr d_source;
};

#endif // GQRX_IQ_TRANSPORT_BRIDGE_H
