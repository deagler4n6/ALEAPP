"""SDHMS per-app battery use rebuilt the way Device care appears to compute it.

Every row here is synthetic: invented numbers in the column layout, not copied from a
device.
"""
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace

from scripts.artifacts import sdhmsBatteryAppUsage as module

APP = 'data/data/com.sec.android.sdhms/databases/sec_batterystats_history'
LOG = 'log/sec_batterystats_history'
THERMAL = 'data/data/com.sec.android.sdhms/databases/thermal_log'
DAY0 = 1767225600000  # 2026-01-01 00:00:00 UTC
HOUR = 3_600_000
MIN = 60_000

NEW_APP_COLUMNS = ('start_time', 'end_time', 'uid', 'power', 'screen_power', 'screen_time',
                   'p0_top_time', 'p1_fgs_time', 'p2_fg_time', 'p3_bg_time', 'p4_ts_time',
                   'p5_hw_time', 'p6_cached_time', 'cpu_time', 'wakelock_time',
                   'mobile_packet', 'wifi_packet', 'wakeup_alarm', 'gps_time',
                   'audio_time', 'mobile_active', 'bluetooth_scan', 'sync_time')
# One UI 8.5 layout, as reported from a device (column names only).
OLD_APP_COLUMNS = ('start_time', 'end_time', 'uid', 'power', 'screen_power', 'fg_time',
                   'bg_time', 'cpu_time', 'wakelock_time', 'mobile_packet', 'wifi_packet',
                   'wakeup_alarm', 'gps_time', 'audio_time', 'mobile_active',
                   'bluetooth_scan', 'sync_time')
# Older layout without bluetooth_scan (the column ALEAPP already treats as optional).
OLDEST_APP_COLUMNS = OLD_APP_COLUMNS[:15]
DEVICE_COLUMNS = ('start_time', 'end_time', 'all_power', 'screen_power', 'screen_on_time',
                  'screen_off_time', 'screen_on_discharge', 'screen_off_discharge',
                  'screen_on_count', 'high_brightness_time', 'high_refresh_time')


def app_row(start, uid, power, columns=NEW_APP_COLUMNS, **values):
    row = dict.fromkeys(columns, 0)
    row.update(start_time=start, end_time=start + 30 * MIN, uid=uid, power=power, **values)
    return tuple(row[name] for name in columns)


def device_row(start, end, all_power, on_discharge, off_discharge, on=0, off=0):
    row = dict.fromkeys(DEVICE_COLUMNS, 0)
    row.update(start_time=start, end_time=end, all_power=all_power,
               screen_on_discharge=on_discharge, screen_off_discharge=off_discharge,
               screen_on_time=on, screen_off_time=off)
    return tuple(row[name] for name in DEVICE_COLUMNS)


def make_history(root, relative, app_rows, device_rows, app_columns=NEW_APP_COLUMNS):
    path = pathlib.Path(root) / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path)
    con.execute(f'CREATE TABLE APP_HISTORY({", ".join(app_columns)})')
    con.executemany(f'INSERT INTO APP_HISTORY VALUES({",".join("?" * len(app_columns))})',
                    app_rows)
    con.execute(f'CREATE TABLE DEVICE_HISTORY({", ".join(DEVICE_COLUMNS)})')
    con.executemany(f'INSERT INTO DEVICE_HISTORY VALUES({",".join("?" * len(DEVICE_COLUMNS))})',
                    device_rows)
    con.commit()
    con.close()
    return path


def make_thermal(root, rows):
    path = pathlib.Path(root) / THERMAL
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path)
    con.execute('CREATE TABLE CPUSTAT(start_time, end_time, uptime, process_name, uid, '
                'pid, process_usage)')
    con.executemany('INSERT INTO CPUSTAT VALUES(0, 0, 0, ?, ?, 1, 0)', rows)
    con.commit()
    con.close()
    return path


def write(root, relative, text):
    path = pathlib.Path(root) / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8')
    return path


def context(root, paths):
    return SimpleNamespace(
        get_files_found=lambda: [str(path) for path in paths],
        get_relative_path=lambda path: str(pathlib.Path(path).relative_to(root)))


def run(function, ctx):
    return getattr(function, '__wrapped__', function)(ctx)


def by_header(headers, rows):
    names = [header[0] if isinstance(header, tuple) else header for header in headers]
    return [dict(zip(names, row)) for row in rows]


