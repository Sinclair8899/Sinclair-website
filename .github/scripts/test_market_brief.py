#!/usr/bin/env python3
"""Offline, socket-disabled EOD regression tests. Run this file directly."""
import contextlib
import copy
import io
import json
import math
from pathlib import Path
import socket
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

import update_market_brief as m
from update_indicators import format_indicator_series


def setUpModule():
    patch = mock.patch.object(socket, 'socket', side_effect=AssertionError('network forbidden in offline tests'))
    patch.start()
    unittest.addModuleCleanup(patch.stop)


def ts(value):
    return datetime.fromisoformat(value.replace('Z', '+00:00')).timestamp()


def fixture(days=None, *, zone='America/New_York', opening='13:30', closing='20:00'):
    days = days or ['2026-10-21', '2026-10-22', '2026-10-23', '2026-10-26',
                    '2026-10-27', '2026-10-28', '2026-10-29', '2026-10-30']
    periods = [[{'start': ts(d+'T'+opening+':00Z'), 'end': ts(d+'T'+closing+':00Z')}] for d in days]
    daily = {'meta': {'symbol': 'TEST', 'exchangeTimezoneName': zone, 'dataGranularity': '1d'},
             'timestamp': [p[0]['start'] for p in periods],
             'indicators': {'quote': [{'close': [100+i for i in range(len(days))],
                                       'high': [102+i for i in range(len(days))],
                                       'low': [98+i for i in range(len(days))]}]}}
    schedule = {'meta': {'symbol': 'TEST', 'exchangeTimezoneName': zone, 'tradingPeriods': periods}}
    return daily, schedule


def quote(daily):
    return daily['indicators']['quote'][0]


def select(daily, schedule, now='2026-10-30T14:00:00Z'):
    return m.completed_series(daily, schedule, ts(now))


