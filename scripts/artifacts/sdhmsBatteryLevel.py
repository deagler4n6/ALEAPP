__artifacts_v2__ = {
    "sdhmsBatteryLevelEvents": {
        "name": "SDHMS Battery Level Events (Inferred Decode)",
        "description": "Battery events from the sec_batterystats_history database of "
                       "com.sec.android.sdhms (BATTERY_EVENT_HISTORY table), with "
                       "event_value split into an inferred charge status, power source "
                       "and battery level. The decode is inferred from observed data and "
                       "has not been confirmed in Samsung code.",
        "author": "@deagler4n6, Claude",
        "creation_date": "2026-12-07",
        "last_update_date": "2026-12-08",
        "requirements": "none",
        "category": "Device Information",
        "notes": "INFERRED DECODE. event_value is read as an unsigned 32-bit integer and "
                 "split into four bytes, most significant first: B1 status flag, B2, "
                 "B3 power source, B4 level. B1 values seen were 0x02, 0x04 and 0x10. "
                 "They fit 1 << (AOSP BatteryManager BATTERY_STATUS_* - 1): 0x01 unknown, "
                 "0x02 charging, 0x04 discharging, 0x08 not charging, 0x10 full. B1 0x00 was "
                 "seen once, in the first event after a phone was set up, and is shown as "
                 "Unknown (0x00). B2 is reported as stored, in hex. It was 0x01 on a One UI "
                 "9 phone, where 0x03 matched Power saving being on (bit 0x02, inferred "
                 "from one test), and 0x11 on a One UI 8.5 phone, where the meaning of "
                 "bit 0x10 is not known; bits other than 0x02 are not decoded. B3 values seen were 0, 1 and 2. They fit AOSP "
                 "BATTERY_PLUGGED_*: 0 not plugged, 1 AC, 2 USB, 4 wireless, 8 dock. B4 "
                 "ranged 0 to 100 and moved by one per row, rising while B3 was above 0 "
                 "and falling while it was 0, which fits EXTRA_LEVEL with a scale of 100. "
                 "Values outside those seen are labelled Unknown with the raw byte. "
                 "event_type held -1 in the rows examined and is reported as stored. "
                 "The decode was worked out on one Galaxy device (One UI 8/9 era) and "
                 "has not been tested on other models or One UI versions. In the data "
                 "examined the id column restarted at 1 after 8000 with no time gap, "
                 "and the table spanned about 8 days, so older events are probably "
                 "dropped as new ones are written; this was not tested. Update Time is "
                 "update_time read as Unix milliseconds. Copies of the database under "
                 "log folders are read as in SDHMS Battery Event History, and a row "
                 "equal in every column to a row from an earlier copy is listed once.",
        "paths": ('*/com.sec.android.sdhms/databases/sec_batterystats_history*',
                  '*/log/sec_batterystats_history*'),
        "output_types": "standard",
        "artifact_icon": "battery-charging",
    },
    "sdhmsBatteryLevelChart": {
        "name": "SDHMS Battery Level by Day (Inferred Decode)",
        "description": "One chart per UTC day of the battery level recorded in each "
                       "BATTERY_EVENT_HISTORY event of com.sec.android.sdhms, coloured "
                       "by inferred power source. The decode is inferred from observed "
                       "data and has not been confirmed in Samsung code.",
        "author": "@deagler4n6, Claude",
        "creation_date": "2026-12-07",
        "last_update_date": "2026-12-08",
        "requirements": "none",
        "category": "Device Information",
        "notes": "INFERRED DECODE, as described for SDHMS Battery Level Events. Each "
                 "chart covers one UTC day, 00:00 to 24:00, and draws one bar per event "
                 "at its update_time, as high as the inferred level. Bars are coloured by "
                 "the inferred power source (B3): green AC, blue USB, purple wireless, "
                 "orange dock, grey not plugged, black for a value outside those. A bar "
                 "marks the moment an event was written; the gap to the next bar is "
                 "time with no event, not a known level. Days are UTC whatever "
                 "timezone the report is set to. The chart is drawn in the HTML report "
                 "only; the TSV and LAVA outputs hold the daily counts.",
        "paths": ('*/com.sec.android.sdhms/databases/sec_batterystats_history*',
                  '*/log/sec_batterystats_history*'),
        "output_types": ["html", "tsv", "lava"],
        "html_columns": ["Chart"],
        "artifact_icon": "bar-chart-2",
    },
}

