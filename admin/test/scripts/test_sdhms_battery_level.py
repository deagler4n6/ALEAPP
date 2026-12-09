"""SDHMS BATTERY_EVENT_HISTORY inferred decode and daily level charts.

Every row here is synthetic: built from the byte layout, not copied from a device.
"""
import pathlib
import shutil
import sqlite3
import tempfile
import unittest
from types import SimpleNamespace

from scripts.artifacts import sdhmsBatteryLevel as module

APP = 'data/data/com.sec.android.sdhms/databases/sec_batterystats_history'
LOG = 'log/sec_batterystats_history'
DAY0 = 1767225600000  # 2026-01-01 00:00:00 UTC


def value(flag, byte2, plugged, level):
    return (flag << 24) | (byte2 << 16) | (plugged << 8) | level


def make_database(root, relative, rows, with_id=True):
    path = pathlib.Path(root) / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(path)
    if with_id:
        con.execute('CREATE TABLE BATTERY_EVENT_HISTORY(id INTEGER, update_time INTEGER, '
                    'event_type INTEGER, event_value INTEGER)')
        con.executemany('INSERT INTO BATTERY_EVENT_HISTORY VALUES(?,?,?,?)',
                        [(i + 1, t, -1, v) for i, (t, v) in enumerate(rows)])
    else:
        con.execute('CREATE TABLE BATTERY_EVENT_HISTORY(update_time INTEGER, '
                    'event_type INTEGER, event_value INTEGER)')
        con.executemany('INSERT INTO BATTERY_EVENT_HISTORY VALUES(?,?,?)',
                        [(t, -1, v) for t, v in rows])
    con.commit()
    con.close()
    return path


def context(root, paths):
    return SimpleNamespace(
        get_files_found=lambda: [str(path) for path in paths],
        get_relative_path=lambda path: str(pathlib.Path(path).relative_to(root)))


def run(function, ctx):
    return getattr(function, '__wrapped__', function)(ctx)


ROWS = [
    (DAY0 + 3_600_000, value(0x04, 1, 0, 50)),        # 01:00 discharging, unplugged
    (DAY0 + 7_200_000, value(0x02, 1, 1, 51)),        # 02:00 charging, AC
    (DAY0 + 10_800_000, value(0x10, 1, 1, 100)),      # 03:00 full, AC
    (DAY0 + 86_400_000 + 60_000, value(0x02, 3, 2, 30)),  # next day 00:01 USB, power saving
    (DAY0 + 86_400_000 + 120_000, value(0x20, 7, 16, 31)),  # unseen flag and source
]


class Decode(unittest.TestCase):
    def test_bytes_most_significant_first(self):
        self.assertEqual(module.decode_event_value(0x02010139), (0x02, 1, 1, 57))

    def test_negative_stored_value_keeps_its_bits(self):
        self.assertEqual(module.decode_event_value(-0x7EFEFEC7), (0x81, 1, 1, 0x39))

    def test_not_a_number(self):
        self.assertIsNone(module.decode_event_value(None))
        self.assertIsNone(module.decode_event_value('x'))

    def test_unseen_values_are_labelled_with_the_raw_byte(self):
        self.assertEqual(module.status_label(0x20), 'Unknown (0x20)')
        self.assertEqual(module.plugged_label(16), 'Unknown (16)')


class Artifacts(unittest.TestCase):
    def setUp(self):
        self.root = pathlib.Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.root)

    def test_events_are_decoded_newest_first(self):
        app = make_database(self.root, APP, ROWS)
        headers, rows, source = run(module.sdhmsBatteryLevelEvents, context(self.root, [app]))
        self.assertNotIn('Source File', headers)
        self.assertEqual(source, str(app))
        self.assertEqual(len(rows), 5)
        newest, oldest = rows[0], rows[-1]
        self.assertEqual(newest[1:8],
                         (31, 'Unknown (16)', 'Unknown (0x20)', '0x20', '0x07', 'On', 16))
        self.assertEqual(rows[1][5:7], ('0x03', 'On'))
        self.assertEqual(oldest[1:4], (50, 'Not plugged', 'Discharging'))
        self.assertEqual(oldest[5:7], ('0x01', 'Off'))
        self.assertEqual(oldest[9], '0x04010032')
        self.assertEqual(oldest[10:], (-1, 1))

    def test_full_on_usb(self):
        self.assertEqual(module.decode_event_value(0x10010264), (0x10, 1, 2, 100))

    def test_table_without_id_column(self):
        app = make_database(self.root, APP, ROWS[:1], with_id=False)
        _headers, rows, _source = run(module.sdhmsBatteryLevelEvents, context(self.root, [app]))
        self.assertEqual(rows[0][-1], '')

    def test_log_copy_rows_are_merged_once(self):
        app = make_database(self.root, APP, ROWS[:3])
        log = make_database(self.root, LOG, ROWS[:4])
        headers, rows, _source = run(module.sdhmsBatteryLevelEvents,
                                     context(self.root, [log, app]))
        self.assertEqual(headers[-1], 'Source File')
        self.assertEqual([row[-1] for row in rows], [LOG, APP, APP, APP])

    def test_one_chart_row_per_utc_day(self):
        app = make_database(self.root, APP, ROWS)
        headers, (rows, html_rows), _source = run(module.sdhmsBatteryLevelChart,
                                                   context(self.root, [app]))
        self.assertEqual(headers[-1], 'Chart')
        self.assertEqual([row[:4] for row in rows], [
            ('2026-01-02', 2, '30-31', 'USB 1, Unknown (16) 1'),
            ('2026-01-01', 3, '50-100', 'Not plugged 1, AC 2'),
        ])
        self.assertEqual(rows[0][-1], 'HTML report only')
        chart = html_rows[1][-1]
        self.assertEqual(chart.count('<rect '), 3)
        self.assertIn('fill="#1e8e3e"', chart)   # AC
        self.assertIn('fill="#80868b"', chart)   # not plugged
        self.assertIn('01:00:00 UTC, 50%, Not plugged', chart)
        self.assertIn(module.OTHER_COLOUR, html_rows[0][-1])

    def test_bar_height_and_position(self):
        svg = module.day_svg([(43_200_000, 1, 100)])  # noon, 100%
        x = module.CHART_LEFT + module.PLOT_W / 2 - module.BAR_W / 2
        self.assertIn(f'<rect x="{round(x, 2)}" y="{float(module.CHART_TOP)}" ', svg)
        self.assertIn(f'height="{float(module.PLOT_H)}"', svg)
        self.assertIn('12:00:00 UTC, 100%, AC', svg)


if __name__ == '__main__':
    unittest.main()
