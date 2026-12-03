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

bool sync_capture(const std::filesystem::path &events,
                  const char *ready,
                  const char *go)
{
    if (!touch(events / ready))
        return false;
    return wait_for_file(events / go, std::chrono::seconds(10));
}

} // namespace

int main(int argc, char **argv)
{
    if (argc != 6)
    {
        std::cerr
            << "usage: receiver_stream_handoff_driver "
            << "<fixture> <wav> <iq-recording> <udp-port> <events-dir>\n";
        return 64;
    }

    QCoreApplication app(argc, argv);
    qputenv("GR_CONF_CONTROLPORT_ON", "False");

    const std::string dev = descriptor(argv[1]);
    const std::string wav = argv[2];
    const std::string iq_recording = argv[3];
    const int udp_port = std::stoi(argv[4]);
    const std::filesystem::path events = argv[5];

    std::filesystem::create_directories(events);

    try
    {
        receiver rx(dev, "", 1);
        if (std::abs(rx.set_input_rate(240000.0) - 240000.0) > 1.0)
            return 2;
        if (rx.set_rf_freq(100000000.0) != receiver::STATUS_OK)
            return 3;
        if (rx.set_demod(receiver::RX_DEMOD_SSB, true) != receiver::STATUS_OK)
            return 4;
        if (rx.set_filter(300.0, 3000.0,
                          receiver::FILTER_SHAPE_NORMAL) != receiver::STATUS_OK)
            return 5;
        rx.set_af_gain(-12.5f);
        rx.start();

        // Match the independently successful direct-WAV A/B control: allow
        // the running flowgraph to settle before dynamically attaching the
        // wavfile sink. Immediate post-start attachment produced a header-only
        // WAV in both earlier combined stream harnesses despite live UDP.
        std::this_thread::sleep_for(std::chrono::milliseconds(300));

        // Phase 1: active WAV recording is an explicit TX-preflight denial.
        // Keep the pre-rejection interval deliberately short, then prove both
        // the RX stream and WAV recorder continue after the rejected snapshot.
        if (rx.start_audio_recording(wav) != receiver::STATUS_OK)
            return 6;
        if (rx.start_udp_streaming("127.0.0.1", udp_port, false) !=
            receiver::STATUS_OK)
            return 7;

        std::this_thread::sleep_for(std::chrono::milliseconds(50));
        if (!sync_capture(events, "wav-pre-ready", "wav-pre-go"))
            return 8;

        receiver::input_source_state denied_state;
        std::string error;
        if (rx.snapshot_input_source(denied_state, error))
        {
            std::cerr << "WAV-active snapshot unexpectedly succeeded\n";
            return 9;
        }
        if (error != "TX handoff is disabled while RX WAV recording is active")
        {
            std::cerr << "unexpected WAV-active rejection: " << error << "\n";
            return 10;
        }
        if (!rx.is_recording_audio())
        {
            std::cerr << "WAV recorder stopped during rejected preflight\n";
            return 11;
        }
        if (rx.get_input_device() != dev ||
            std::abs(rx.get_rf_freq() - 100000000.0) > 1.0)
        {
            std::cerr << "RX source changed during rejected WAV preflight\n";
            return 12;
        }

        if (!sync_capture(events, "wav-post-ready", "wav-post-go"))
            return 13;

        if (rx.stop_udp_streaming() != receiver::STATUS_OK)
            return 14;
        if (rx.stop_audio_recording() != receiver::STATUS_OK)
            return 15;
        if (rx.is_recording_audio())
            return 16;

        std::cout << "active WAV handoff preflight rejected without RX mutation: PASS\n";

        // Phase 2: with WAV inactive, the supported handoff keeps UDP and
        // direct I/Q recording alive across source release/reacquisition.
        if (rx.start_iq_recording(iq_recording) != receiver::STATUS_OK)
            return 17;
        if (rx.start_udp_streaming("127.0.0.1", udp_port, false) !=
            receiver::STATUS_OK)
            return 18;

        std::this_thread::sleep_for(std::chrono::milliseconds(50));
        if (!sync_capture(events, "handoff-pre-ready", "handoff-pre-go"))
            return 19;

        receiver::input_source_state state;
        error.clear();
        if (!rx.snapshot_input_source(state, error))
        {
            std::cerr << "snapshot failed with WAV inactive: " << error << "\n";
            return 20;
        }
        if (!state.was_running || !state.recording_iq)
        {
            std::cerr << "snapshot lost running/IQ-recording state\n";
            return 21;
        }

        rx.stop();
        if (!rx.release_input_source(state, error))
        {
            std::cerr << "release failed: " << error << "\n";
            return 22;
        }

        std::this_thread::sleep_for(std::chrono::milliseconds(100));

        if (rx.restore_input_source(state, error) !=
            receiver::source_acquire_result::acquired)
        {
            std::cerr << "restore failed: " << error << "\n";
            return 23;
        }
        if (state.was_running)
            rx.start();

        std::this_thread::sleep_for(std::chrono::milliseconds(50));
        if (!sync_capture(events, "handoff-post-ready", "handoff-post-go"))
            return 24;

        if (rx.stop_udp_streaming() != receiver::STATUS_OK)
            return 25;
        if (rx.stop_iq_recording() != receiver::STATUS_OK)
            return 26;
        rx.stop();

        std::cout << "receiver UDP+IQ handoff runtime: PASS\n";
        return 0;
    }
    catch (const std::exception &e)
    {
        std::cerr << "unexpected exception: " << e.what() << "\n";
        return 100;
    }
}