# Day 0: all_power 200, discharge 300 (30.0%). App 10100 has power 50 -> 7.5%.
DEVICE = [
    device_row(DAY0, DAY0 + 10 * HOUR, 120.0, 100, 50, on=2 * HOUR, off=8 * HOUR),
    device_row(DAY0 + 10 * HOUR + 30_000, DAY0 + 20 * HOUR, 80.0, 100, 50, on=HOUR),  # 30 s gap
    device_row(DAY0 + 22 * HOUR, DAY0 + 25 * HOUR, 10.0, 6, 0, on=HOUR),  # 2 h gap, runs past midnight
]
APPS = [
    # slot 00:00-02:00, last row just before 02:00
    app_row(DAY0, 10100, 20.0, screen_time=10 * MIN, p0_top_time=10 * MIN,
            p3_bg_time=5 * MIN, p6_cached_time=HOUR, wifi_packet=7, cpu_time=1000),
    app_row(DAY0 + 2 * HOUR - 1, 10100, 10.0, p5_hw_time=59_999, wakeup_alarm=2),
    # slot 02:00-04:00
    app_row(DAY0 + 2 * HOUR, 10100, 20.0, screen_time=MIN, p0_top_time=MIN,
            bluetooth_scan=3, gps_time=4, mobile_packet=5, wakelock_time=6),
    # starts before midnight, ends after: counts in day 0
    app_row(DAY0 + 24 * HOUR - 1, 10200, 1.0, p3_bg_time=HOUR),
    # second user (95) of the same app ID, and a system uid
    app_row(DAY0 + HOUR, 9510100, 0.05, p3_bg_time=MIN),
    app_row(DAY0 + HOUR, 1000, 100.0),
    # all zero: left out
    app_row(DAY0 + HOUR, 10300, 0.0),
]


class Base(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)


class DayReport(Base):
    def setUp(self):
        super().setUp()
        self.paths = [make_history(self.root, APP, APPS, DEVICE)]
        headers, rows, _source = run(module.sdhmsAppBatteryByDay,
                                     context(self.root, self.paths))
        self.rows = {(row['Day (UTC)'], row['UID']): row for row in by_header(headers, rows)}

    def test_totals_exclude_cached_and_truncate_to_minute(self):
        row = self.rows[('2026-01-01', 10100)]
        self.assertEqual(row['Total Usage (ms)'], 10 * MIN + 5 * MIN + 59_999 + MIN)
        self.assertEqual(row['Total Usage'], '0h 16m')  # 16m 59.999s truncated
        self.assertEqual(row['Screen'], '0h 11m')
        self.assertEqual(row['Background (ms)'], 5 * MIN + 59_999)
        self.assertEqual(row['p6_cached_time (not in total)'], HOUR)

    def test_app_percent_uses_day_power_and_discharge(self):
        # 50 / (120 + 80 + 10) * 306 / 10 = 7.2857 -> 7.3
        self.assertEqual(self.rows[('2026-01-01', 10100)]['App % (Device care, inferred)'], 7.3)

    def test_plain_sums(self):
        row = self.rows[('2026-01-01', 10100)]
        self.assertEqual((row['Wi-Fi Packets'], row['Wake-up Alarms'], row['Mobile Packets'],
                          row['Bluetooth Scan (as stored)'], row['GPS Time (as stored)'],
                          row['Wakelock Time (ms, inferred)'], row['CPU Time (ms, inferred)'],
                          row['History Rows']), (7, 2, 5, 3, 4, 6, 1000, 3))

    def test_row_counts_in_day_of_its_start(self):
        self.assertIn(('2026-01-01', 10200), self.rows)
        self.assertNotIn(('2026-01-02', 10200), self.rows)

    def test_users_system_uids_and_empty_groups(self):
        self.assertEqual(self.rows[('2026-01-01', 9510100)]['Android User'], '95 (Dual Messenger)')
        self.assertEqual(self.rows[('2026-01-01', 9510100)]['App ID'], 10100)
        system = self.rows[('2026-01-01', 1000)]
        self.assertEqual(system['Shown in Device care (inferred)'], 'No (system uid)')
        self.assertEqual(system['Name'], 'system (AID_SYSTEM)')
        self.assertNotIn(('2026-01-01', 10300), self.rows)

    def test_rounding_is_half_up(self):
        self.assertEqual(module.app_percent(1, 4, 1), 0.0)    # 0.025 -> 0.0
        self.assertEqual(module.app_percent(1, 2, 1), 0.1)    # 0.05 -> 0.1
        self.assertEqual(module.app_percent(1, 1, 1995), 199.5)
        self.assertEqual(module.app_percent(5, 0, 100), '')


