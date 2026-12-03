#include <QApplication>
#include <QCoreApplication>
#include <QFile>
#include <QLoggingCategory>
#include <QMetaObject>
#include <QTimer>

#include "applications/gqrx/gqrx.h"
#include "applications/gqrx/mainwindow.h"

#include <iostream>

static bool write_marker(const QString &dir, const QString &name, const QString &body)
{
    QFile f(dir + "/" + name);
    if (!f.open(QIODevice::WriteOnly | QIODevice::Truncate | QIODevice::Text))
        return false;
    f.write(body.toUtf8());
    f.write("\n");
    return true;
}

int main(int argc, char **argv)
{
    if (argc != 4)
    {
        std::cerr << "usage: mainwindow_save_driver <config> <save-as> <event-dir>\n";
        return 64;
    }

    QApplication app(argc, argv);
    QCoreApplication::setOrganizationName(GQRX_ORG_NAME);
    QCoreApplication::setOrganizationDomain(GQRX_ORG_DOMAIN);
    QCoreApplication::setApplicationName(GQRX_APP_NAME);
    QCoreApplication::setApplicationVersion(VERSION);
    QLoggingCategory::setFilterRules("*.debug=false");
    qputenv("GR_CONF_CONTROLPORT_ON", "False");

    const QString config = QString::fromLocal8Bit(argv[1]);
    const QString save_as = QString::fromLocal8Bit(argv[2]);
    const QString event_dir = QString::fromLocal8Bit(argv[3]);

    MainWindow window(config, false);
    if (!window.configOk)
    {
        write_marker(event_dir, "driver-error", "configOk=false");
        return 2;
    }
    window.show();

    int stage = 0;
    int ticks = 0;
    bool save_ok = false;
    QTimer timer;
    timer.setInterval(100);

    QObject::connect(&timer, &QTimer::timeout, [&]() {
        if (++ticks > 300)
        {
            write_marker(event_dir, "driver-error", "timeout");
            app.exit(5);
            return;
        }

        if (stage == 0)
        {
            const bool dsp_method = QMetaObject::invokeMethod(
                &window, "on_actionDSP_triggered", Qt::DirectConnection,
                Q_ARG(bool, true));
            if (!dsp_method)
            {
                write_marker(event_dir, "driver-error", "DSP slot unavailable");
                app.exit(3);
                return;
            }
            if (!write_marker(event_dir, "stage-1-ready", "dsp_requested=true"))
            {
                app.exit(6);
                return;
            }
            stage = 1;
            return;
        }

        if (stage == 1 && QFile::exists(event_dir + "/stage-1-go"))
        {
            window.storeSession();
            save_ok = window.saveConfig(save_as);
            write_marker(event_dir, "stage-2-save-done",
                         QString("save_ok=%1").arg(save_ok ? 1 : 0));
            stage = 2;
            return;
        }

        if (stage == 2 && QFile::exists(event_dir + "/stage-2-go"))
        {
            QMetaObject::invokeMethod(
                &window, "on_actionDSP_triggered", Qt::DirectConnection,
                Q_ARG(bool, false));
            window.close();
            write_marker(event_dir, "stage-3-exit", "clean_close_requested=true");
            timer.stop();
            QTimer::singleShot(200, &app, [&]() { app.exit(save_ok ? 0 : 4); });
        }
    });

    timer.start();
    return app.exec();
}