class CompletedSessionTests(unittest.TestCase):
    def setUp(self):
        self.daily, self.schedule = fixture()

    def test_during_session_filters_all_arrays_and_metrics(self):
        quote(self.daily)['close'][-1] = 99999
        quote(self.daily)['high'][-1] = 999999
        quote(self.daily)['low'][-1] = 1
        series = select(self.daily, self.schedule)
        self.assertEqual(series.closes, list(range(100, 107)))
        self.assertEqual((series.highs[-1], series.lows[-1]), (108, 104))
        self.assertEqual(series.dates[-1], '2026-10-29')
        self.assertEqual(m.move(series.closes)['last'], 106)
        self.assertEqual(m.move(series.closes)['d1'], .95)
        self.assertEqual(m.move(series.closes)['spark'][-1], 106)
        self.assertEqual(series.provenance()['session_end_utc'], '2026-10-29T20:00:00Z')

    def test_before_open(self):
        self.daily['timestamp'].pop()
        for values in quote(self.daily).values(): values.pop()
        self.assertEqual(select(self.daily, self.schedule, '2026-10-30T12:00:00Z').dates[-1], '2026-10-29')

    def test_after_close_but_before_delivery_buffer(self):
        self.assertEqual(select(self.daily, self.schedule, '2026-10-30T20:29:59Z').dates[-1], '2026-10-29')

    def test_at_and_after_buffer(self):
        for now in ('2026-10-30T20:30:00Z', '2026-10-30T23:00:00Z'):
            with self.subTest(now=now):
                self.assertEqual(select(self.daily, self.schedule, now).dates[-1], '2026-10-30')

    def test_local_midnight_daily_label_waits_for_close(self):
        self.daily['timestamp'][-1] = ts('2026-10-30T04:00:00Z')
        self.assertEqual(select(self.daily, self.schedule).dates[-1], '2026-10-29')
        self.assertEqual(select(self.daily, self.schedule, '2026-10-30T20:30:00Z').dates[-1], '2026-10-30')

    def test_uncompleted_null_ignored(self):
        quote(self.daily)['close'][-1] = None
        self.assertEqual(select(self.daily, self.schedule).dates[-1], '2026-10-29')

    def test_completed_historical_null_preserved_not_compacted(self):
        quote(self.daily)['close'][-2] = None
        # Current day complete, prior day unknown: price is dated/valid but 1D
        # and 1W are unavailable, not computed against two sessions ago.
        series = select(self.daily, self.schedule, '2026-10-30T21:00:00Z')
        self.assertEqual(len(series.closes), 8)
        self.assertIsNone(series.closes[-2])
        self.assertIsNone(m.move(series.closes)['d1'])
        self.assertIsNone(m.move(series.closes)['w1'])
        self.assertIsNone(m.move(series.closes)['spark'][-2])
        self.assertIsNone(m.macro_row('X', 'X', 'price', series.closes)['d1'])

    def test_missing_timestamp_session_fails(self):
        self.daily['timestamp'].pop(-2)
        for values in quote(self.daily).values(): values.pop(-2)
        with self.assertRaisesRegex(ValueError, 'no recent verified'): select(self.daily, self.schedule)

    def test_missing_older_timestamp_preserved_as_unknown_session(self):
        self.daily['timestamp'].pop(-3)
        for values in quote(self.daily).values(): values.pop(-3)
        series = select(self.daily, self.schedule)
        self.assertEqual(series.dates[-2], '2026-10-28')
        self.assertIsNone(series.closes[-2])
        self.assertIsNone(m.move(series.closes)['d1'])

    def test_missing_latest_completed_close_fails(self):
        quote(self.daily)['close'][-1] = None
        with self.assertRaisesRegex(ValueError, 'no recent verified'):
            select(self.daily, self.schedule, '2026-10-30T21:00:00Z')

    def test_missing_range_is_not_another_bars_range(self):
        quote(self.daily)['high'] = [102]
        quote(self.daily).pop('low')
        s = select(self.daily, self.schedule)
        self.assertIsNone(s.highs[-1]); self.assertIsNone(s.lows[-1])

    def test_invalid_close_fails(self):
        for bad in (float('nan'), float('inf'), 0, -1, '106', True):
            with self.subTest(bad=bad):
                daily = copy.deepcopy(self.daily); quote(daily)['close'][-2] = bad
                with self.assertRaises(ValueError): select(daily, self.schedule)

    def test_invalid_range_fails(self):
        quote(self.daily)['high'][-2] = float('nan')
        with self.assertRaisesRegex(ValueError, 'session range'): select(self.daily, self.schedule)

    def test_future_bar_fails(self):
        with self.assertRaisesRegex(ValueError, 'future daily bar'):
            select(self.daily, self.schedule, '2026-10-30T12:00:00Z')

    def test_all_null_explicit_future_session_placeholder_ignored(self):
        for values in quote(self.daily).values(): values[-1] = None
        self.assertEqual(select(self.daily, self.schedule, '2026-10-30T12:00:00Z').dates[-1], '2026-10-29')
        self.schedule['meta']['tradingPeriods'].pop()
        with self.assertRaisesRegex(ValueError, 'future daily bar'):
            select(self.daily, self.schedule, '2026-10-30T12:00:00Z')

    def test_alignment_fails(self):
        quote(self.daily)['close'].pop()
        with self.assertRaisesRegex(ValueError, 'unaligned'): select(self.daily, self.schedule)

    def test_duplicate_and_unsorted_timestamps_fail(self):
        for bad in (self.daily['timestamp'][-2], self.daily['timestamp'][0]-1):
            daily = copy.deepcopy(self.daily); daily['timestamp'][-1] = bad
            with self.assertRaisesRegex(ValueError, 'timestamps'): select(daily, self.schedule)

    def test_invalid_timestamp_fails(self):
        for bad in (None, 'date', float('nan'), True, 0):
            daily = copy.deepcopy(self.daily); daily['timestamp'][-1] = bad
            with self.assertRaises(ValueError): select(daily, self.schedule)

    def test_missing_metadata_fails(self):
        for key in ('tradingPeriods', 'exchangeTimezoneName', 'symbol'):
            schedule = copy.deepcopy(self.schedule); del schedule['meta'][key]
            with self.assertRaises(KeyError): select(self.daily, schedule)

    def test_symbol_and_timezone_mismatch_fail(self):
        for key, bad in (('symbol', 'OTHER'), ('exchangeTimezoneName', 'Europe/London')):
            schedule = copy.deepcopy(self.schedule); schedule['meta'][key] = bad
            with self.assertRaises(ValueError): select(self.daily, schedule)

    def test_unknown_zone_fails(self):
        self.daily['meta']['exchangeTimezoneName'] = 'Not/A_Zone'
        with self.assertRaises(KeyError): select(self.daily, self.schedule)

    def test_non_daily_fails(self):
        self.daily['meta']['dataGranularity'] = '1h'
        with self.assertRaisesRegex(ValueError, 'not daily'): select(self.daily, self.schedule)

    def test_pre_and_post_not_used(self):
        periods = self.schedule['meta']['tradingPeriods']
        self.schedule['meta']['tradingPeriods'] = {'regular': periods, 'pre': [[{'start': 1, 'end': 2}]], 'post': []}
        self.assertEqual(select(self.daily, self.schedule).dates[-1], '2026-10-29')

    def test_weekend_without_guessing_a_calendar(self):
        self.assertEqual(select(self.daily, self.schedule, '2026-11-01T12:00:00Z').dates[-1], '2026-10-30')

    def test_explicit_early_close(self):
        self.schedule['meta']['tradingPeriods'][-1][0]['end'] = ts('2026-10-30T17:00:00Z')
        self.assertEqual(select(self.daily, self.schedule, '2026-10-30T17:30:00Z').dates[-1], '2026-10-30')

    def test_dst_offsets_come_from_each_period(self):
        daily, schedule = fixture(['2026-03-05', '2026-03-06', '2026-03-09'])
        for i in (0, 1):
            daily['timestamp'][i] += 3600
            schedule['meta']['tradingPeriods'][i][0]['start'] += 3600
            schedule['meta']['tradingPeriods'][i][0]['end'] += 3600
        before = select(daily, schedule, '2026-03-09T19:59:00Z')
        self.assertEqual(before.provenance()['session_end_utc'], '2026-03-06T21:00:00Z')
        after = select(daily, schedule, '2026-03-09T20:30:00Z')
        self.assertEqual(after.provenance()['session_end_utc'], '2026-03-09T20:00:00Z')

    def test_overnight_session_after_utc_midnight_is_not_complete(self):
        daily, schedule = fixture(['2026-10-28', '2026-10-29', '2026-10-30'], zone='Europe/London', opening='22:00', closing='23:00')
        for p in schedule['meta']['tradingPeriods']: p[0]['end'] += 23*3600
        self.assertEqual(select(daily, schedule, '2026-10-31T01:00:00Z').dates[-1], '2026-10-29')
        self.assertEqual(select(daily, schedule, '2026-10-31T22:30:00Z').dates[-1], '2026-10-30')

    def test_ambiguous_midnight_between_overnight_sessions_fails(self):
        daily, schedule = fixture(['2026-10-28', '2026-10-29', '2026-10-30'], zone='Europe/London', opening='22:00', closing='23:00')
        for p in schedule['meta']['tradingPeriods']: p[0]['end'] += 21*3600
        daily['timestamp'][-1] = ts('2026-10-30T00:00:00Z')
        with self.assertRaisesRegex(ValueError, 'ambiguous daily bar'):
            select(daily, schedule, '2026-10-30T21:00:00Z')

    def test_invalid_cutoff_fails(self):
        with self.assertRaisesRegex(ValueError, 'invalid observation cutoff'):
            m.completed_series(self.daily, self.schedule, float('nan'))

    def test_fx_day_and_futures_day(self):
        for zone, opening, closing, now in [('Europe/London', '00:00', '23:59', '2026-10-30T21:30:00Z'),
                                            ('America/New_York', '04:00', '03:59', '2026-10-30T21:30:00Z')]:
            daily, schedule = fixture(zone=zone, opening=opening, closing=closing)
            if closing < opening:
                for p in schedule['meta']['tradingPeriods']: p[0]['end'] += 86400
            self.assertEqual(select(daily, schedule, now).dates[-1], '2026-10-29')

    def test_appended_twd_snapshot_keeps_friday_close_and_rejects_unverified_bars(self):
        daily, schedule = fixture(
            ['2026-12-17', '2026-12-18'], zone='Europe/London', opening='00:00', closing='23:59')
        last = schedule['meta']['tradingPeriods'][-1][0]
        snapshot = ts('2026-12-19T01:13:47Z')
        for item in (daily, schedule):
            item['meta'].update(symbol='TWD=X', instrumentType='CURRENCY',
                                regularMarketTime=snapshot, regularMarketPrice=33.071,
                                currentTradingPeriod={'regular': last})
        daily['timestamp'].append(snapshot)
        quote(daily)['open'] = [100, 101]
        for field in ('open', 'high', 'low', 'close'):
            quote(daily)[field].append(33.07099914550781)
        now = '2026-12-19T10:59:46Z'
        result = select(daily, schedule, now)
        self.assertEqual(result.closes, [100, 101])
        self.assertEqual(result.provenance()['source_date'], '2026-12-18')
        self.assertEqual(result.provenance()['session_end_utc'], '2026-12-18T23:59:00Z')

        for invalid in ('timestamp', 'price', 'ohlc', 'different_symbol', 'period'):
            with self.subTest(invalid=invalid):
                bars, sessions = copy.deepcopy((daily, schedule))
                if invalid == 'timestamp':
                    sessions['meta']['regularMarketTime'] -= 1
                elif invalid == 'price':
                    sessions['meta']['regularMarketPrice'] += 1
                elif invalid == 'ohlc':
                    quote(bars)['high'][-1] = 34
                elif invalid == 'different_symbol':
                    bars['meta']['symbol'] = sessions['meta']['symbol'] = 'OTHER=X'
                else:
                    sessions['meta']['currentTradingPeriod']['regular'] = {'start': 1, 'end': 2}
                with self.assertRaisesRegex(ValueError, 'coverage'):
                    select(bars, sessions, now)

        quote(daily)['close'][-2] = None
        with self.assertRaisesRegex(ValueError, 'no recent verified'):
            select(daily, schedule, now)

    def test_unknown_recent_bar_fails(self):
        self.schedule['meta']['tradingPeriods'].pop(-2)
        with self.assertRaisesRegex(ValueError, 'coverage'): select(self.daily, self.schedule)

    def test_overlapping_or_invalid_period_fails(self):
        for end in (0, float('nan'), self.schedule['meta']['tradingPeriods'][-1][0]['end']+86400):
            schedule = copy.deepcopy(self.schedule); schedule['meta']['tradingPeriods'][-2][0]['end'] = end
            with self.assertRaises(ValueError): select(self.daily, schedule)

    def test_old_history_retained_but_never_as_latest_price(self):
        self.schedule['meta']['tradingPeriods'] = self.schedule['meta']['tradingPeriods'][-3:]
        s = select(self.daily, self.schedule)
        self.assertEqual(s.closes[0], 100)
        self.daily['timestamp'] = self.daily['timestamp'][:4]
        for key in quote(self.daily): quote(self.daily)[key] = quote(self.daily)[key][:4]
        with self.assertRaisesRegex(ValueError, 'no recent'): select(self.daily, self.schedule)

    def test_null_no_session_placeholder_excluded_by_provider_evidence(self):
        self.schedule['meta']['tradingPeriods'].pop(2)
        for key in quote(self.daily): quote(self.daily)[key][2] = None
        result = select(self.daily, self.schedule)
        self.assertNotIn('2026-10-23', result.dates)
        self.assertEqual(len(result.closes), 6)

    def test_partial_no_session_placeholder_fails(self):
        self.schedule['meta']['tradingPeriods'].pop(2)
        quote(self.daily)['close'][2] = None
        with self.assertRaisesRegex(ValueError, 'coverage'): select(self.daily, self.schedule)

    def test_nullable_metric_windows(self):
        closes = list(range(1, 261))
        closes[-10] = None
        self.assertIsNotNone(m.move(closes)['w1'])
        averages = m.moving_averages(closes)
        for key in ('ma20', 'ma60', 'ma120', 'ma240'):
            self.assertIsNone(averages[key], key)
            self.assertEqual(averages[f'{key}_text'], '—')
            self.assertIsNone(averages[f'{key}_gap'])
            self.assertEqual(averages[f'{key}_gap_text'], '—')
        self.assertIsNone(m.drawdown_52w(closes))
        closes[-10] = 251
        self.assertIsNotNone(m.drawdown_52w(closes))
        self.assertIsNone(m.drawdown_52w(closes[:100]))

    def test_window_hole_prevents_week_return_despite_valid_endpoints(self):
        closes = [100, 101, None, 103, 104, 105]
        self.assertIsNotNone(m.move(closes)['d1'])
        self.assertIsNone(m.move(closes)['w1'])
        for kind in ('price', 'yield', 'points'):
            self.assertIsNone(m.macro_row('X', 'X', kind, closes)['w1'])


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root/'assets').mkdir()
        self.path = self.root/'assets/market_brief.json'
        self.path.write_text('previous dated brief\n')
        self.daily, self.schedule = fixture()
        self.series = select(self.daily, self.schedule)
        spec = dict(m.BASKETS[0], members=[('US', 'US member'), ('KR', 'Korean member')])
        self.stack = contextlib.ExitStack()
        self.stack.enter_context(mock.patch.object(m, 'INDICES', [('INDEX', 'Test', 'IDX')]))
        self.stack.enter_context(mock.patch.object(m, 'MACRO', [('MACRO', 'Macro', 'FX', 'price')]))
        self.stack.enter_context(mock.patch.object(m, 'BASKETS', [spec]))
        self.stack.enter_context(contextlib.redirect_stdout(io.StringIO()))
        self.stack.enter_context(contextlib.redirect_stderr(io.StringIO()))

    def tearDown(self):
        self.stack.close(); self.temp.cleanup()

    def run_main(self, fetch):
        with mock.patch.object(m, 'fetch_series', side_effect=fetch):
            return m.main(str(self.root), ts('2026-10-30T21:00:00Z'))

    def test_status_failure_then_recovery(self):
        status = self.path.with_name("market_brief_status.json")
        with mock.patch.object(m.time, "time", return_value=ts("2026-12-23T01:39:27Z")):
            self.assertEqual(self.run_main(lambda *a, **kw: None), 1)
        self.assertEqual(json.loads(status.read_text()), {
            "state": "retained", "checked_utc": "2026-12-23T01:39:27Z"})
        self.assertEqual(self.path.read_bytes(), b"previous dated brief\n")
        self.assertEqual(self.run_main(lambda *a, **kw: self.series), 0)
        self.assertEqual(json.loads(status.read_text())["state"], "verified")
        self.assertIn("indices", json.loads(self.path.read_text()))

    def test_workflow_marker_only_on_handled_rejection(self):
        output = self.root / "outputs"
        with mock.patch.dict(m.os.environ, {"GITHUB_OUTPUT": str(output)}):
            with mock.patch.object(m, "main", side_effect=OSError("write failed")):
                with self.assertRaises(OSError):
                    m.cli()
            with mock.patch.object(m, "main", return_value=0):
                self.assertEqual(m.cli(), 0)
            self.assertFalse(output.exists())
            with mock.patch.object(m, "main", return_value=1):
                self.assertEqual(m.cli(), 1)
            self.assertEqual(output.read_text(), "retained=true\n")

    def test_close_diagnostics_distinguish_holes(self):
        for reason in ("missing_daily_bar", "null_close", "no_completed_session", "insufficient_history"):
            daily, schedule = fixture()
            if reason == "missing_daily_bar":
                daily["timestamp"].pop(-2)
                for values in quote(daily).values():
                    values.pop(-2)
            elif reason == "null_close":
                quote(daily)["close"][-2] = None
            elif reason == "no_completed_session":
                schedule["meta"]["tradingPeriods"] = schedule["meta"]["tradingPeriods"][-1:]
            else:
                daily, schedule = fixture(["2026-10-29", "2026-10-30"])
            with self.subTest(reason=reason), self.assertRaises(m.CloseVerificationError) as exc:
                select(daily, schedule)
            details = exc.exception.details
            self.assertEqual(details["reason"], reason)
            self.assertEqual(details["last_daily_date"], "2026-10-30")
            if reason in ("missing_daily_bar", "null_close"):
                self.assertEqual(details["last_valid_date"], "2026-10-28")
                self.assertEqual(details["expected_end_utc"], "2026-10-29T20:00:00Z")

    def test_structured_retry_log_and_recovery(self):
        def payload(data):
            return io.BytesIO(json.dumps({"chart": {"result": [data]}}).encode())

        bad = copy.deepcopy(self.daily)
        quote(bad)["close"][-2] = None
        attempts = [OSError("private response"), payload(bad), payload(self.schedule),
                    payload(self.daily), payload(self.schedule)]
        log = io.StringIO()
        with mock.patch.object(m.urllib.request, "urlopen", side_effect=attempts), \
                mock.patch.object(m.time, "sleep"), contextlib.redirect_stderr(log):
            self.assertIsNotNone(m.fetch_series("TEST", now=ts("2026-10-30T14:00:00Z")))
        self.assertNotIn("private response", log.getvalue())
        rows = [json.loads(line) for line in log.getvalue().splitlines()]
        self.assertEqual([r["attempt"] for r in rows], [1, 2, 3])
        self.assertEqual(rows[0]["stage"], "daily")
        self.assertEqual(rows[1]["reason"], "null_close")
        self.assertEqual(rows[1]["symbol"], "TEST")
        self.assertEqual(rows[1]["cutoff_utc"], "2026-10-30T14:00:00Z")
        self.assertEqual(rows[1]["exchange_timezone"], "America/New_York")
        self.assertEqual(rows[2]["outcome"], "recovered")

    def test_one_failure_preserves_old_bytes(self):
        self.assertEqual(self.run_main(lambda symbol, **_: None if symbol == 'KR' else self.series), 1)
        self.assertEqual(self.path.read_text(), 'previous dated brief\n')
        self.assertFalse(Path(str(self.path)+'.tmp').exists())

    def test_all_unavailable_preserves_old_bytes(self):
        self.assertEqual(self.run_main(lambda *a, **kw: None), 1)
        self.assertEqual(self.path.read_text(), 'previous dated brief\n')

    def test_basket_common_date_and_filtered_provenance(self):
        later = select(self.daily, self.schedule, '2026-10-30T21:00:00Z')
        self.assertEqual(self.run_main(lambda symbol, **_: later if symbol == 'KR' else self.series), 0)
        data = json.loads(self.path.read_text())
        basket = data['baskets'][0]
        self.assertEqual(basket['source_date'], '2026-10-29')
        self.assertEqual(basket['d1_start_date'], '2026-10-28')
        self.assertEqual(basket['w1_start_date'], '2026-10-22')
        self.assertEqual({mm['source_date'] for mm in basket['members']}, {'2026-10-29'})
        self.assertEqual(basket['d1'], .95)
        self.assertEqual(data['source_date_max'], '2026-10-29')
        self.assertEqual(data['indices'][0]['spark'][-1], 106)
        self.assertEqual(data['indices'][0]['day_high'], 108)
        self.assertEqual(data['macro'][0]['value'], '106.00')
        self.assertTrue(any('歷史' in w for w in data['summary']['warnings']))

    def test_nullable_basket_metrics_do_not_drop_members_or_reweight(self):
        with_hole = copy.deepcopy(self.series)
        with_hole.closes[-2] = None
        self.assertEqual(self.run_main(lambda symbol, **_: with_hole if symbol == 'KR' else self.series), 0)
        data = json.loads(self.path.read_text()); b = data['baskets'][0]
        self.assertEqual(b['count'], 2)
        self.assertEqual(b['return_covered'], 1)
        self.assertIsNone(b['d1']); self.assertIsNone(b['w1'])
        self.assertEqual((b['d1_text'], b['w1_text']), ('—', '—'))
        self.assertEqual(b['dd52_covered'], 0)
        self.assertEqual(data['fcn']['tracked'], 2)
        self.assertEqual(data['fcn']['assessed'], 0)

    def test_indices_and_basket_returns_use_unrounded_closes(self):
        self.series.closes[-2:] = [100.0, 113.9499]
        self.assertEqual(self.run_main(lambda *a, **kw: self.series), 0)
        data = json.loads(self.path.read_text())
        basket = data['baskets'][0]
        for row in [data['indices'][0], basket, *basket['members']]:
            self.assertEqual(row['d1'], 13.95)
            self.assertEqual(row['d1_text'], '+13.9%')
        self.assertIn('+13.9%', data['summary']['facts'][-1])

    def test_fcn_whole_percent_uses_the_original_drawdown(self):
        start = datetime(2026, 1, 1, tzinfo=timezone.utc)
        days = [start + timedelta(days=i) for i in range(252)]
        dates = [day.date().isoformat() for day in days]
        times = [day.timestamp() for day in days]
        closes = [100.0] * 251 + [52.5001]
        series = m.Series(closes, dates, times, closes, closes, dict(zip(dates, times)), 'UTC')
        self.assertEqual(self.run_main(lambda *a, **kw: series), 0)
        data = json.loads(self.path.read_text())
        member = data['baskets'][0]['members'][0]
        stressed = data['fcn']['stressed'][0]
        self.assertEqual((member['dd52'], member['dd52_text']), (-47.5, '-47.5%'))
        self.assertEqual((stressed['dd52'], stressed['dd52_text']), (-47.5, '-47%'))

    def test_atomic_replace_failure_preserves_old_bytes(self):
        with mock.patch.object(m.os, 'replace', side_effect=OSError('injected')):
            with self.assertRaises(OSError): self.run_main(lambda *a, **kw: self.series)
        self.assertEqual(self.path.read_text(), 'previous dated brief\n')
        self.assertFalse(Path(str(self.path)+'.tmp').exists())

    def test_fetch_uses_fixed_clock_and_both_payloads(self):
        payloads = [io.BytesIO(json.dumps({'chart': {'result': [r]}}).encode()) for r in (self.daily, self.schedule)]
        with mock.patch.object(m.urllib.request, 'urlopen', side_effect=payloads) as fetch:
            result = m.fetch_series('TEST', retries=1, now=ts('2026-10-30T14:00:00Z'))
        self.assertEqual(result.dates[-1], '2026-10-29')
        self.assertIn('range=1mo&interval=1h', fetch.call_args_list[1].args[0].full_url)

    def test_fetch_wrong_symbol_fails_closed(self):
        payloads = [io.BytesIO(json.dumps({'chart': {'result': [r]}}).encode()) for r in (self.daily, self.schedule)]
        with mock.patch.object(m.urllib.request, 'urlopen', side_effect=payloads):
            self.assertIsNone(m.fetch_series('OTHER', retries=1, now=ts('2026-10-30T14:00:00Z')))

    def test_retry_exhaustion_returns_failure(self):
        with mock.patch.object(m.urllib.request, 'urlopen', side_effect=OSError('offline')), mock.patch.object(m.time, 'sleep'):
            self.assertIsNone(m.fetch_series('TEST', retries=2))


