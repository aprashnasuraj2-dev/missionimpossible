#include <QCoreApplication>

#include "applications/gqrx/receiver.h"

#include <chrono>
#include <cmath>
#include <iostream>
#include <string>
#include <thread>

static std::string descriptor(const std::string &path)
{
    return "file=" + receiver::escape_filename(path) +
           ",rate=240000,freq=100000000,repeat=true,throttle=true";
}

int main(int argc, char **argv)
{
    if (argc != 4)
    {
        std::cerr << "usage: receiver_topology_driver <fixture-a> <fixture-b> <recording.raw>\n";
        return 64;
    }

    QCoreApplication app(argc, argv);
    qputenv("GR_CONF_CONTROLPORT_ON", "False");

    const std::string dev_a = descriptor(argv[1]);
    const std::string dev_b = descriptor(argv[2]);
    const std::string recording = argv[3];

    try
    {
        receiver rx(dev_a, "", 1);
        if (std::abs(rx.set_input_rate(240000.0) - 240000.0) > 1.0)
            return 2;
        if (rx.set_rf_freq(100000000.0) != receiver::STATUS_OK)
            return 3;

        rx.start();
        if (rx.start_iq_recording(recording) != receiver::STATUS_OK)
            return 4;

        std::this_thread::sleep_for(std::chrono::milliseconds(600));

        std::cout << "recording source switch A->B\n";
        rx.set_input_device(dev_b);
        if (rx.get_input_device() != dev_b)
            return 5;
        std::this_thread::sleep_for(std::chrono::milliseconds(600));

        std::cout << "recording decimation 1->2\n";
        if (rx.set_input_decim(2) != 2)
            return 6;
        std::this_thread::sleep_for(std::chrono::milliseconds(600));

        std::cout << "recording decimation 2->1\n";
        if (rx.set_input_decim(1) != 1)
            return 7;
        std::this_thread::sleep_for(std::chrono::milliseconds(600));

        if (rx.stop_iq_recording() != receiver::STATUS_OK)
            return 8;
        rx.stop();

        std::cout << "receiver IQ topology runtime: PASS\n";
        return 0;
    }
    catch (const std::exception &e)
    {
        std::cerr << "unexpected exception: " << e.what() << "\n";
        return 20;
    }
}
