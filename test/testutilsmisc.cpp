/*
 * Bittorrent Client using Qt and libtorrent.
 * Copyright (C) 2026  Mark Yu (vafada)
 *
 * This program is free software; you can redistribute it and/or
 * modify it under the terms of the GNU General Public License
 * as published by the Free Software Foundation; either version 2
 * of the License, or (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program; if not, write to the Free Software
 * Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston, MA  02110-1301, USA.
 *
 * In addition, as a special exception, the copyright holders give permission to
 * link this program with the OpenSSL project's "OpenSSL" library (or with
 * modified versions of it that use the same license as the "OpenSSL" library),
 * and distribute the linked executables. You must obey the GNU General Public
 * License in all respects for all of the code used other than "OpenSSL".  If you
 * modify file(s), you may extend this exception to your version of the file(s),
 * but you are not obligated to do so. If you do not wish to do so, delete this
 * exception statement from your version.
 */

#include <QObject>
#include <QTest>

#include "base/unicodestrings.h"
#include "base/utils/misc.h"

class TestUtilsMisc final : public QObject
{
    Q_OBJECT
    Q_DISABLE_COPY_MOVE(TestUtilsMisc)

public:
    TestUtilsMisc() = default;

private slots:
    void testfriendlyUnitCompact() const
    {
        const QLocale locale {QLocale::English, QLocale::UnitedStates};
        const QChar nbsp {QChar::Nbsp};

        QCOMPARE(Utils::Misc::friendlyUnitCompact(500, locale), (u"500" + nbsp + u"B"));
        QCOMPARE(Utils::Misc::friendlyUnitCompact(1000, locale), (u"0.97" + nbsp + u"K"));
        QCOMPARE(Utils::Misc::friendlyUnitCompact(5000, locale), (u"4.88" + nbsp + u"K"));
        QCOMPARE(Utils::Misc::friendlyUnitCompact(10000, locale), (u"9.76" + nbsp + u"K"));
        QCOMPARE(Utils::Misc::friendlyUnitCompact(15000, locale), (u"14.6" + nbsp + u"K"));
        QCOMPARE(Utils::Misc::friendlyUnitCompact(100000, locale), (u"97.6" + nbsp + u"K"));
        QCOMPARE(Utils::Misc::friendlyUnitCompact(150000, locale), (u"146" + nbsp + u"K"));
        QCOMPARE(Utils::Misc::friendlyUnitCompact(1000000, locale), (u"976" + nbsp + u"K"));
        QCOMPARE(Utils::Misc::friendlyUnitCompact(10000000, locale), (u"9.53" + nbsp + u"M"));
        QCOMPARE(Utils::Misc::friendlyUnitCompact(15000000, locale), (u"14.3" + nbsp + u"M"));
        QCOMPARE(Utils::Misc::friendlyUnitCompact(10000000000, locale), (u"9.31" + nbsp + u"G"));
    }

    void testfriendlyUnitCompactWithPortugueseLocale() const
    {
        const QLocale locale {QLocale::Portuguese, QLocale::Brazil};
        const QChar nbsp {QChar::Nbsp};

        QCOMPARE(Utils::Misc::friendlyUnitCompact(500, locale), (u"500" + nbsp + u"B"));
        QCOMPARE(Utils::Misc::friendlyUnitCompact(1000, locale), (u"0,97" + nbsp + u"K"));
        QCOMPARE(Utils::Misc::friendlyUnitCompact(10000000, locale), (u"9,53" + nbsp + u"M"));
    }

    void testUserFriendlyDuration_data() const
    {
        QTest::addColumn<qlonglong>("seconds");
        QTest::addColumn<qlonglong>("maxCap");
        QTest::addColumn<bool>("useMinutesResolution");
        QTest::addColumn<QString>("expected");

        QTest::newRow("negative is unknown") << qlonglong(-1) << qlonglong(-1) << false << C_INFINITY;
        QTest::newRow("zero") << qlonglong(0) << qlonglong(-1) << false << u"0"_s;
        QTest::newRow("single second") << qlonglong(1) << qlonglong(-1) << false << u"1s"_s;
        QTest::newRow("seconds below a minute") << qlonglong(30) << qlonglong(-1) << false << u"30s"_s;
        QTest::newRow("59 seconds") << qlonglong(59) << qlonglong(-1) << false << u"59s"_s;
        QTest::newRow("minute resolution below a minute") << qlonglong(30) << qlonglong(-1) << true << u"< 1m"_s;
        QTest::newRow("minute resolution at 59 seconds") << qlonglong(59) << qlonglong(-1) << true << u"< 1m"_s;
        QTest::newRow("minute resolution at a minute") << qlonglong(60) << qlonglong(-1) << true << u"1m"_s;
        QTest::newRow("90 seconds truncates to a minute") << qlonglong(90) << qlonglong(-1) << false << u"1m"_s;
        QTest::newRow("59 minutes") << qlonglong(3599) << qlonglong(-1) << false << u"59m"_s;
        QTest::newRow("an hour") << qlonglong(3600) << qlonglong(-1) << false << u"1h 0m"_s;
        QTest::newRow("an hour and a minute") << qlonglong(3661) << qlonglong(-1) << false << u"1h 1m"_s;
        QTest::newRow("23 hours 59 minutes") << qlonglong(86399) << qlonglong(-1) << false << u"23h 59m"_s;
        QTest::newRow("a day") << qlonglong(86400) << qlonglong(-1) << false << u"1d 0h"_s;
        QTest::newRow("a day and an hour") << qlonglong(90000) << qlonglong(-1) << false << u"1d 1h"_s;
        QTest::newRow("a year") << qlonglong(31536000) << qlonglong(-1) << false << u"1y 0d"_s;
        QTest::newRow("a year and a day") << qlonglong(31622400) << qlonglong(-1) << false << u"1y 1d"_s;
        QTest::newRow("63 years and 153 days") << qlonglong(2000000000) << qlonglong(-1) << false << u"63y 153d"_s;
        QTest::newRow("cap reached exactly") << qlonglong(100) << qlonglong(100) << false << C_INFINITY;
        QTest::newRow("below the cap") << qlonglong(99) << qlonglong(100) << false << u"1m"_s;
        QTest::newRow("week cap reached exactly") << qlonglong(604800) << qlonglong(604800) << false << C_INFINITY;
    }

    void testUserFriendlyDuration() const
    {
        QFETCH(qlonglong, seconds);
        QFETCH(qlonglong, maxCap);
        QFETCH(bool, useMinutesResolution);
        QFETCH(QString, expected);

        const Utils::Misc::TimeResolution resolution = useMinutesResolution
            ? Utils::Misc::TimeResolution::Minutes
            : Utils::Misc::TimeResolution::Seconds;

        QCOMPARE(Utils::Misc::userFriendlyDuration(seconds, maxCap, resolution), expected);
    }
};

QTEST_APPLESS_MAIN(TestUtilsMisc)
#include "testutilsmisc.moc"
