#include <QCoreApplication>

#include "applications/gqrx/receiver.h"

#include <chrono>
#include <cmath>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <string>
#include <thread>

namespace
{

std::string descriptor(const std::string &path)
{
    return "file=" + receiver::escape_filename(path) +
           ",rate=240000,freq=100000000,repeat=true,throttle=true";
}

bool wait_for_file(const std::filesystem::path &path,
                   std::chrono::milliseconds timeout)
{
    const auto deadline = std::chrono::steady_clock::now() + timeout;
    while (std::chrono::steady_clock::now() < deadline)
    {
        if (std::filesystem::exists(path))
            return true;
        std::this_thread::sleep_for(std::chrono::milliseconds(10));
    }
    return false;
}

bool touch(const std::filesystem::path &path)
{
    std::ofstream out(path);
    return static_cast<bool>(out);
}

} // namespace

int main(int argc, char **argv)
{
    if (argc != 5)
    {
        std::cerr
            << "usage: receiver_stream_handoff_driver "
            << "<fixture> <wav> <udp-port> <events-dir>\n";
        return 64;
    }

    QCoreApplication app(argc, argv);
    qputenv("GR_CONF_CONTROLPORT_ON", "False");

    const std::string dev = descriptor(argv[1]);
    const std::string wav = argv[2];
    const int udp_port = std::stoi(argv[3]);
    const std::filesystem::path events = argv[4];

    std::filesystem::create_directories(events);

    try
    {
        receiver rx(dev, "", 1);
        if (std::abs(rx.set_input_rate(240000.0) - 240000.0) > 1.0)
            return 2;
        if (rx.set_rf_freq(100000000.0) != receiver::STATUS_OK)
            return 3;
        // Use the recorder mode already proven by the pinned baseline
        // runtime. The fixture has a 1 kHz AM sideband, so a positive SSB
        // passband provides deterministic audio while keeping this test
        // focused on WAV/UDP continuity across source ownership handoff.
        if (rx.set_demod(receiver::RX_DEMOD_SSB, true) != receiver::STATUS_OK)
            return 4;
        if (rx.set_filter(300.0, 3000.0,
                          receiver::FILTER_SHAPE_NORMAL) != receiver::STATUS_OK)
            return 5;
        rx.set_af_gain(-12.5f);
        rx.start();

        if (rx.start_audio_recording(wav) != receiver::STATUS_OK)
            return 6;
        if (rx.start_udp_streaming("127.0.0.1", udp_port, false) !=
            receiver::STATUS_OK)
            return 7;

        std::this_thread::sleep_for(std::chrono::milliseconds(300));
        if (!touch(events / "pre-ready"))
            return 8;
        if (!wait_for_file(events / "pre-go", std::chrono::seconds(10)))
            return 9;

        receiver::input_source_state state;
        std::string error;
        if (!rx.snapshot_input_source(state, error))
        {
            std::cerr << "snapshot failed: " << error << "\n";
            return 10;
        }

        rx.stop();
        if (!rx.release_input_source(state, error))
        {
            std::cerr << "release failed: " << error << "\n";
            return 11;
        }

        std::this_thread::sleep_for(std::chrono::milliseconds(300));

        if (rx.restore_input_source(state, error) !=
            receiver::source_acquire_result::acquired)
        {
            std::cerr << "restore failed: " << error << "\n";
            return 12;
        }
        if (state.was_running)
            rx.start();

        std::this_thread::sleep_for(std::chrono::milliseconds(300));
        if (!touch(events / "post-ready"))
            return 13;
        if (!wait_for_file(events / "post-go", std::chrono::seconds(10)))
            return 14;

        if (rx.stop_udp_streaming() != receiver::STATUS_OK)
            return 15;
        if (rx.stop_audio_recording() != receiver::STATUS_OK)
            return 16;
        rx.stop();

        std::cout << "receiver WAV+UDP handoff runtime: PASS\n";
        return 0;
    }
    catch (const std::exception &e)
    {
        std::cerr << "unexpected exception: " << e.what() << "\n";
        return 100;
    }
}