class NarrativeTests(unittest.TestCase):
    def baskets(self):
        return [dict(key=key, zh_short=name, source_date='2026-10-29', d1_start_date='2026-10-28',
                     **m.percent_fields('d1', value))
                for key, name, value in [('ai_infra', 'AI', 2), ('semis_hbm', 'Semis', 1)]]

    def test_matching_basket_intervals_can_compare(self):
        result = m.build_summary([], self.baskets(), [])
        self.assertIsNotNone(result['lens'])
        self.assertTrue(any('漲幅最大' in f for f in result['facts']))

    def test_different_end_or_start_dates_cannot_compare(self):
        for key in ('source_date', 'd1_start_date'):
            baskets = self.baskets(); baskets[1][key] = '2026-10-27'
            result = m.build_summary([], baskets, [])
            self.assertIsNone(result['lens'])
            self.assertTrue(any('不直接比較' in f for f in result['facts']))
            self.assertFalse(any('漲幅最大' in f for f in result['facts']))

    def test_unknown_basket_does_not_become_all_baskets_claim(self):
        baskets = self.baskets() + [dict(key='unknown', zh_short='Unknown', d1=None)]
        result = m.build_summary([], baskets, [])
        self.assertTrue(any('可計算日變動的研究籃子全數收高' in f for f in result['facts']))
        self.assertFalse(any(f.startswith('研究籃子全數') for f in result['facts']))

    def test_unknown_asia_and_ma_coverage_are_explicit(self):
        indices = [dict(code='TAIEX', name='Taiwan', ma20_gap=-1, last=100, **m.percent_fields('d1', -1)),
                   dict(code='N225', name='Japan', ma20_gap=-1, last=100, **m.percent_fields('d1', -1)),
                   dict(code='KS11', name='Korea', d1=None, ma20_gap=None, last=100)]
        result = m.build_summary(indices, [], [])
        self.assertTrue(any('可計算日變動的亞洲市場全面收低' in f for f in result['facts']))
        self.assertTrue(any('有完整月線資料的 2 個指數' in f for f in result['facts']))