class SlotReport(Base):
    def test_slot_edges_and_day_based_percent(self):
        paths = [make_history(self.root, APP, APPS, DEVICE)]
        headers, rows, _source = run(module.sdhmsAppBatteryBySlot, context(self.root, paths))
        rows = by_header(headers, rows)
        mine = sorted((row['Slot Start'].isoformat(), row['Total Usage (ms)'],
                       row['App % (Device care, inferred)'])
                      for row in rows if row['UID'] == 10100)
        self.assertEqual(mine, [
            ('2026-01-01T00:00:00+00:00', 15 * MIN + 59_999, 4.4),  # 30/210*30.6
            ('2026-01-01T02:00:00+00:00', MIN, 2.9),                # 20/210*30.6
        ])


class LegacySchema(Base):
    def report(self, columns, rows):
        paths = [make_history(self.root, APP, rows, DEVICE, app_columns=columns)]
        headers, out, _source = run(module.sdhmsAppBatteryByDay, context(self.root, paths))
        return {row['UID']: row for row in by_header(headers, out)}

    def test_one_ui_8_5_fg_is_screen_bg_is_background(self):
        rows = [app_row(DAY0, 10100, 50.0, columns=OLD_APP_COLUMNS, fg_time=MIN,
                        bg_time=2 * MIN, bluetooth_scan=3, wifi_packet=7, wakeup_alarm=2)]
        row = self.report(OLD_APP_COLUMNS, rows)[10100]
        self.assertEqual((row['Total Usage (ms)'], row['Total Usage'], row['Screen'],
                          row['Background'], row['p6_cached_time (not in total)']),
                         (3 * MIN, '0h 03m', '0h 01m', '0h 02m', ''))
        self.assertEqual((row['Bluetooth Scan (as stored)'], row['Wi-Fi Packets'],
                          row['Wake-up Alarms']), (3, 7, 2))
        self.assertEqual(row['App % (Device care, inferred)'], 7.3)  # same formula
        self.assertEqual(row['Schema'], 'One UI 8.5 or older (fg_time/bg_time)')

    def test_without_bluetooth_scan(self):
        rows = [app_row(DAY0, 10100, 10.0, columns=OLDEST_APP_COLUMNS, fg_time=MIN)]
        row = self.report(OLDEST_APP_COLUMNS, rows)[10100]
        self.assertEqual((row['Total Usage (ms)'], row['Bluetooth Scan (as stored)']), (MIN, 0))

    def test_new_schema_label(self):
        row = self.report(NEW_APP_COLUMNS, APPS)[10100]
        self.assertEqual(row['Schema'], 'One UI 9 (p0..p5, screen_time)')


class Names(Base):
    def test_lookup_order(self):
        paths = [
            make_history(self.root, APP, APPS, DEVICE),
            write(self.root, 'data/system/packages.list',
                  'com.example.listed 10100 0 /data/user/0/com.example.listed default 3003\n'),
            write(self.root, 'data/system/packages.xml',
                  '<?xml version="1.0"?><packages>'
                  '<package name="com.example.xml" userId="10100"/>'
                  '<package name="com.example.night" userId="10200"/>'
                  '<shared-user name="android.uid.shared" userId="10300"/>'
                  '</packages>'),
            make_thermal(self.root, [('com.example.cpu:remote', 10400),
                                     ('com.example.cpu', 10400),
                                     ('other', 10400)]),
        ]
        namer = module.uid_namer(context(self.root, paths))
        self.assertEqual(namer(10100), ('com.example.listed', 'packages.list'))
        self.assertEqual(namer(9510100), ('com.example.listed', 'packages.list'))
        self.assertEqual(namer(10200), ('com.example.night', 'packages.xml'))
        self.assertEqual(namer(10300), ('android.uid.shared', 'packages.xml shared-user'))
        self.assertEqual(namer(10400), ('com.example.cpu', 'thermal_log CPUSTAT (uid)'))
        self.assertEqual(namer(15010400), ('com.example.cpu', 'thermal_log CPUSTAT (app ID)'))
        self.assertEqual(namer(1002), ('bluetooth (AID_BLUETOOTH)', 'AOSP fixed UID'))
        self.assertEqual(namer(10999), ('', ''))
        self.assertEqual(len(namer.sources), 3)
        _headers, _rows, source = run(module.sdhmsAppBatteryByDay, context(self.root, paths))
        self.assertIn('packages.list', source)
        self.assertIn('thermal_log', source)

    def test_bad_mapping_file_is_skipped(self):
        paths = [write(self.root, 'data/system/packages.xml', '<packages><broken')]
        namer = module.uid_namer(context(self.root, paths))
        self.assertEqual(namer(10100), ('', ''))