import datetime
from collections import Counter

from scripts.artifacts.samsungBatteryStats import _read_copies, _ms_to_utc
from scripts.html_safe import esc
from scripts.ilapfuncs import artifact_processor, does_column_exist_in_db

# Inferred meanings. See the notes above: none of these is confirmed in Samsung code.
STATUS_FLAGS = {0x01: 'Unknown', 0x02: 'Charging', 0x04: 'Discharging',
                0x08: 'Not charging', 0x10: 'Full'}
PLUGGED = {0: 'Not plugged', 1: 'AC', 2: 'USB', 4: 'Wireless', 8: 'Dock'}
PLUGGED_COLOUR = {0: '#80868b', 1: '#1e8e3e', 2: '#1a73e8', 4: '#9334e6', 8: '#e8710a'}
OTHER_COLOUR = '#202124'

_QUERY = '''
    SELECT update_time, event_type, event_value, {columns}
    FROM BATTERY_EVENT_HISTORY
    ORDER BY update_time DESC
'''


def decode_event_value(value):
    '''(B1 status flag, B2, B3 plugged, B4 level) from event_value, or None.

    The value is read as unsigned 32-bit, so a negative stored integer keeps its bits.
    '''
    try:
        number = int(value) & 0xFFFFFFFF
    except (TypeError, ValueError):
        return None
    return (number >> 24) & 0xFF, (number >> 16) & 0xFF, (number >> 8) & 0xFF, number & 0xFF


def status_label(flag):
    return STATUS_FLAGS.get(flag, f'Unknown (0x{flag:02X})')


def plugged_label(plugged):
    return PLUGGED.get(plugged, f'Unknown ({plugged})')


def _id_columns(path):
    # older One UI versions lack the id column
    return 'id' if does_column_exist_in_db(path, 'BATTERY_EVENT_HISTORY', 'id') else "''"


def _events(context):
    '''Decoded events, newest first: (ms, type, value, id, decoded, source).'''
    rows, paths, several = _read_copies(context, 'BATTERY_EVENT_HISTORY', _id_columns, _QUERY)
    events = []
    for update_time, event_type, event_value, row_id, source in rows:
        events.append((update_time, event_type, event_value, row_id,
                       decode_event_value(event_value), source))
    return events, paths, several


@artifact_processor
def sdhmsBatteryLevelEvents(context):
    events, paths, several = _events(context)
    data_headers = (
        ('Update Time', 'datetime'),
        'Level % (inferred)',
        'Power Source (inferred)',
        'Status (inferred)',
        'Status Flag (B1)',
        'B2 (bit field)',
        'Power Saving (inferred, B2 bit 1)',
        'Power Source Code (B3)',
        'Event Value',
        'Event Value (hex)',
        'Event Type',
        'ID',
    )
    data_list = []
    for update_time, event_type, event_value, row_id, decoded, source in events:
        if decoded:
            flag, byte2, plugged, level = decoded
            parts = (level, plugged_label(plugged), status_label(flag), f'0x{flag:02X}',
                     f'0x{byte2:02X}', 'On' if byte2 & 0x02 else 'Off', plugged, event_value, f'0x{int(event_value) & 0xFFFFFFFF:08X}')
        else:
            parts = ('', '', '', '', '', '', '', event_value, '')
        row = (_ms_to_utc(update_time),) + parts + (event_type, row_id)
        data_list.append(row + ((source,) if several else ()))
    if several:
        data_headers += ('Source File',)
    return data_headers, data_list, '\n'.join(paths)


# Chart geometry, in SVG user units. The SVG scales to the cell width.
_W, _H = 760, 140
CHART_LEFT, _RIGHT, CHART_TOP, _BOTTOM = 40, 10, 8, 22
PLOT_W = _W - CHART_LEFT - _RIGHT
PLOT_H = _H - CHART_TOP - _BOTTOM
_DAY_MS = 86_400_000
BAR_W = 0.8


