__artifacts_v2__ = {
    "sdhmsAppBatteryByDay": {
        "name": "SDHMS App Battery Usage by Day (Device care, Inferred)",
        "description": "Per-app battery use for each day, rebuilt from the "
                       "sec_batterystats_history database of com.sec.android.sdhms "
                       "(APP_HISTORY and DEVICE_HISTORY tables) the way Device care's "
                       "battery screen appears to compute it: app %, total, screen and "
                       "background time, wake-ups, wakelock and CPU time, packets, GPS and "
                       "Bluetooth scan. The method is inferred from matching Device care "
                       "on one phone and is not confirmed in Samsung code.",
        "author": "@deagler4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-08",
        "requirements": "none",
        "category": "Device Information",
        "notes": "INFERRED METHOD, matched against Device care screenshots of one Galaxy "
                 "device (One UI 8/9 era) for one day per app and six days for the daily "
                 "total; not tested on other models or One UI versions. A day holds the "
                 "APP_HISTORY rows whose start_time falls in it, so a row that starts "
                 "before midnight and ends after it counts wholly in the earlier day. "
                 "Days are UTC. The phone examined was set to UK time in December "
                 "(UTC+0), so whether Device care uses UTC or the phone's local day is "
                 "not settled; on a phone in another time zone the days may not match "
                 "Device care. Total Usage is p0_top_time to p5_hw_time added together "
                 "(p6_cached_time left out) and shown truncated to the minute, as Device "
                 "care shows it. Screen is screen_time and Background is Total minus "
                 "Screen. Times are read as milliseconds. App % is the app's power over "
                 "the day's DEVICE_HISTORY all_power, times the day's discharge "
                 "(screen_on_discharge plus screen_off_discharge, read as 0.1% units), "
                 "rounded half up to 0.1. Wakelock, CPU, GPS, Bluetooth scan and audio "
                 "time, wake-up alarms and packets are plain sums of the stored values. "
                 "Two APP_HISTORY layouts are read, chosen per database from its "
                 "columns. One UI 9 has screen_time and p0_top_time to p6_cached_time; "
                 "everything above was matched on that layout. One UI 8.5 and older have "
                 "fg_time and bg_time instead; there Screen is fg_time, Background is "
                 "bg_time, Total Usage is the two added and Cached is empty. On one One UI "
                 "8.5 test phone (one day) the same app % formula matched Device care for "
                 "the 8 apps of its full-day view, and fg_time matched its on-screen time (62 s shown "
                 "as 1 m, under a minute as Less than 1 m); background and total were not "
                 "shown there and are unverified. On that phone a view of the same day taken "
                 "earlier left out two apps whose rows were already in APP_HISTORY; the later "
                 "full-day view listed them. Columns a database lacks (such as "
                 "bluetooth_scan on older versions) read as 0. Name is looked up by app ID (uid "
                 "modulo 100000) in packages.list, then packages.xml, then the most "
                 "frequent process_name for the uid in the thermal_log CPUSTAT table "
                 "(text after a colon dropped), then the AOSP fixed system UIDs. Device "
                 "care did not list uids below 10000 on the phone examined, which the "
                 "Shown in Device care column reflects. Android users 95 and 150 are "
                 "labelled Dual Messenger and Secure Folder, the users those features had "
                 "on the phone examined; check the device's own user list. App groups with every "
                 "figure zero are left out. Copies of the database under log folders are "
                 "read and de-duplicated as in SDHMS Battery App History.",
        "paths": ('*/com.sec.android.sdhms/databases/sec_batterystats_history*',
                  '*/log/sec_batterystats_history*',
                  '*/com.sec.android.sdhms/databases/thermal_log*',
                  '*/system/packages.list',
                  '*/system/packages.xml'),
        "output_types": "standard",
        "artifact_icon": "battery-charging",
    },
    "sdhmsAppBatteryBySlot": {
        "name": "SDHMS App Battery Usage by 2-Hour Slot (Device care, Inferred)",
        "description": "Per-app battery use for each 2-hour slot, rebuilt from the "
                       "sec_batterystats_history database of com.sec.android.sdhms the "
                       "way Device care's battery graph appears to compute it when a bar "
                       "is selected. The method is inferred and not confirmed in Samsung "
                       "code.",
        "author": "@deagler4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-08",
        "requirements": "none",
        "category": "Device Information",
        "notes": "INFERRED METHOD, as described for SDHMS App Battery Usage by Day. A slot "
                 "holds the APP_HISTORY rows whose start_time is at or after the slot "
                 "start and before the slot end (UTC 00:00, 02:00 and so on), so the "
                 "last row can run past the slot end. App % for a slot uses the whole "
                 "day's all_power and discharge, not the slot's own: that matched Device "
                 "care in 13 of 13 checks, the slot's own figures in 8 of 13. Slot Start "
                 "and Slot End are UTC. App groups with every figure zero are left out.",
        "paths": ('*/com.sec.android.sdhms/databases/sec_batterystats_history*',
                  '*/log/sec_batterystats_history*',
                  '*/com.sec.android.sdhms/databases/thermal_log*',
                  '*/system/packages.list',
                  '*/system/packages.xml'),
        "output_types": "standard",
        "artifact_icon": "battery-charging",
    },
    "sdhmsAppBatteryAllPeriod": {
        "name": "SDHMS App Battery Usage, Whole Table",
        "description": "One row per app summed over the APP_HISTORY rows in the "
                       "sec_batterystats_history database of com.sec.android.sdhms: power, screen, background and "
                       "total time, packets, CPU, wakelock, GPS and Bluetooth scan, with "
                       "the first and last day and the number of days the app has data.",
        "author": "@deagler4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-08",
        "requirements": "none",
        "category": "Device Information",
        "notes": "Figures are plain sums over all APP_HISTORY rows for the uid, read as "
                 "in SDHMS App Battery Usage by Day, including the One UI 8.5 layout "
                 "(Screen = fg_time). Power is the sum of the stored power column; Device "
                 "care shows no percentage for a whole period, so none is given here. "
                 "Days are UTC days of start_time. Days With Data counts days with at "
                 "least one APP_HISTORY row for the uid that is not all zero. The first "
                 "and last days of the table are usually partial. Name lookup, user "
                 "labels and copies are handled as in the daily report.",
        "paths": ('*/com.sec.android.sdhms/databases/sec_batterystats_history*',
                  '*/log/sec_batterystats_history*',
                  '*/com.sec.android.sdhms/databases/thermal_log*',
                  '*/system/packages.list',
                  '*/system/packages.xml'),
        "output_types": "standard",
        "artifact_icon": "battery-charging",
    },
    "sdhmsBatteryDaySummary": {
        "name": "SDHMS Battery Use by Day (Device care, Inferred)",
        "description": "Daily battery use, screen on and screen off time from the "
                       "DEVICE_HISTORY table of the sec_batterystats_history database of "
                       "com.sec.android.sdhms, with the gaps between its time windows. "
                       "The method is inferred and not confirmed in Samsung code.",
        "author": "@deagler4n6, Claude",
        "creation_date": "2026-12-08",
        "last_update_date": "2026-12-08",
        "requirements": "none",
        "category": "Device Information",
        "notes": "INFERRED METHOD. A day holds the DEVICE_HISTORY rows whose start_time "
                 "falls in it (UTC; see SDHMS App Battery Usage by Day on time zones). "
                 "Daily Usage % is the day's screen_on_discharge plus "
                 "screen_off_discharge, read as 0.1% units and truncated to a whole "
                 "percent: that matched Device care on 6 of 6 days on one phone. Screen "
                 "On and Screen Off are screen_on_time and screen_off_time read as "
                 "milliseconds. A gap is time between the end of one window and the "
                 "start of the next of more than 60 seconds; it is listed under the day "
                 "it starts in. On the phone examined gaps were seen while charging and "
                 "just before a charger was connected, and the sec_batterystats_ext "
                 "database covered at least one of them, so Device care totals that "
                 "come from that database can run a few minutes longer. The first and "
                 "last days in the table are usually partial.",
        "paths": ('*/com.sec.android.sdhms/databases/sec_batterystats_history*',
                  '*/log/sec_batterystats_history*'),
        "output_types": "standard",
        "artifact_icon": "battery",
    },
}

