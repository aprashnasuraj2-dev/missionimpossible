#ifndef GQRX_BOUNDED_RING_BUFFER_H
#define GQRX_BOUNDED_RING_BUFFER_H

#include <algorithm>
#include <atomic>
#include <condition_variable>
#include <cstddef>
#include <cstdint>
#include <mutex>
#include <stdexcept>
#include <vector>

template <typename T>
class bounded_ring_buffer
{
public:
    explicit bounded_ring_buffer(std::size_t capacity) :
        m_storage(capacity),
        m_head(0),
        m_size(0),
        m_dropped(0)
    {
        if (capacity == 0)
            throw std::invalid_argument("bounded_ring_buffer capacity must be non-zero");
    }

    std::size_t capacity() const
    {
        std::lock_guard<std::mutex> lock(m_mutex);
        return m_storage.size();
    }

    std::size_t size() const
    {
        std::lock_guard<std::mutex> lock(m_mutex);
        return m_size;
    }

    std::uint64_t dropped() const
    {
        std::lock_guard<std::mutex> lock(m_mutex);
        return m_dropped;
    }

    void clear()
    {
        std::lock_guard<std::mutex> lock(m_mutex);
        m_head = 0;
        m_size = 0;
        m_cv.notify_all();
    }

    void resize(std::size_t capacity)
    {
        if (capacity == 0)
            throw std::invalid_argument("bounded_ring_buffer capacity must be non-zero");

        std::lock_guard<std::mutex> lock(m_mutex);
        const std::size_t keep = std::min(m_size, capacity);
        const std::size_t discard = m_size - keep;
        std::vector<T> next(capacity);

        const std::size_t first = m_size - keep;
        for (std::size_t i = 0; i < keep; ++i)
            next[i] = m_storage[(m_head + first + i) % m_storage.size()];

        m_dropped += discard;
        m_storage.swap(next);
        m_head = 0;
        m_size = keep;
        m_cv.notify_all();
    }

    void push(const T *items, std::size_t count)
    {
        if (!items && count != 0)
            throw std::invalid_argument("bounded_ring_buffer null input");
        if (count == 0)
            return;

        std::lock_guard<std::mutex> lock(m_mutex);
        const std::size_t cap = m_storage.size();

        if (count >= cap)
        {
            m_dropped += m_size + (count - cap);
            items += count - cap;
            count = cap;
            m_head = 0;
            m_size = 0;
        }
        else if (m_size + count > cap)
        {
            const std::size_t discard = m_size + count - cap;
            m_head = (m_head + discard) % cap;
            m_size -= discard;
            m_dropped += discard;
        }

        const std::size_t tail = (m_head + m_size) % cap;
        const std::size_t first = std::min(count, cap - tail);
        std::copy(items, items + first, m_storage.begin() + tail);
        std::copy(items + first, items + count, m_storage.begin());
        m_size += count;
        m_cv.notify_all();
    }

    std::size_t pop(T *items, std::size_t max_count)
    {
        if (!items && max_count != 0)
            throw std::invalid_argument("bounded_ring_buffer null output");
        if (max_count == 0)
            return 0;

        std::lock_guard<std::mutex> lock(m_mutex);
        return pop_locked(items, max_count);
    }

    std::size_t wait_pop(T *items,
                         std::size_t max_count,
                         const std::atomic<bool> &running)
    {
        if (!items && max_count != 0)
            throw std::invalid_argument("bounded_ring_buffer null output");
        if (max_count == 0)
            return 0;

        std::unique_lock<std::mutex> lock(m_mutex);
        m_cv.wait(lock, [&]() { return m_size != 0 || !running.load(); });
        if (m_size == 0)
            return 0;
        return pop_locked(items, max_count);
    }

    void wake_all()
    {
        m_cv.notify_all();
    }

private:
    std::size_t pop_locked(T *items, std::size_t max_count)
    {
        const std::size_t count = std::min(max_count, m_size);
        const std::size_t cap = m_storage.size();
        const std::size_t first = std::min(count, cap - m_head);
        std::copy(m_storage.begin() + m_head,
                  m_storage.begin() + m_head + first,
                  items);
        std::copy(m_storage.begin(),
                  m_storage.begin() + (count - first),
                  items + first);
        m_head = (m_head + count) % cap;
        m_size -= count;
        return count;
    }

    mutable std::mutex m_mutex;
    std::condition_variable m_cv;
    std::vector<T> m_storage;
    std::size_t m_head;
    std::size_t m_size;
    std::uint64_t m_dropped;
};

#endif
