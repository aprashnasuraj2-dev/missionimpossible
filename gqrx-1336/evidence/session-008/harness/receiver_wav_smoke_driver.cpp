#include <QCoreApplication>

#include "applications/gqrx/receiver.h"

#include <chrono>
#include <cmath>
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
}

int main(int argc, char **argv)
{
    if (argc != 3)
    {
        std::cerr << "usage: receiver_wav_smoke_driver <fixture> <wav>\n";
        return 64;
    }

    QCoreApplication app(argc, argv);
    qputenv("GR_CONF_CONTROLPORT_ON", "False");

    try
    {
        receiver rx(descriptor(argv[1]), "", 1);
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

        std::this_thread::sleep_for(std::chrono::milliseconds(300));
        if (rx.start_audio_recording(argv[2]) != receiver::STATUS_OK)
            return 6;
        std::this_thread::sleep_for(std::chrono::milliseconds(1800));
        if (rx.stop_audio_recording() != receiver::STATUS_OK)
            return 7;
        rx.stop();

        std::cout << "receiver direct WAV smoke: PASS\n";
        return 0;
    }
    catch (const std::exception &e)
    {
        std::cerr << "unexpected exception: " << e.what() << "\n";
        return 100;
    }
}