def day_svg(day_events):
    '''Inline SVG for one UTC day. day_events: [(ms into day, plugged, level)].

    Only numbers computed here and constant labels reach the markup, and each goes
    through esc() as well.
    '''
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {esc(_W)} {esc(_H)}" '
             f'width="{esc(_W)}" height="{esc(_H)}" style="font:10px sans-serif;min-width:{esc(_W)}px" '
             'role="img" aria-label="Battery level by time of day">']
    for pct in (0, 50, 100):
        y = CHART_TOP + PLOT_H * (1 - pct / 100)
        parts.append(f'<line x1="{esc(CHART_LEFT)}" x2="{esc(_W - _RIGHT)}" y1="{esc(y)}" '
                     f'y2="{esc(y)}" stroke="#dadce0" stroke-width="0.5"/>')
        parts.append(f'<text x="{esc(CHART_LEFT - 4)}" y="{esc(y + 3)}" text-anchor="end" '
                     f'fill="#5f6368">{esc(pct)}</text>')
    for hour in range(0, 25, 3):
        x = CHART_LEFT + PLOT_W * hour / 24
        parts.append(f'<line x1="{esc(x)}" x2="{esc(x)}" y1="{esc(CHART_TOP + PLOT_H)}" '
                     f'y2="{esc(CHART_TOP + PLOT_H + 3)}" stroke="#5f6368" stroke-width="0.5"/>')
        anchor = 'start' if hour == 0 else 'end' if hour == 24 else 'middle'
        parts.append(f'<text x="{esc(x)}" y="{esc(_H - 6)}" text-anchor="{esc(anchor)}" '
                     f'fill="#5f6368">{esc(f"{hour % 24:02d}:00" if hour < 24 else "24:00")}</text>')
    for ms, plugged, level in sorted(day_events):
        level = max(0, min(int(level), 100))
        x = round(CHART_LEFT + PLOT_W * ms / _DAY_MS - BAR_W / 2, 2)
        height = round(PLOT_H * level / 100, 2)
        y = round(CHART_TOP + PLOT_H - height, 2)
        colour = PLUGGED_COLOUR.get(plugged, OTHER_COLOUR)
        seconds = ms // 1000
        stamp = f'{seconds // 3600:02d}:{seconds // 60 % 60:02d}:{seconds % 60:02d}'
        parts.append(f'<rect x="{esc(x)}" y="{esc(y)}" width="{esc(BAR_W)}" '
                     f'height="{esc(height)}" fill="{esc(colour)}"><title>'
                     f'{esc(stamp)} UTC, {esc(level)}%, {esc(plugged_label(plugged))}'
                     '</title></rect>')
    parts.append(f'<line x1="{esc(CHART_LEFT)}" x2="{esc(_W - _RIGHT)}" '
                 f'y1="{esc(CHART_TOP + PLOT_H)}" y2="{esc(CHART_TOP + PLOT_H)}" stroke="#5f6368" '
                 'stroke-width="0.75"/>')
    parts.append('</svg>')
    return ''.join(parts)


def legend_html(plugged_codes):
    items = []
    for code in sorted(plugged_codes):
        colour = PLUGGED_COLOUR.get(code, OTHER_COLOUR)
        items.append(f'<span style="display:inline-block;width:10px;height:10px;'
                     f'background:{esc(colour)};margin:0 4px 0 10px"></span>'
                     f'{esc(plugged_label(code))}')
    return '<div style="font-size:11px">' + ''.join(items) + '</div>'


@artifact_processor
def sdhmsBatteryLevelChart(context):
    events, paths, _several = _events(context)
    days = {}
    for update_time, _type, _value, _id, decoded, _source in events:
        if not decoded or update_time in (None, ''):
            continue
        ms = int(update_time)
        day = datetime.datetime.fromtimestamp(ms // 1000, datetime.timezone.utc).date()
        day_start = int(datetime.datetime(day.year, day.month, day.day,
                                          tzinfo=datetime.timezone.utc).timestamp() * 1000)
        _flag, _b2, plugged, level = decoded
        days.setdefault(day, []).append((ms - day_start, plugged, level))

    data_headers = ('Day (UTC)', 'Events', 'Level % Range', 'Events by Power Source',
                    'Chart')
    data_list, html_list = [], []
    for day in sorted(days, reverse=True):
        day_events = days[day]
        levels = [level for _ms, _plugged, level in day_events]
        sources = Counter(plugged for _ms, plugged, _level in day_events)
        by_source = ', '.join(f'{plugged_label(code)} {sources[code]}'
                              for code in sorted(sources))
        base = (day.isoformat(), len(day_events), f'{min(levels)}-{max(levels)}', by_source)
        data_list.append(base + ('HTML report only',))
        html_list.append(base + (legend_html(sources) + day_svg(day_events),))
    return data_headers, (data_list, html_list), '\n'.join(paths)