class DaySummary(Base):
    def test_usage_truncates_and_gaps_over_a_minute(self):
        paths = [make_history(self.root, APP, APPS, DEVICE)]
        headers, rows, _source = run(module.sdhmsBatteryDaySummary, context(self.root, paths))
        row = by_header(headers, rows)[0]
        self.assertEqual(row['Daily Usage % (Device care, inferred)'], 30)  # 306 -> 30
        self.assertEqual(row['Screen On'], '4h 00m')
        self.assertEqual(row['Gaps over 60 s'], 1)  # the 30 s gap is not counted
        self.assertEqual(row['Gaps (UTC)'], '20:00:00 to 22:00:00 (2h 00m)')


class Copies(Base):
    def test_log_copy_repeating_rows_adds_nothing(self):
        paths = [make_history(self.root, APP, APPS, DEVICE),
                 make_history(self.root, LOG, APPS[:2], DEVICE)]
        headers, rows, _source = run(module.sdhmsAppBatteryByDay, context(self.root, paths))
        row = [r for r in by_header(headers, rows) if r['UID'] == 10100][0]
        self.assertEqual(row['History Rows'], 3)
        self.assertEqual(row['App % (Device care, inferred)'], 7.3)


class AllPeriod(Base):
    def report(self):
        rows = APPS + [app_row(DAY0 + 25 * HOUR, 10100, 10.0, screen_time=MIN, p0_top_time=MIN,
                               wifi_packet=3),
                       app_row(DAY0 + 49 * HOUR, 10100, 5.0, p3_bg_time=MIN)]
        device = DEVICE + [device_row(DAY0 + 25 * HOUR, DAY0 + 26 * HOUR, 40.0, 20, 0)]
        paths = [make_history(self.root, APP, rows, device)]
        headers, out, _source = run(module.sdhmsAppBatteryAllPeriod, context(self.root, paths))
        return headers, {row['UID']: row for row in by_header(headers, out)}, out

    def test_one_row_per_app_across_days(self):
        headers, table, out = self.report()
        self.assertNotIn('Battery Use (% points, derived)', headers)
        self.assertNotIn('Share of All Power % (derived)', headers)
        row = table[10100]
        self.assertEqual((row['First Day (UTC)'], row['Last Day (UTC)'], row['Days With Data']),
                         ('2026-01-01', '2026-01-03', 3))
        self.assertEqual(row['Power'], 65.0)
        self.assertEqual(row['Total Usage (ms)'], 16 * MIN + 59_999 + 2 * MIN)
        self.assertEqual(row['Screen (ms)'], 12 * MIN)
        self.assertEqual(row['Wi-Fi Packets'], 10)
        self.assertEqual(row['History Rows'], 5)
        self.assertEqual(out[0][1], 1000)  # most power first
        self.assertNotIn(10300, table)

    def test_held_back_derived_percent(self):
        module.INCLUDE_DERIVED_PERCENT = True
        self.addCleanup(setattr, module, 'INCLUDE_DERIVED_PERCENT', False)
        _headers, table, _out = self.report()
        row = table[10100]
        # day 0: 50/210*30.6 = 7.2857; day 1: 10/40*2.0 = 0.5; day 2: no device rows
        self.assertEqual(row['Battery Use (% points, derived)'], 7.8)
        self.assertEqual(row['Share of All Power % (derived)'], round(60 / 250 * 100, 3))
        self.assertEqual(row['Days Without Device Data'], 1)

if __name__ == '__main__':
    unittest.main()
