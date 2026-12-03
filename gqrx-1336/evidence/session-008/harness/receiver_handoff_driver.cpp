#include <QCoreApplication>

#include "applications/gqrx/receiver.h"

#include <chrono>
#include <cmath>
#include <fstream>
#include <iostream>
#include <string>
#include <thread>
#include <vector>

static std::string descriptor(const std::string &path)
{
    return "file=" + receiver::escape_filename(path) +
           ",rate=240000,freq=100000000,repeat=true,throttle=true";
}

static bool finite_fft(receiver &rx)
{
    std::vector<float> bins(rx.iq_fft_size());
    for (int attempt = 0; attempt < 50; ++attempt)
    {
        if (rx.get_iq_fft_data(bins.data()) == 0)
        {
            for (float value : bins)
                if (!std::isfinite(value))
                    return false;
            return true;
        }
        std::this_thread::sleep_for(std::chrono::milliseconds(100));
    }
    return false;
}

static int handoff_cycle(receiver &rx, unsigned int expected_decim)
{
    receiver::input_source_state state;
    std::string error;
    if (!rx.snapshot_input_source(state, error))
    {
        std::cerr << "snapshot failed: " << error << "\n";
        return 1;
    }
    if (state.descriptor != rx.get_input_device() ||
        state.decimation != expected_decim ||
        !state.was_running ||
        !state.recording_iq)
    {
        std::cerr << "snapshot state mismatch\n";
        return 2;
    }

    // Release is intentionally forbidden while the RX scheduler is active.
    std::string running_error;
    if (rx.release_input_source(state, running_error))
    {
        std::cerr << "release unexpectedly succeeded while RX was running\n";
        return 3;
    }
    if (running_error.empty() || rx.get_input_device().empty())
    {
        std::cerr << "running-release rejection damaged RX identity\n";
        return 4;
    }

    rx.stop();

    error.clear();
    if (!rx.release_input_source(state, error))
    {
        std::cerr << "release failed: " << error << "\n";
        return 5;
    }
    if (!rx.get_input_device().empty())
    {
        std::cerr << "released RX retained a live descriptor\n";
        return 6;
    }

    error.clear();
    const receiver::source_acquire_result restored =
        rx.restore_input_source(state, error);
    if (restored != receiver::source_acquire_result::acquired)
    {
        std::cerr << "restore failed: " << error << "\n";
        return 7;
    }
    if (rx.get_input_device() != state.descriptor)
    {
        std::cerr << "restored RX descriptor mismatch\n";
        return 8;
    }

    if (state.was_running)
        rx.start();

    std::this_thread::sleep_for(std::chrono::milliseconds(300));
    if (!finite_fft(rx))
    {
        std::cerr << "restored RX produced no finite FFT\n";
        return 9;
    }

    return 0;
}

int main(int argc, char **argv)
{
    if (argc != 3)
    {
        std::cerr << "usage: receiver_handoff_driver <fixture> <recording.raw>\n";
        return 64;
    }

    QCoreApplication app(argc, argv);
    qputenv("GR_CONF_CONTROLPORT_ON", "False");

    const std::string dev = descriptor(argv[1]);
    const std::string recording = argv[2];

    try
    {
        {
            receiver dummy("", "", 1);
            receiver::input_source_state state;
            std::string error;
            if (dummy.snapshot_input_source(state, error) || error.empty())
            {
                std::cerr << "dummy source unexpectedly qualified for handoff\n";
                return 2;
            }
        }

        receiver rx(dev, "", 1);
        if (std::abs(rx.set_input_rate(240000.0) - 240000.0) > 1.0)
            return 3;
        if (rx.set_rf_freq(100000000.0) != receiver::STATUS_OK)
            return 4;

        rx.start();
        if (rx.start_iq_recording(recording) != receiver::STATUS_OK)
            return 5;
        std::this_thread::sleep_for(std::chrono::milliseconds(300));

        int result = handoff_cycle(rx, 1U);
        if (result != 0)
            return 10 + result;

        if (rx.set_input_decim(2U) != 2U)
            return 30;
        std::this_thread::sleep_for(std::chrono::milliseconds(300));

        result = handoff_cycle(rx, 2U);
        if (result != 0)
            return 40 + result;

        if (rx.set_input_decim(1U) != 1U)
            return 60;
        std::this_thread::sleep_for(std::chrono::milliseconds(300));

        if (rx.stop_iq_recording() != receiver::STATUS_OK)
            return 61;
        rx.stop();

        std::ifstream in(recording, std::ios::binary | std::ios::ate);
        if (!in || in.tellg() <= std::streamoff(8 * 10000))
        {
            std::cerr << "IQ recording is missing or too small after handoffs\n";
            return 62;
        }

        std::cout << "receiver transactional handoff runtime: PASS\n";
        return 0;
    }
    catch (const std::exception &e)
    {
        std::cerr << "unexpected exception: " << e.what() << "\n";
        return 100;
    }
}