import datetime
import sqlite3
import xml.etree.ElementTree as ElementTree
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_HALF_UP

from scripts.artifacts.samsungBatteryStats import _read_copies, _ms_to_utc
from scripts.ilapfuncs import (abxread, artifact_processor, checkabx,
                               get_sqlite_db_records, logfunc)

DAY_MS = 86_400_000
SLOT_MS = 7_200_000
GAP_MS = 60_000
USER_RANGE = 100_000
FIRST_APP_ID = 10_000

# Inferred Samsung user ids. Check the device's own user list.
SAMSUNG_USERS = {0: 'Owner', 95: 'Dual Messenger', 150: 'Secure Folder'}

# AOSP fixed UIDs, android_filesystem_config.h (main, read 2026-12-08), the ones most
# often seen in battery data.
AOSP_UIDS = {
    0: 'root (AID_ROOT)', 1000: 'system (AID_SYSTEM)', 1001: 'radio (AID_RADIO)',
    1002: 'bluetooth (AID_BLUETOOTH)', 1003: 'graphics (AID_GRAPHICS)',
    1005: 'audio (AID_AUDIO)', 1010: 'wifi (AID_WIFI)', 1013: 'media (AID_MEDIA)',
    1017: 'keystore (AID_KEYSTORE)', 1019: 'drm (AID_DRM)', 1021: 'gps (AID_GPS)',
    1027: 'nfc (AID_NFC)', 1036: 'logd (AID_LOGD)', 1041: 'audioserver (AID_AUDIOSERVER)',
    1046: 'mediacodec (AID_MEDIA_CODEC)', 1047: 'cameraserver (AID_CAMERASERVER)',
    1051: 'dns (AID_DNS)', 1066: 'statsd (AID_STATSD)', 1068: 'secure_element (AID_SECURE_ELEMENT)',
    1069: 'lmkd (AID_LMKD)', 1072: 'gpu_service (AID_GPU_SERVICE)',
    1073: 'network_stack (AID_NETWORK_STACK)', 1082: 'artd (AID_ARTD)',
    1083: 'uwb (AID_UWB)', 2000: 'shell (AID_SHELL)', 9999: 'nobody (AID_NOBODY)',
}