class DisplayTests(unittest.TestCase):
    def test_percentages_round_original_values_once(self):
        for value, expected in [(13.9501, '+14.0%'), (13.9449, '+13.9%'), (13.9499, '+13.9%'),
                                (-48.1499, '-48.1%'), (-48.15, '-48.2%'), (-48.1501, '-48.2%'),
                                (0.45, '+0.5%'), (0.05, '+0.1%'), (-0.05, '-0.1%')]:
            with self.subTest(value=value):
                self.assertEqual(m.percent_text(value), expected)

    def test_flat_and_missing_use_neutral_color_and_distinct_prose(self):
        for value, expected, prose in [(-0.04, '0.0%', '持平'), (0.04, '0.0%', '持平'),
                                       (-0.0499, '0.0%', '持平'), (0.0499, '0.0%', '持平'),
                                       (None, '—', '資料未取得')]:
            with self.subTest(value=value):
                fields = m.percent_fields('d1', value)
                self.assertEqual(fields['d1_text'], expected)
                self.assertEqual(fields['d1_sign'], 0)  # Template's mb-flat class
                self.assertEqual(m.describe(fields['d1_text']), prose)
        macro = m.macro_row('FX', 'FX', 'price', [100, 99.96])
        self.assertEqual((macro['d1'], macro['sign']), ('0.0%', 0))

    def test_summary_uses_the_display_string_for_each_index(self):
        date = dict(source_date='2026-10-29', d1_start_date='2026-10-28', last=100)
        sox = dict(code='SOX', **date, **m.percent_fields('d1', 13.9501))
        nasdaq = dict(code='IXIC', **date, **m.percent_fields('d1', -48.15))
        facts = m.build_summary([sox, nasdaq], [], [])['facts'][0]
        self.assertIn(f"上漲 {sox['d1_text']}", facts)
        self.assertIn(f"下跌 {nasdaq['d1_text']}", facts)

    def test_integer_levels_have_separators_and_round_once(self):
        self.assertEqual(m.integer_text(24311.5), '24,312')
        self.assertEqual(m.integer_text(24311.4999), '24,311')
        self.assertEqual(m.integer_text(None), '—')
        self.assertEqual(m.move([24000, 24311.4999])['last_text'], '24,311')
        self.assertEqual(m.moving_averages([24311.4999] * 20)['ma20_text'], '24,311')

    def test_indicator_bar_labels_and_heights_are_strings(self):
        series = [{'value': 100}, {'value': 101.25}, {'value': 102.5}]
        format_indicator_series(series)
        self.assertEqual([point['value_text'] for point in series], ['100', '101.25', '102.5'])
        self.assertEqual([point['height_text'] for point in series], ['12%', '50%', '88%'])
        single = [{'value': 1.0}]
        format_indicator_series(single)
        self.assertEqual((single[0]['value_text'], single[0]['height_text']), ('1', '12%'))


if __name__ == '__main__':
    unittest.main(verbosity=2)
