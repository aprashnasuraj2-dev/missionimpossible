#ifndef GQRX_RADIO_TRANSITION_H
#define GQRX_RADIO_TRANSITION_H

#include <string>

class radio_transition_ops
{
public:
    virtual ~radio_transition_ops() {}
    virtual bool stop_rx(std::string &error) = 0;
    virtual bool release_rx(std::string &error) = 0;
    virtual bool acquire_tx(std::string &error) = 0;
    virtual bool start_tx(std::string &error) = 0;
    virtual bool stop_tx(std::string &error) = 0;
    virtual bool release_tx(std::string &error) = 0;
    virtual bool acquire_rx(std::string &error) = 0;
    virtual bool start_rx(std::string &error) = 0;
};

class radio_transition
{
public:
    enum class state { rx, switching_to_tx, tx, switching_to_rx, fault };

    explicit radio_transition(radio_transition_ops &ops) : m_ops(ops), m_state(state::rx) {}

    state current_state() const { return m_state; }
    const std::string &last_error() const { return m_error; }

    bool key()
    {
        if (m_state != state::rx)
            return fail("PTT requested outside RX state", false);

        m_state = state::switching_to_tx;
        m_error.clear();
        std::string error;
        if (!m_ops.stop_rx(error))
            return recover_rx("stop RX failed: " + error, false, false);
        if (!m_ops.release_rx(error))
            return recover_rx("release RX failed: " + error, true, false);
        if (!m_ops.acquire_tx(error))
            return recover_rx("acquire TX failed: " + error, true, false);
        if (!m_ops.start_tx(error))
        {
            const std::string primary = "start TX failed: " + error;
            std::string cleanup;
            m_ops.stop_tx(cleanup);
            if (!m_ops.release_tx(cleanup))
                return fault(primary + "; TX release failed: " + cleanup);
            return recover_rx(primary, true, false);
        }
        m_state = state::tx;
        return true;
    }

    bool unkey()
    {
        if (m_state != state::tx)
            return fail("PTT release requested outside TX state", false);

        m_state = state::switching_to_rx;
        m_error.clear();
        std::string error;
        if (!m_ops.stop_tx(error))
            return fault("stop TX failed: " + error);
        if (!m_ops.release_tx(error))
            return fault("release TX failed: " + error);
        if (!m_ops.acquire_rx(error))
            return fault("acquire RX failed: " + error);
        if (!m_ops.start_rx(error))
            return fault("start RX failed: " + error);
        m_state = state::rx;
        return true;
    }

private:
    bool recover_rx(const std::string &primary, bool need_acquire, bool /*unused*/)
    {
        std::string error;
        if (need_acquire && !m_ops.acquire_rx(error))
            return fault(primary + "; RX reacquire failed: " + error);
        if (!m_ops.start_rx(error))
            return fault(primary + "; RX restart failed: " + error);
        m_error = primary;
        m_state = state::rx;
        return false;
    }

    bool fail(const std::string &error, bool to_fault)
    {
        m_error = error;
        if (to_fault)
            m_state = state::fault;
        return false;
    }

    bool fault(const std::string &error)
    {
        m_error = error;
        m_state = state::fault;
        return false;
    }

    radio_transition_ops &m_ops;
    state m_state;
    std::string m_error;
};

#endif