# APP_HISTORY columns read; one missing from a copy is read as NULL.
APP_COLUMNS = ('start_time', 'uid', 'power', 'screen_time',
               'p0_top_time', 'p1_fgs_time', 'p2_fg_time', 'p3_bg_time',
               'p4_ts_time', 'p5_hw_time', 'p6_cached_time',
               'cpu_time', 'wakelock_time', 'wakeup_alarm', 'mobile_packet',
               'wifi_packet', 'gps_time', 'bluetooth_scan', 'audio_time',
               'fg_time', 'bg_time')
DEVICE_COLUMNS = ('start_time', 'end_time', 'all_power', 'screen_on_time',
                  'screen_off_time', 'screen_on_discharge', 'screen_off_discharge')
# Plain sums, in report order: (APP_HISTORY column, header).
SUMS = (('cpu_time', 'CPU Time (ms, inferred)'),
        ('wakelock_time', 'Wakelock Time (ms, inferred)'),
        ('wakeup_alarm', 'Wake-up Alarms'),
        ('mobile_packet', 'Mobile Packets'),
        ('wifi_packet', 'Wi-Fi Packets'),
        ('gps_time', 'GPS Time (as stored)'),
        ('bluetooth_scan', 'Bluetooth Scan (as stored)'),
        ('audio_time', 'Audio Time (as stored)'))
_TOTAL_PARTS = APP_COLUMNS[4:10]
_INDEX = {name: number for number, name in enumerate(APP_COLUMNS)}


def _select_list(table, wanted):
    def column_sql(path):
        present = {str(row[1]).lower() for row in
                   get_sqlite_db_records(path, f"PRAGMA table_info('{table}')")}
        return ', '.join(name if name in present else f'NULL AS {name}' for name in wanted)
    return column_sql


