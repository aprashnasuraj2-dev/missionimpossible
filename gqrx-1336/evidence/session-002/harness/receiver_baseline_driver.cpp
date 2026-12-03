#include <QCoreApplication>
#include <QString>

#include "applications/gqrx/receiver.h"

#include <algorithm>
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

static bool capture_fft(receiver &rx, const std::string &path)
{
    const unsigned int n = rx.iq_fft_size();
    std::vector<float> values(n);
    for (int attempt = 0; attempt < 50; ++attempt)
    {
        if (rx.get_iq_fft_data(values.data()) == 0)
        {
            std::ofstream out(path);
            if (!out)
                return false;
            float maxv = 0.0f;
            for (unsigned int i = 0; i < n; ++i)
            {
                if (!std::isfinite(values[i]))
                    return false;
                maxv = std::max(maxv, values[i]);
                out << i << '\t' << values[i] << '\n';
            }
            std::cout << "fft path=" << path << " bins=" << n
                      << " max=" << maxv << "\n";
            return maxv > 0.0f;
        }
        std::this_thread::sleep_for(std::chrono::milliseconds(100));
    }
    return false;
}

int main(int argc, char **argv)
{
    if (argc != 5)
    {
        std::cerr << "usage: receiver_baseline_driver <fixture-a> <fixture-b> <out-dir> <udp-port>\n";
        return 64;
    }

    QCoreApplication app(argc, argv);
    qputenv("GR_CONF_CONTROLPORT_ON", "False");

    const std::string fixture_a = argv[1];
    const std::string fixture_b = argv[2];
    const std::string out_dir = argv[3];
    const int udp_port = std::stoi(argv[4]);
    const std::string dev_a = descriptor(fixture_a);
    const std::string dev_b = descriptor(fixture_b);

    try
    {
        receiver rx(dev_a, "", 1);
        const double actual_rate = rx.set_input_rate(240000.0);
        if (std::abs(actual_rate - 240000.0) > 1.0)
        {
            std::cerr << "unexpected input rate " << actual_rate << "\n";
            return 2;
        }
        if (rx.set_rf_freq(100000000.0) != receiver::STATUS_OK)
            return 3;
        if (rx.set_demod(receiver::RX_DEMOD_AM, true) != receiver::STATUS_OK)
            return 4;
        if (rx.set_filter(-5000.0, 5000.0, receiver::FILTER_SHAPE_NORMAL) != receiver::STATUS_OK)
            return 5;
        rx.set_af_gain(-12.5f);
        rx.start();

        std::this_thread::sleep_for(std::chrono::milliseconds(500));
        if (!capture_fft(rx, out_dir + "/fft-a.tsv"))
            return 6;

        if (rx.start_udp_streaming("127.0.0.1", udp_port, false) != receiver::STATUS_OK)
            return 7;
        std::this_thread::sleep_for(std::chrono::milliseconds(1500));
        if (rx.stop_udp_streaming() != receiver::STATUS_OK)
            return 8;

        std::cout << "source-switch=A->B\n";
        rx.set_input_device(dev_b);
        std::this_thread::sleep_for(std::chrono::milliseconds(500));
        if (!capture_fft(rx, out_dir + "/fft-b.tsv"))
            return 9;

        std::cout << "source-switch=B->A\n";
        rx.set_input_device(dev_a);
        std::this_thread::sleep_for(std::chrono::milliseconds(500));
        if (!capture_fft(rx, out_dir + "/fft-a2.tsv"))
            return 10;

        rx.stop();
        std::cout << "receiver baseline driver: PASS\n";
        return 0;
    }
    catch (const std::exception &e)
    {
        std::cerr << "exception: " << e.what() << "\n";
        return 20;
    }
}
