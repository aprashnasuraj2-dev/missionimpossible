#include <QCoreApplication>
#include <QString>

#include "applications/gqrx/receiver.h"

#include <chrono>
#include <cmath>
#include <iostream>
#include <string>
#include <thread>
#include <vector>

static std::string descriptor(const std::string &path)
{
    return "file=" + receiver::escape_filename(path) +
           ",rate=240000,freq=100000000,repeat=true,throttle=true";
}

static bool wait_for_fft(receiver &rx)
{
    std::vector<float> bins(rx.iq_fft_size());
    for (int attempt = 0; attempt < 50; ++attempt)
    {
        if (rx.get_iq_fft_data(bins.data()) == 0)
        {
            for (float value : bins)
            {
                if (!std::isfinite(value))
                    return false;
            }
            return true;
        }
        std::this_thread::sleep_for(std::chrono::milliseconds(100));
    }
    return false;
}

int main(int argc, char **argv)
{
    if (argc != 3)
    {
        std::cerr << "usage: receiver_descriptor_driver <fixture-a> <fixture-b>\n";
        return 64;
    }

    QCoreApplication app(argc, argv);
    qputenv("GR_CONF_CONTROLPORT_ON", "False");

    const std::string dev_a = descriptor(argv[1]);
    const std::string dev_b = descriptor(argv[2]);
    const std::string missing = descriptor(std::string(argv[1]) + ".definitely-missing");

    try
    {
        receiver rx(dev_a, "", 1);
        if (rx.get_input_device() != dev_a)
        {
            std::cerr << "constructor descriptor mismatch\n";
            return 2;
        }

        rx.start();
        std::this_thread::sleep_for(std::chrono::milliseconds(250));

        rx.set_input_device(dev_b);
        if (rx.get_input_device() != dev_b)
        {
            std::cerr << "successful source switch did not commit descriptor\n";
            return 3;
        }

        bool threw = false;
        try
        {
            rx.set_input_device(missing);
        }
        catch (const std::exception &e)
        {
            threw = true;
            std::cout << "expected source-open failure: " << e.what() << "\n";
        }

        if (!threw)
        {
            std::cerr << "missing source unexpectedly opened\n";
            return 4;
        }
        if (!rx.get_input_device().empty())
        {
            std::cerr << "failed source left stale live descriptor: "
                      << rx.get_input_device() << "\n";
            return 5;
        }

        // Gqrx is now deliberately running its dummy fallback. Prove that a
        // later real source can be reacquired and becomes the live descriptor.
        rx.set_input_device(dev_a);
        if (rx.get_input_device() != dev_a)
        {
            std::cerr << "recovery source did not commit descriptor\n";
            return 6;
        }
        if (!wait_for_fft(rx))
        {
            std::cerr << "recovered source produced no finite FFT\n";
            return 7;
        }

        rx.stop();
        std::cout << "receiver live-descriptor regression: PASS\n";
        return 0;
    }
    catch (const std::exception &e)
    {
        std::cerr << "unexpected exception: " << e.what() << "\n";
        return 20;
    }
}