def _num(value):
    return value if isinstance(value, (int, float)) else 0


def duration(ms):
    '''Milliseconds as "Hh MMm", truncated to the minute, or "" for None.'''
    if ms is None:
        return ''
    minutes = int(ms) // 60_000
    return f'{minutes // 60}h {minutes % 60:02d}m'


def app_percent(power, day_power, day_discharge):
    '''Device care app % (inferred), rounded half up to 0.1, or "" if not computable.'''
    if not day_power:
        return ''
    share = Decimal(repr(float(power))) / Decimal(repr(float(day_power)))
    value = share * Decimal(int(day_discharge)) / 10
    return float(value.quantize(Decimal('0.1'), rounding=ROUND_HALF_UP))


def day_of(ms):
    return datetime.datetime.fromtimestamp((int(ms) // DAY_MS) * DAY_MS / 1000,
                                           datetime.timezone.utc).date().isoformat()


# ---------------------------------------------------------------- UID names

# what reading packages.list, packages.xml (plain or ABX) or thermal_log can raise
_MAP_ERRORS = (OSError, UnicodeError, ValueError, KeyError, IndexError, TypeError,
               EOFError, ElementTree.ParseError, sqlite3.Error)


def _file_name(path):
    return str(path).replace('\\', '/').rsplit('/', 1)[-1]


def _packages_list(path, names):
    with open(path, encoding='utf-8', errors='replace') as source:
        for line in source:
            parts = line.split()
            if len(parts) >= 2 and parts[1].isdigit():
                names.setdefault(int(parts[1]) % USER_RANGE, set()).add(parts[0])


def _packages_xml(path, names, shared):
    if checkabx(path):
        root = abxread(path, False).getroot()
    else:
        root = ElementTree.parse(path).getroot()
    for element in root.iter():
        tag = element.tag
        name = element.get('name')
        uid = element.get('userId') or element.get('sharedUserId')
        if not name or not uid or not str(uid).isdigit():
            continue
        app_id = int(uid) % USER_RANGE
        if tag == 'shared-user':
            shared[app_id] = name
        elif tag == 'package':
            names.setdefault(app_id, set()).add(name)


def _cpustat(path, exact, by_app):
    for process, uid, count in get_sqlite_db_records(
            path, 'SELECT process_name, uid, COUNT(*) FROM CPUSTAT '
                  'WHERE process_name IS NOT NULL GROUP BY 1, 2'):
        try:
            uid = int(uid)
        except (TypeError, ValueError):
            continue
        base = str(process).split(':', 1)[0].strip()
        if base:
            exact.setdefault(uid, Counter())[base] += count
            by_app.setdefault(uid % USER_RANGE, Counter())[base] += count


def _label(packages):
    ordered = sorted(packages)
    if len(ordered) <= 3:
        return ', '.join(ordered)
    return ', '.join(ordered[:3]) + f' (+{len(ordered) - 3} more)'


def uid_namer(context):
    '''A function uid -> (name, source) from whatever mapping files were found.'''
    from_list, from_xml, shared = {}, {}, {}
    cpu_exact, cpu_app = {}, {}
    used = []
    for path in context.get_files_found():
        path = str(path)
        name = _file_name(path)
        try:
            if name == 'packages.list':
                _packages_list(path, from_list)
            elif name == 'packages.xml':
                _packages_xml(path, from_xml, shared)
            elif name == 'thermal_log':
                _cpustat(path, cpu_exact, cpu_app)
            else:
                continue
            used.append(path)
        except _MAP_ERRORS as ex:  # one bad mapping file must not stop the report
            logfunc(f'SDHMS app battery: {context.get_relative_path(path)} '
                    f'not used for names ({ex})')

    def lookup(uid):
        app_id = uid % USER_RANGE
        if app_id in from_list:
            return _label(from_list[app_id]), 'packages.list'
        if app_id in shared:
            return shared[app_id], 'packages.xml shared-user'
        if app_id in from_xml:
            return _label(from_xml[app_id]), 'packages.xml'
        if uid in cpu_exact:
            return cpu_exact[uid].most_common(1)[0][0], 'thermal_log CPUSTAT (uid)'
        if app_id in cpu_app:
            return cpu_app[app_id].most_common(1)[0][0], 'thermal_log CPUSTAT (app ID)'
        if app_id in AOSP_UIDS:
            return AOSP_UIDS[app_id], 'AOSP fixed UID'
        return '', ''
    lookup.sources = used
    return lookup


def user_label(uid):
    user = uid // USER_RANGE
    return f'{user} ({SAMSUNG_USERS[user]})' if user in SAMSUNG_USERS else str(user)


# ---------------------------------------------------------------- reading

def _app_rows(context):
    return _read_copies(context, 'APP_HISTORY', _select_list('APP_HISTORY', APP_COLUMNS),
                        'SELECT {columns} FROM APP_HISTORY')


def _device_rows(context):
    return _read_copies(context, 'DEVICE_HISTORY',
                        _select_list('DEVICE_HISTORY', DEVICE_COLUMNS),
                        'SELECT {columns} FROM DEVICE_HISTORY')


def device_days(rows):
    '''{day: dict} of DEVICE_HISTORY sums per UTC day of start_time, plus gaps.'''
    days, gaps = {}, {}
    previous_end = None
    for row in sorted(rows, key=lambda row: (_num(row[0]), _num(row[1]))):
        start, end, all_power, on, off, on_dis, off_dis = row[:7]
        if start is None:
            continue
        day = days.setdefault(day_of(start), {
            'all_power': 0.0, 'discharge': 0, 'on': 0, 'off': 0, 'rows': 0,
            'first': start, 'last': end, 'gaps': []})
        day['all_power'] += _num(all_power)
        day['discharge'] += _num(on_dis) + _num(off_dis)
        day['on'] += _num(on)
        day['off'] += _num(off)
        day['rows'] += 1
        day['first'] = min(day['first'], start)
        day['last'] = max(_num(day['last']), _num(end))
        if previous_end is not None and start - previous_end > GAP_MS:
            gaps.setdefault(day_of(previous_end), []).append((previous_end, start))
        if end is not None:
            previous_end = max(_num(previous_end), end)
    for day, found in gaps.items():
        if day in days:
            days[day]['gaps'] = found
    return days


def app_groups(rows, bucket_ms):
    '''{(bucket start ms, uid): sums} for APP_HISTORY rows by start_time bucket.'''
    groups = {}
    for row in rows:
        start, uid = row[_INDEX['start_time']], row[_INDEX['uid']]
        if start is None or uid is None:
            continue
        key = ((int(start) // bucket_ms) * bucket_ms, int(uid))
        group = groups.setdefault(key, defaultdict(float))
        group['rows'] += 1
        group['power'] += _num(row[_INDEX['power']])
        if row[_INDEX['p0_top_time']] is not None:
            group['total'] += sum(_num(row[_INDEX[name]]) for name in _TOTAL_PARTS)
            group['screen'] += _num(row[_INDEX['screen_time']])
            group['cached'] += _num(row[_INDEX['p6_cached_time']])
        else:
            group['legacy'] = 1
            group['total'] += _num(row[_INDEX['fg_time']]) + _num(row[_INDEX['bg_time']])
            group['screen'] += _num(row[_INDEX['fg_time']])
        for name, _header in SUMS:
            group[name] += _num(row[_INDEX[name]])
    return groups


def _is_empty(group):
    return not any(value for name, value in group.items() if name not in ('rows', 'legacy'))


def _app_report(context, bucket_ms):
    rows, paths, several = _app_rows(context)
    device_rows, _device_paths, _several = _device_rows(context)
    days = device_days(device_rows)
    name_of = uid_namer(context)
    sources = {}
    for row in rows:
        sources.setdefault((int(_num(row[0])) // bucket_ms) * bucket_ms, set()).add(row[-1])

    data_list = []
    for (bucket, uid), group in app_groups(rows, bucket_ms).items():
        if _is_empty(group):
            continue
        day = days.get(day_of(bucket), {})
        percent = app_percent(group['power'], day.get('all_power'), day.get('discharge', 0))
        name, name_source = name_of(uid)
        legacy = bool(group.get('legacy'))
        total = int(group['total'])
        screen = int(group['screen'])
        background = total - screen
        if bucket_ms == DAY_MS:
            when = (day_of(bucket),)
        else:
            when = (_ms_to_utc(bucket), _ms_to_utc(bucket + bucket_ms))
        sort_key = (-bucket, -(percent or 0), -group['power'], uid)
        data_list.append((sort_key, when + (
            percent, name, uid, user_label(uid), uid % USER_RANGE,
            duration(total), duration(screen), duration(background),
            total, screen, background,
            '' if legacy else int(group['cached']),
            round(group['power'], 6),
        ) + tuple(int(group[name]) for name, _header in SUMS) + (
            int(group['rows']),
            'One UI 8.5 or older (fg_time/bg_time)' if legacy
            else 'One UI 9 (p0..p5, screen_time)',
            name_source,
            'Yes' if uid % USER_RANGE >= FIRST_APP_ID else 'No (system uid)',
        ) + ((', '.join(sorted(sources.get(bucket, ()))),) if several else ())))

    data_list.sort(key=lambda row: row[0])
    data_list = [row for _key, row in data_list]
    if bucket_ms == DAY_MS:
        headers = ('Day (UTC)',)
    else:
        headers = (('Slot Start', 'datetime'), ('Slot End', 'datetime'))
    headers += ('App % (Device care, inferred)', 'Name', 'UID', 'Android User', 'App ID',
                'Total Usage', 'Screen', 'Background', 'Total Usage (ms)', 'Screen (ms)',
                'Background (ms)', 'p6_cached_time (not in total)', 'Power')
    headers += tuple(header for _name, header in SUMS)
    headers += ('History Rows', 'Schema', 'Name Source', 'Shown in Device care (inferred)')
    if several:
        headers += ('Source Files',)
    return headers, data_list, '\n'.join(list(paths) + name_of.sources)


@artifact_processor
def sdhmsAppBatteryByDay(context):
    return _app_report(context, DAY_MS)


@artifact_processor
def sdhmsAppBatteryBySlot(context):
    return _app_report(context, SLOT_MS)


# Held back (Eric, 2026-12-08) until discussed with ALEAPP maintainers. When True, the
# all-data report adds two derived columns before Name:
#   Battery Use (% points, derived): sum over days of the app's unrounded daily Device
#     care app % (power / day all_power x day discharge / 10), rounded half up to 0.1
#     at the end; percentage points of battery used across the period, can pass 100.
#     Days with no DEVICE_HISTORY rows add nothing (counted in Days Without Device Data).
#   Share of All Power % (derived): app power / summed all_power, both over the days
#     that have DEVICE_HISTORY rows; independent of discharge.
INCLUDE_DERIVED_PERCENT = False


@artifact_processor
def sdhmsAppBatteryAllPeriod(context):
    rows, paths, several = _app_rows(context)
    device_rows, _device_paths, _several = _device_rows(context)
    days = device_days(device_rows)
    name_of = uid_namer(context)
    apps = {}
    for (bucket, uid), group in app_groups(rows, DAY_MS).items():
        if _is_empty(group):
            continue
        day_name = day_of(bucket)
        app = apps.setdefault(uid, {'groups': [], 'days': [], 'points': Decimal(0),
                                    'day_power': 0.0, 'power_seen': 0.0,
                                    'no_device': 0})
        app['groups'].append(group)
        app['days'].append(day_name)
        day = days.get(day_name)
        if day and day['all_power']:
            share = Decimal(repr(float(group['power']))) / Decimal(repr(float(day['all_power'])))
            app['points'] += share * Decimal(int(day['discharge'])) / 10
            app['day_power'] += day['all_power']
            app['power_seen'] += group['power']
        else:
            app['no_device'] += 1

    data_list = []
    for uid, app in apps.items():
        total_of = lambda name, groups=app['groups']: sum(group[name] for group in groups)
        legacy_rows = sum(1 for group in app['groups'] if group.get('legacy'))
        total, screen = int(total_of('total')), int(total_of('screen'))
        power = total_of('power')
        points = float(app['points'].quantize(Decimal('0.1'), rounding=ROUND_HALF_UP))
        share = round(app['power_seen'] / app['day_power'] * 100, 3) if app['day_power'] else ''
        schema = ('Mixed' if 0 < legacy_rows < len(app['groups']) else
                  'One UI 8.5 or older (fg_time/bg_time)' if legacy_rows else
                  'One UI 9 (p0..p5, screen_time)')
        name, name_source = name_of(uid)
        derived = (points, share) if INCLUDE_DERIVED_PERCENT else ()
        no_device = (app['no_device'],) if INCLUDE_DERIVED_PERCENT else ()
        key = (-points, -power, uid) if INCLUDE_DERIVED_PERCENT else (-power, uid)
        data_list.append((key, derived + (
            name, uid, user_label(uid), uid % USER_RANGE,
            min(app['days']), max(app['days']), len(app['days'])) + no_device + (
            duration(total), duration(screen), duration(total - screen),
            total, screen, total - screen, round(power, 6),
        ) + tuple(int(total_of(name)) for name, _header in SUMS) + (
            int(total_of('rows')), schema, name_source,
            'Yes' if uid % USER_RANGE >= FIRST_APP_ID else 'No (system uid)',
        )))
    data_list.sort(key=lambda row: row[0])
    data_list = [row for _key, row in data_list]
    headers = (('Battery Use (% points, derived)', 'Share of All Power % (derived)')
               if INCLUDE_DERIVED_PERCENT else ())
    headers += ('Name', 'UID', 'Android User', 'App ID', 'First Day (UTC)',
                'Last Day (UTC)', 'Days With Data')
    headers += ('Days Without Device Data',) if INCLUDE_DERIVED_PERCENT else ()
    headers += ('Total Usage', 'Screen', 'Background', 'Total Usage (ms)', 'Screen (ms)',
                'Background (ms)', 'Power')
    headers += tuple(header for _name, header in SUMS)
    headers += ('History Rows', 'Schema', 'Name Source', 'Shown in Device care (inferred)')
    del several  # one row per app spans copies; the source list names them all
    return headers, data_list, '\n'.join(list(paths) + name_of.sources)


def _clock(ms):
    seconds = (int(ms) % DAY_MS) // 1000
    return f'{seconds // 3600:02d}:{seconds // 60 % 60:02d}:{seconds % 60:02d}'


@artifact_processor
def sdhmsBatteryDaySummary(context):
    rows, paths, _several = _device_rows(context)
    days = device_days(rows)
    ordered = sorted(days)
    data_list = []
    for day in reversed(ordered):
        figures = days[day]
        gap_ms = sum(end - start for start, end in figures['gaps'])
        gap_text = '; '.join(
            f'{_clock(start)} to {_clock(end)} ({duration(end - start)})'
            for start, end in figures['gaps'])
        partial = 'Yes (first day in table)' if day == ordered[0] else \
            'Yes (last day in table)' if day == ordered[-1] else ''
        data_list.append((
            day, int(figures['discharge']) // 10, int(figures['discharge']),
            duration(figures['on']), duration(figures['off']),
            duration(figures['on'] + figures['off']),
            int(figures['on']), int(figures['off']), round(figures['all_power'], 6),
            figures['rows'], _ms_to_utc(figures['first']), _ms_to_utc(figures['last']),
            len(figures['gaps']), duration(gap_ms), gap_text, partial))
    headers = ('Day (UTC)', 'Daily Usage % (Device care, inferred)',
               'Discharge (0.1% units, inferred)', 'Screen On', 'Screen Off',
               'On Battery (screen on + off)', 'Screen On (ms)', 'Screen Off (ms)',
               'All Power', 'History Rows', ('First Window Start', 'datetime'),
               ('Last Window End', 'datetime'), 'Gaps over 60 s',
               'Gap Time', 'Gaps (UTC)', 'Partial Day')
    return headers, data_list, '\n'.join(paths)
