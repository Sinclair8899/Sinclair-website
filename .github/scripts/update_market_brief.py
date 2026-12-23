#!/usr/bin/env python3
"""Build the daily Research x Markets brief.

Pulls end-of-day index levels and research-basket constituents from Yahoo
Finance, computes 1D/1W moves, and writes two files:

  assets/market_brief.json  -> last complete brief
  assets/market_brief_status.json -> outcome of the latest check

Note: this lives in assets/, not data/, because the repo's daily_crawl workflow
writes a Markdown file into data/ which makes Hugo's data loader fail outright.

Design rules that matter here:
  * End-of-day only. This is an observation page, not a live ticker.
  * Intraday high/low is used only to describe the completed session
    ("盤中一度跌破年線,收盤收復") -- never to publish a mid-session state,
    which could be falsified by the close.
  * The generated prose states what moved. It never invents causation --
    interpretation is bounded to phrasing templates tied to published theses.
  * Missing/ambiguous data fails the whole generation, leaving the previous
    dated brief intact. Never publish a newly dated partial basket.
"""
from __future__ import annotations

import json
import math
import os
import sys
import time
import urllib.parse
import urllib.request
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from decimal import ROUND_HALF_UP, Decimal
from zoneinfo import ZoneInfo

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Sinclair-website-brief/1.0"
# range=2y because the 240-session 年線 needs ~1 year of sessions plus buffer.
CHART = "https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=2y&interval=1d"
# Yahoo exposes per-date regular tradingPeriods in intraday chart metadata.
# Daily metadata only has currentTradingPeriod: applying today's hours to an
# older date guesses holidays/DST/early closes. Fetch actual recent periods.
PERIODS = "https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=1mo&interval=1h&includePrePost=true"
# A delivery buffer, not a guarantee of official settlement or no later revision.
CLOSE_DELAY = 30 * 60


def iso_utc(timestamp):
    return datetime.fromtimestamp(timestamp, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


@dataclass
class Series:
    closes: list
    dates: list
    timestamps: list
    highs: list
    lows: list
    ends: dict
    exchange_timezone: str

    def through(self, date):
        n = sum(d <= date for d in self.dates)
        return replace(self, closes=self.closes[:n], dates=self.dates[:n],
                       timestamps=self.timestamps[:n], highs=self.highs[:n], lows=self.lows[:n])

    def provenance(self):
        return {"source_date": self.dates[-1],
                "d1_start_date": self.dates[-2],
                "w1_start_date": self.dates[-6] if len(self.dates) >= 6 else None,
                "source_timestamp_utc": iso_utc(self.timestamps[-1]),
                "session_end_utc": iso_utc(self.ends[self.dates[-1]]),
                "exchange_timezone": self.exchange_timezone}


def finite_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def is_appended_twd_quote(daily_meta, schedule_meta, quote, index, stamp, last_period):
    """Recognize Yahoo's trailing USD/TWD snapshot outside the final listed session."""
    if daily_meta["symbol"] != "TWD=X" or index != len(quote["close"]) - 1:
        return False
    for meta in (daily_meta, schedule_meta):
        regular = (meta.get("currentTradingPeriod") or {}).get("regular") or {}
        if (meta.get("instrumentType") != "CURRENCY"
                or meta.get("regularMarketTime") != stamp
                or (regular.get("start"), regular.get("end")) != last_period[:2]):
            return False
    price = daily_meta.get("regularMarketPrice")
    schedule_price = schedule_meta.get("regularMarketPrice")
    if not all(finite_number(p) and p > 0 for p in (price, schedule_price)):
        return False
    if not math.isclose(schedule_price, price, rel_tol=1e-7):
        return False
    for field in ("open", "high", "low", "close"):
        values = quote.get(field) or []
        if index >= len(values) or not finite_number(values[index]) or not math.isclose(
                values[index], price, rel_tol=1e-7):
            return False
    return True


class CloseVerificationError(ValueError):
    """Structured evidence for the run log only, never the public status."""
    def __init__(self, reason, **details):
        super().__init__(f"no recent verified completed close: {reason}")
        self.details = dict(reason=reason, **details)


def completed_series(daily, schedule, now):
    """Filter aligned daily bars against Yahoo's per-date regular sessions.

    Recent bars need an unambiguous provider period whose end + delivery buffer
    has passed. No timezone-offset/calendar extrapolation. Older daily history
    preceding the schedule is retained for MAs, but cannot be the newest price:
    that price MUST have a verified period. Unknown coverage fails closed.
    """
    if not finite_number(now):
        raise ValueError("invalid observation cutoff")
    meta = daily["meta"]
    timezone_name = meta["exchangeTimezoneName"]
    tz = ZoneInfo(timezone_name)
    if schedule["meta"]["symbol"] != meta["symbol"]:
        raise ValueError("inconsistent symbols")
    if schedule["meta"]["exchangeTimezoneName"] != timezone_name:
        raise ValueError("inconsistent exchange timezones")
    if meta.get("dataGranularity") != "1d":
        raise ValueError("not daily data")
    groups = schedule["meta"]["tradingPeriods"]
    if isinstance(groups, dict):
        groups = groups["regular"]  # Never use pre/post hours as the daily close.
    periods = []
    for group in groups:
        for period in group:
            start, end = period["start"], period["end"]
            if not all(finite_number(x) for x in (start, end)) or not 0 < end - start <= 26 * 3600:
                raise ValueError("invalid trading period")
            date = datetime.fromtimestamp(start, tz).date().isoformat()
            periods.append((start, end, date))
    periods = sorted(set(periods))
    if not periods or periods[0][0] > now:
        raise ValueError("no elapsed trading-period coverage")
    if any(a[1] > b[0] for a, b in zip(periods, periods[1:])):
        raise ValueError("overlapping trading periods")
    if len({p[2] for p in periods}) != len(periods):
        raise ValueError("ambiguous trading dates")

    timestamps = daily["timestamp"]
    quote = daily["indicators"]["quote"][0]
    closes = quote["close"]
    if len(timestamps) != len(closes) or not timestamps:
        raise ValueError("unaligned daily arrays")
    if any(not finite_number(t) or t <= 0 for t in timestamps) or any(
            a >= b for a, b in zip(timestamps, timestamps[1:])):
        raise ValueError("invalid or unordered timestamps")
    selected = []
    ends = {}
    for i, (stamp, close) in enumerate(zip(timestamps, closes)):
        local = datetime.fromtimestamp(stamp, tz)
        date = local.date().isoformat()
        matches = [p for p in periods if p[0] <= stamp < p[1]]
        # Some daily feeds label a bar at local midnight instead of the open.
        if local.hour == local.minute == local.second == 0:
            matches = list(set(matches + [p for p in periods if p[2] == date and stamp <= p[0]]))
        if len(matches) > 1:
            raise ValueError("ambiguous daily bar")
        if stamp > now:
            if (matches and matches[0][0] > now and close is None and all(
                    i >= len(quote.get(k) or []) or (quote.get(k) or [])[i] is None
                    for k in ("open", "high", "low", "volume"))):
                continue  # Explicit upcoming-session placeholder, not a price.
            raise ValueError("future daily bar")
        if matches:
            start, end, date = matches[0]
            if now < end + CLOSE_DELAY:
                continue
            ends[date] = end
        elif not (stamp < periods[0][0] and date < periods[0][2]):
            # A wholly empty placeholder on a date with NO provider session
            # is not an observed trading day. Never invent weekend calendars.
            if close is None and all(
                    i >= len(quote.get(k) or []) or (quote.get(k) or [])[i] is None
                    for k in ("open", "high", "low", "volume")):
                continue
            if (date > periods[-1][2] and now >= periods[-1][1] + CLOSE_DELAY
                    and is_appended_twd_quote(meta, schedule["meta"], quote, i, stamp, periods[-1])):
                continue
            raise ValueError("daily bar outside verified session coverage")
        # Preserve holes in aligned history: metrics crossing a missing close
        # become unavailable, never a compacted multi-session "1D" return.
        if close is not None and (not finite_number(close) or close <= 0):
            raise ValueError("invalid completed close")
        ranges = []
        for key in ("high", "low"):
            values = quote.get(key) or []
            value = values[i] if i < len(values) else None
            if value is not None and not finite_number(value):
                raise ValueError("invalid session range")
            ranges.append(value)
        selected.append((date, stamp, close, *ranges))
    # A missing historical timestamp is also a hole. Insert an unavailable
    # observation only where the provider explicitly lists a completed period;
    # never fabricate rows for ordinary calendar gaps/holidays.
    present = {row[0] for row in selected}
    expected = [p for p in periods if p[1] + CLOSE_DELAY <= now]
    for start, end, date in expected:
        ends[date] = end
        if date not in present:
            selected.append((date, start, None, None, None))
    selected.sort(key=lambda row: row[0])
    # Keep the original four rejection conditions. A missing expected bar
    # was padded with None above, so use present to distinguish it from null.
    if (len(selected) < 2 or not expected or selected[-1][0] != expected[-1][2]
            or selected[-1][2] is None):
        if not expected:
            reason = "no_completed_session"
        elif selected and selected[-1][0] != expected[-1][2]:
            reason = "date_mismatch"
        elif expected[-1][2] not in present:
            reason = "missing_daily_bar"
        elif selected and selected[-1][2] is None:
            reason = "null_close"
        else:
            reason = "insufficient_history"
        raise CloseVerificationError(
            reason, exchange_timezone=timezone_name,
            expected_date=expected[-1][2] if expected else None,
            expected_end_utc=iso_utc(expected[-1][1]) if expected else None,
            latest_session_end_utc=iso_utc(periods[-1][1]),
            last_daily_date=datetime.fromtimestamp(timestamps[-1], tz).date().isoformat(),
            last_matched_date=max(present, default=None),
            last_valid_date=next((row[0] for row in reversed(selected) if row[2] is not None), None),
            selected_count=len(selected), buffer_seconds=CLOSE_DELAY)
    dates = [x[0] for x in selected]
    if any(a >= b for a, b in zip(dates, dates[1:])):
        raise ValueError("duplicate or unordered daily dates")
    return Series([x[2] for x in selected], dates, [x[1] for x in selected],
                  [x[3] for x in selected], [x[4] for x in selected], ends, timezone_name)


# Macro pricing variables: facts-only rows, no generated interpretation.
# `kind` picks the display unit -- yields move in basis points, VIX in points,
# the rest in percent -- so the page never shows a meaningless "%" on a yield.
MACRO = [
    ("^TNX", "美債 10 年殖利率", "US10Y", "yield"),
    ("DX-Y.NYB", "美元指數", "DXY", "price"),
    ("TWD=X", "美元兌台幣", "USDTWD", "price"),
    ("GC=F", "黃金期貨", "GOLD", "price"),
    ("^VIX", "VIX 波動率", "VIX", "points"),
]

INDICES = [
    ("^SOX", "費城半導體", "SOX"),
    ("^IXIC", "Nasdaq", "IXIC"),
    ("^GSPC", "S&P 500", "SPX"),
    ("^DJI", "道瓊工業", "DJIA"),
    ("^TWII", "台灣加權", "TAIEX"),
    ("^N225", "日經 225", "N225"),
    ("^KS11", "KOSPI", "KS11"),
    ("^STOXX", "STOXX 600", "SXXP"),
]

# Research baskets mirror the author's published research areas. Each basket
# links back to the thesis that argues why these constraints matter, and each
# member carries a label so the published constituent list reads as a
# methodology statement rather than a wall of tickers.
BASKETS = [
    {
        "key": "ai_infra",
        "name": "AI Infrastructure",
        "zh_short": "AI 基礎設施",
        "zh": "算力・電力・互連",
        "note": "涵蓋加速器、網通互連,以及供電與散熱——即論述中「較難壓縮」的那幾層。",
        "members": [
            ("NVDA", "NVIDIA · 加速器"),
            ("AVGO", "Broadcom · 客製晶片與互連"),
            ("ANET", "Arista · 資料中心網通"),
            ("VRT", "Vertiv · 供電與散熱"),
            ("ETN", "Eaton · 電力設備"),
            ("SMCI", "Supermicro · 伺服器整合"),
        ],
        "thesis": "Everyone Is Counting Tokens. Watch the Bandwidth That Gets Paid.",
        "thesis_url": "/blog/",
    },
    {
        "key": "semis_hbm",
        "name": "Semiconductors / HBM",
        "zh_short": "半導體/HBM",
        "zh": "半導體・記憶體・先進封裝",
        "note": "涵蓋晶圓代工、設備與記憶體——記憶體約束是否鬆動,主要看這一籃。",
        "members": [
            ("TSM", "台積電 · 晶圓代工與先進封裝"),
            ("ASML", "ASML · 微影設備"),
            ("AMAT", "Applied Materials · 製程設備"),
            ("LRCX", "Lam Research · 蝕刻與沉積"),
            ("KLAC", "KLA · 製程檢測"),
            ("MU", "Micron · HBM 與記憶體"),
            ("000660.KS", "SK hynix · HBM"),
        ],
        "thesis": "After Memory: Where Physical AI's Next \"No\" Will Form",
        "thesis_url": "/blog/",
    },
    {
        "key": "robotics",
        "name": "Robotics & Autonomy",
        "zh_short": "機器人與自主",
        "zh": "機器人・自駕・無人機",
        "note": "涵蓋工業機器人、致動與自主系統——實體 AI 的執行端。",
        "members": [
            ("ABBNY", "ABB · 工業機器人"),
            ("FANUY", "FANUC · 工業機器人與控制"),
            ("TSLA", "Tesla · 自駕與人形機器人"),
            ("MBLY", "Mobileye · 自駕感知"),
            ("AVAV", "AeroVironment · 無人機"),
            ("OSIS", "OSI Systems · 感測與檢測"),
        ],
        "thesis": "After Memory: Where Physical AI's Next \"No\" Will Form",
        "thesis_url": "/blog/",
    },
    {
        "key": "bio_ai",
        "name": "Biotech × AI",
        "zh_short": "生技×AI",
        "zh": "生技×AI・結構預測生態",
        "note": "涵蓋 AI 驅動藥物發現與其上游工具——AlphaFold 之後的價值落點在哪。",
        "members": [
            ("RXRX", "Recursion · AI 藥物發現"),
            ("SDGR", "Schrödinger · 計算化學平台"),
            ("CRSP", "CRISPR Therapeutics · 基因編輯"),
            ("ILMN", "Illumina · 定序"),
            ("TMO", "Thermo Fisher · 生命科學工具"),
        ],
        "thesis": "From Structure to Behaviour: Why Protein AI Is Entering the Decisive Phase",
        "thesis_url": "/blog/",
    },
]


def fetch_series(symbol: str, retries: int = 3, *, now=None):
    """Fetch daily prices plus provider schedules; return verified Series or None."""
    if now is None:
        now = time.time()
    sym = urllib.parse.quote(symbol, safe="")
    for attempt in range(retries):
        record = dict(symbol=symbol, attempt=attempt + 1, max_attempts=retries,
                      cutoff_utc=iso_utc(now), attempt_utc=iso_utc(time.time()))
        try:
            results = []
            for url in (CHART.format(sym=sym), PERIODS.format(sym=sym)):
                record["stage"] = "schedule" if results else "daily"
                req = urllib.request.Request(url, headers={"User-Agent": UA})
                with urllib.request.urlopen(req, timeout=15) as resp:
                    results.append(json.load(resp)["chart"]["result"][0])
            record["stage"] = "validation"
            if any(result["meta"]["symbol"] != symbol for result in results):
                raise ValueError("unexpected provider symbol")
            series = completed_series(*results, now)
            if attempt:
                print(json.dumps(dict(record, outcome="recovered", source_date=series.dates[-1])), file=sys.stderr)
            return series
        except Exception as exc:
            # Do not log response bodies, request URLs or raw network errors.
            record.update(outcome="failed", error_type=type(exc).__name__)
            if isinstance(exc, CloseVerificationError):
                record.update(exc.details)
            elif record["stage"] == "validation" and type(exc) is ValueError:
                record["reason"] = str(exc)[:100]
            elif hasattr(exc, "code"):
                record["http_status"] = exc.code
            print(json.dumps(record), file=sys.stderr)
            if attempt == retries - 1:
                return None
            time.sleep(1.5 * (attempt + 1))
    return None


def pct(new: float, old: float):
    return None if not old else (new - old) / old * 100.0


def percent_text(value, *, places=1):
    """Round the original value once. At one decimal, |value| < 0.05 is flat."""
    if value is None:
        return "—"
    step = Decimal(1).scaleb(-places)
    rounded = Decimal(str(value)).quantize(step, rounding=ROUND_HALF_UP)
    return f"{rounded:+f}%" if rounded else f"{abs(rounded):f}%"


def percent_sign(text):
    return 1 if text.startswith("+") else -1 if text.startswith("-") else 0


def percent_fields(key, value):
    text = percent_text(value)
    return {key: None if value is None else round(value, 2),
            f"{key}_text": text, f"{key}_sign": percent_sign(text)}


def integer_text(value):
    if value is None:
        return "—"
    return f"{Decimal(str(value)).quantize(Decimal(1), rounding=ROUND_HALF_UP):,f}"


def returns(closes):
    last = closes[-1]
    d1 = pct(last, closes[-2]) if len(closes) >= 2 and closes[-2] is not None else None
    w1 = pct(last, closes[-6]) if len(closes) >= 6 and all(c is not None for c in closes[-6:]) else None
    return d1, w1


def move(closes):
    """1-day and 1-week (5 sessions) percentage moves plus a sparkline series."""
    last = closes[-1]
    d1, w1 = returns(closes)
    return {
        "last": round(last, 2),
        "last_text": integer_text(last),
        **percent_fields("d1", d1),
        **percent_fields("w1", w1),
        "spark": [None if c is None else round(c, 4) for c in closes[-15:]],
    }


def moving_average(closes, window):
    recent = closes[-window:]
    if len(recent) < window or any(c is None for c in recent):
        return None, None
    avg = sum(recent) / window
    return avg, pct(closes[-1], avg)


def moving_averages(closes):
    """Position relative to the 20-, 60-, 120- and 240-session averages.

    Taiwanese and regional investors read indices against 月線 (20-session),
    季線 (60-session), 半年線 (120-session) and 年線 (240-session), so the
    level alone is less informative than whether the index sits above or
    below those lines.
    """
    out = {}
    for label, window in (("ma20", 20), ("ma60", 60), ("ma120", 120), ("ma240", 240)):
        avg, gap = moving_average(closes, window)
        out[label] = None if avg is None else round(avg, 2)
        out[label + "_text"] = integer_text(avg)
        out.update(percent_fields(label + "_gap", gap))
    return out


def drawdown_52w(closes):
    """Drawdown from the 52-week (252-session) closing high, in percent (<= 0).

    Based on closes, not intraday highs, to stay consistent with every other
    number on the page. This is what turns "many AI stocks halved" from an
    impression into a countable statement.
    """
    if len(closes) < 252 or any(c is None for c in closes[-252:]):
        return None
    high = max(closes[-252:])
    return pct(closes[-1], high)


def macro_row(name, code, kind, closes):
    """One macro table row with display strings preformatted per unit kind."""
    last, prev = closes[-1], closes[-2]
    week = closes[-6] if len(closes) >= 6 and all(c is not None for c in closes[-6:]) else None
    if kind == "yield":
        value = f"{last:.2f}%"
        d1 = None if prev is None else f"{(last - prev) * 100:+.0f} bp"
        w1 = None if week is None else f"{(last - week) * 100:+.0f} bp"
    elif kind == "points":
        value = f"{last:.1f}"
        d1 = None if prev is None else f"{last - prev:+.1f}"
        w1 = None if week is None else f"{last - week:+.1f}"
    else:
        value = f"{last:,.2f}"
        d1 = None if prev is None else percent_text(pct(last, prev))
        w1 = None if week is None else percent_text(pct(last, week))
        return {"name": name, "code": code, "value": value, "d1": d1, "w1": w1,
                "sign": percent_sign(d1 or ""), "wsign": percent_sign(w1 or "")}
    return {"name": name, "code": code, "value": value, "d1": d1, "w1": w1,
            "sign": 0 if prev is None else (1 if last > prev else (-1 if last < prev else 0)),
            "wsign": 0 if week is None else (1 if last > week else (-1 if last < week else 0))}


def intraday_ma_event(index):
    """Describe a session whose close and intraday range straddle a key MA.

    Longest line wins (a 年線 event outranks a 月線 one), and the penetration
    must exceed 0.1% so hairline crossings never reach the prose. This is a
    statement about a completed session, not a trend claim.
    """
    high, low, close = index.get("day_high"), index.get("day_low"), index["last"]
    for label, key in (("年線", "ma240"), ("半年線", "ma120"), ("季線", "ma60"), ("月線", "ma20")):
        ma = index.get(key)
        if not ma:
            continue
        if close > ma and low is not None and low <= ma * 0.999:
            return f"{index['name']}盤中一度跌破{label},收盤收復"
        if close < ma and high is not None and high >= ma * 1.001:
            return f"{index['name']}盤中一度站上{label},收盤未能守住"
    return None


def describe(text):
    if text == "—":
        return "資料未取得"
    sign = percent_sign(text)
    if not sign:
        return "持平"
    return f"{'上漲' if sign > 0 else '下跌'} {text}"


def build_summary(indices, baskets, warnings):
    """Compose the factual paragraph and the research-lens paragraph.

    The factual paragraph reports moves. The lens paragraph only maps today's
    pattern onto an already-published framework -- it never asserts a new causal
    claim, because this text ships unreviewed under the author's name.
    """
    by_code = {i["code"]: i for i in indices}
    sox, ixic = by_code.get("SOX"), by_code.get("IXIC")
    facts = []

    if sox and sox["d1"] is not None:
        line = f"費城半導體指數{describe(sox['d1_text'])}"
        if (ixic and ixic["d1"] is not None
                and (sox["source_date"], sox["d1_start_date"]) == (ixic["source_date"], ixic["d1_start_date"])):
            gap = sox["d1"] - ixic["d1"]
            rel = "領先" if gap > 0.15 else ("落後" if gap < -0.15 else "同步")
            line += f",相對 Nasdaq({describe(ixic['d1_text'])}){rel}"
        facts.append(line + "。")

    asia = [by_code[c] for c in ("TAIEX", "N225", "KS11") if c in by_code and by_code[c]["d1"] is not None]
    if asia:
        facts.append("亞洲市場以下列各自最新已完成資料日為準。")
        ups = [a for a in asia if a["d1_sign"] > 0]
        downs = [a for a in asia if a["d1_sign"] < 0]
        # "全面" must mean every tracked market moved that way -- a flat index
        # is excluded from ups/downs, so guard on the full count.
        if ups and downs:
            facts.append(f"亞洲市場分歧:{'、'.join(a['name'] for a in ups)}收高,{'、'.join(a['name'] for a in downs)}收低。")
        elif ups:
            scope = "可計算日變動的亞洲市場全面收高" if len(ups) == len(asia) else "亞洲市場收高的有"
            facts.append(f"{scope}({'、'.join(a['name'] for a in ups)})。")
        elif downs:
            scope = "可計算日變動的亞洲市場全面收低" if len(downs) == len(asia) else "亞洲市場收低的有"
            facts.append(f"{scope}({'、'.join(a['name'] for a in downs)})。")

    # Breadth against the 20-session line: a position statement, not a level.
    with_ma = [i for i in indices if i.get("ma20_gap") is not None]
    if with_ma:
        below = [i for i in with_ma if i["ma20_gap"] < 0]
        if len(below) == len(with_ma):
            facts.append(f"有完整月線資料的 {len(with_ma)} 個指數全數位於月線之下。")
        elif not below:
            facts.append(f"有完整月線資料的 {len(with_ma)} 個指數全數位於月線之上。")
        else:
            facts.append(f"有完整月線資料的 {len(with_ma)} 個指數中,{len(below)} 個位於月線之下({'、'.join(i['name'] for i in below[:4])}{'等' if len(below) > 4 else ''})。")

    # Sessions whose intraday range crossed a key MA but closed back on the
    # other side -- invisible in close-only numbers, yet exactly the days
    # readers ask about. Capped at 3 so a whipsaw day doesn't flood the prose.
    events = [e for e in (intraday_ma_event(i) for i in indices) if e]
    if events:
        facts.append(";".join(events[:3]) + "。")

    basket_scope = "研究籃子" if all(b["d1"] is not None for b in baskets) else "可計算日變動的研究籃子"
    ranked = sorted([b for b in baskets if b["d1"] is not None], key=lambda b: b["d1"], reverse=True)
    comparable_baskets = len({(b["source_date"], b["d1_start_date"]) for b in ranked}) == 1
    if ranked and not comparable_baskets:
        facts.append("研究籃子的已完成資料區間不同,本次不直接比較強弱。")
    if ranked and comparable_baskets:
        top, bottom = ranked[0], ranked[-1]
        top_text, bottom_text = describe(top["d1_text"]), describe(bottom["d1_text"])
        # Prose uses the Chinese short names; the English basket names stay in
        # the basket section where they render as secondary labels.
        if top["key"] == bottom["key"]:
            facts.append(f"{top['zh_short']}{top_text}。")
        elif all(b["d1_sign"] < 0 for b in ranked):
            # Everything is down: rank by damage, not by "strength".
            facts.append(f"{basket_scope}全數收低,{bottom['zh_short']}跌幅最大({bottom_text}),{top['zh_short']}跌幅最小({top_text})。")
        elif all(b["d1_sign"] > 0 for b in ranked):
            facts.append(f"{basket_scope}全數收高,{top['zh_short']}漲幅最大({top_text}),{bottom['zh_short']}漲幅最小({bottom_text})。")
        else:
            facts.append(f"{basket_scope}中,{top['zh_short']}表現最強({top_text}),{bottom['zh_short']}最弱({bottom_text})。")

    lens = None
    infra = next((b for b in baskets if b["key"] == "ai_infra"), None)
    semis = next((b for b in baskets if b["key"] == "semis_hbm"), None)
    if (infra and semis and infra["d1"] is not None and semis["d1"] is not None
            and (infra["source_date"], infra["d1_start_date"]) == (semis["source_date"], semis["d1_start_date"])):
        spread = infra["d1"] - semis["d1"]
        # "Relative" language must survive days when both legs fall, so phrase it
        # as outperformance/resilience rather than "strength".
        both_down = infra["d1_sign"] < 0 and semis["d1_sign"] < 0
        if spread > 0.3:
            lens = (("基礎設施籃子跌幅小於半導體籃子" if both_down else "基礎設施籃子相對半導體籃子走強")
                    + ",與《After Memory》所描述的方向一致:"
                    "當記憶體約束鬆動,定價重心會往電力、互連這類較難壓縮的層移動。單日訊號不構成趨勢確認。")
        elif spread < -0.3:
            lens = (("半導體籃子跌幅小於基礎設施籃子" if both_down else "半導體籃子相對基礎設施籃子走強")
                    + ",與《After Memory》的分支圖相反方向;"
                    "值得追蹤這是短期輪動,還是記憶體約束仍是主要定價變數。")
        else:
            lens = ("兩個籃子走勢接近,今日資料未對《After Memory》的分支判讀提供分辨力——"
                    "這種日子本身就是提醒:要看的是導數,不是單日水位。")

    return {"facts": facts, "lens": lens, "warnings": warnings}


def write_json(data_path, out):
    os.makedirs(os.path.dirname(data_path), exist_ok=True)
    temporary = data_path + ".tmp"
    try:
        with open(temporary, "w", encoding="utf-8") as fh:
            json.dump(out, fh, ensure_ascii=False, indent=2, allow_nan=False)
            fh.write("\n")
        os.replace(temporary, data_path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def write_status(repo, state):
    write_json(os.path.join(repo, "assets", "market_brief_status.json"), {
        "state": state,
        "checked_utc": iso_utc(time.time()),
    })


def main(repo=None, now=None) -> int:
    if repo is None:
        repo = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    if now is None:
        now = time.time()
    warnings = []

    indices = []
    for symbol, name, code in INDICES:
        series = fetch_series(symbol, now=now)
        if not series:
            warnings.append(f"指數 {code} 取得失敗,已略過")
            continue
        closes, day_high, day_low = series.closes, series.highs[-1], series.lows[-1]
        indices.append({"name": name, "code": code, **series.provenance(),
                        "day_high": None if day_high is None else round(day_high, 2),
                        "day_low": None if day_low is None else round(day_low, 2),
                        **percent_fields("dd52", drawdown_52w(closes)),
                        **move(closes), **moving_averages(closes)})

    macro = []
    for symbol, name, code, kind in MACRO:
        series = fetch_series(symbol, now=now)
        if not series:
            warnings.append(f"宏觀變數 {code} 取得失敗,已略過")
            continue
        macro.append({**macro_row(name, code, kind, series.closes), **series.provenance()})

    baskets = []
    drawdowns = {}
    for spec in BASKETS:
        raw_returns = {"d1": [], "w1": []}
        members, missing = [], []
        fetched = []
        for ticker, label in spec["members"]:
            series = fetch_series(ticker, now=now)
            if not series:
                missing.append(ticker)
                continue
            fetched.append((ticker, label, series))
        if missing:
            warnings.append(f"{spec['name']} 缺少成分:{', '.join(missing)}")
            continue
        # All members in a basket use the same completed source dates, never
        # mix today's Korean move with yesterday's US move under a fresh label.
        common = sorted(set.intersection(*(set(s.dates) for _, _, s in fetched)))
        if len(common) < 6 or any(common[-1] not in s.ends for _, _, s in fetched):
            warnings.append(f"{spec['name']} 缺少共同已完成交易日期")
            continue
        for ticker, label, series in fetched:
            series = series.through(common[-1])
            closes = series.closes
            by_date = dict(zip(series.dates, closes))
            if closes[-1] is None:
                warnings.append(f"{spec['name']} {ticker} 共同資料日缺值")
                continue
            d1, w1 = returns([by_date[d] for d in common])
            raw_returns["d1"].append(d1)
            raw_returns["w1"].append(w1)
            drawdown = drawdown_52w(closes)
            drawdowns.setdefault(ticker, drawdown)
            _, ma240_gap = moving_average(closes, 240)
            # Constituents are published so the basket number is auditable
            # rather than a black box the reader has to take on trust. The
            # per-member 年線 gap turns "many stocks broke their yearly line"
            # from an impression into a countable statement.
            members.append({"ticker": ticker, "label": label, **series.provenance(),
                            "d1_start_date": common[-2], "w1_start_date": common[-6],
                            **percent_fields("d1", d1), **percent_fields("w1", w1),
                            **percent_fields("dd52", drawdown),
                            **percent_fields("ma240_gap", ma240_gap)})
        if not members:
            warnings.append(f"{spec['name']} 無可用成分,已略過")
            continue
        basket_returns = {}
        for key, values in raw_returns.items():
            complete = all(value is not None for value in values)
            raw_mean = sum(values) / len(values) if complete else None
            basket_returns.update(percent_fields(key, raw_mean))
            # Keep the existing numeric aggregate for calculations and ranking.
            if complete:
                basket_returns[key] = round(sum(m[key] for m in members) / len(members), 2)
        members.sort(key=lambda x: x["d1"] if x["d1"] is not None else -math.inf, reverse=True)
        baskets.append({
            "key": spec["key"], "name": spec["name"],
            "zh_short": spec["zh_short"], "zh": spec["zh"],
            "note": spec.get("note", ""),
            "thesis": spec["thesis"], "thesis_url": spec["thesis_url"],
            "count": len(members),
            "source_date": common[-1], "d1_start_date": common[-2], "w1_start_date": common[-6],
            **basket_returns,
            "return_covered": sum(m["d1"] is not None for m in members),
            "advancers": sum(1 for m in members if m["d1"] is not None and m["d1"] > 0),
            "decliners": sum(1 for m in members if m["d1"] is not None and m["d1"] < 0),
            "ma240_covered": sum(mm["ma240_gap"] is not None for mm in members),
            "dd52_covered": sum(mm["dd52"] is not None for mm in members),
            "below_ma240": sum(1 for mm in members
                               if mm["ma240_gap"] is not None and mm["ma240_gap"] < 0),
            "halved": sum(1 for mm in members if mm["dd52"] is not None and mm["dd52"] <= -50.0),
            "members": members,
        })

    if warnings or len(indices) != len(INDICES) or len(macro) != len(MACRO) or len(baskets) != len(BASKETS):
        print("ERROR: incomplete/unverified market data; leaving previous dated brief in place", file=sys.stderr)
        for warning in warnings:
            print(f"  {warning}", file=sys.stderr)
        write_status(repo, "retained")
        return 1

    # Missing historical metrics are explicitly qualified, not a failed/latest
    # quote and never a reason to remove/reweight an otherwise valid member.
    for row in indices:
        unavailable = [label for key, label in (("d1", "1D"), ("w1", "1W"), ("ma20", "月線"),
                       ("ma60", "季線"), ("ma120", "半年線"), ("ma240", "年線"), ("dd52", "52週回撤"))
                       if row.get(key) is None]
        if unavailable:
            warnings.append(f"{row['code']} 歷史資料不足或缺值:{'、'.join(unavailable)} 留空")
    for row in macro:
        unavailable = [label for key, label in (("d1", "1D"), ("w1", "1W")) if row[key] is None]
        if unavailable:
            warnings.append(f"{row['code']} 歷史資料不足或缺值:{'、'.join(unavailable)} 留空")
    for basket in baskets:
        if (basket["d1"] is None or basket["w1"] is None
                or basket["ma240_covered"] < basket["count"] or basket["dd52_covered"] < basket["count"]):
            warnings.append(f"{basket['name']} 部分歷史指標無法計算;未重加權,涵蓋數另列")

    # FCN knock-in stress PROXY, tied to "When Winning Streaks Mislead".
    # Typical FCN knock-in barriers sit at 55-65% of the initial fixing, but
    # each contract's fixing is private -- so publish drawdown-band counts,
    # never a claim about actual deliveries. Members are deduped across
    # baskets so one ticker is counted once.
    seen = {}
    for b in baskets:
        for mm in b["members"]:
            seen.setdefault(mm["ticker"], mm)
    stressed = sorted((mm for mm in seen.values() if mm["dd52"] is not None and mm["dd52"] <= -35.0),
                      key=lambda mm: mm["dd52"])
    fcn = {
        "tracked": len(seen),
        "assessed": sum(mm["dd52"] is not None for mm in seen.values()),
        "dd35": len(stressed),
        "dd45": sum(1 for mm in stressed if mm["dd52"] <= -45.0),
        "dd50": sum(1 for mm in stressed if mm["dd52"] <= -50.0),
        "stressed": [{"ticker": mm["ticker"], "label": mm["label"], "dd52": mm["dd52"],
                      "dd52_text": percent_text(drawdowns[mm["ticker"]], places=0)}
                     for mm in stressed],
    }

    out = {
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "date": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "observation_cutoff_utc": iso_utc(now),
        "source_date_min": min(row["source_date"] for row in indices + macro + baskets),
        "source_date_max": max(row["source_date"] for row in indices + macro + baskets),
        "indices": indices,
        "macro": macro,
        "baskets": baskets,
        "fcn": fcn,
        "summary": build_summary(indices, baskets, warnings),
    }

    data_path = os.path.join(repo, "assets", "market_brief.json")
    write_json(data_path, out)
    write_status(repo, "verified")

    print(f"wrote {data_path}: {len(indices)} indices, {len(macro)} macro, "
          f"{len(baskets)} baskets, {len(warnings)} warnings")
    for w in warnings:
        print(f"  warning: {w}")
    return 0


def cli():
    result = main()
    # Only a handled rejection with a successfully written status may
    # proceed to the status-only build. Unexpected exceptions stop the job.
    if result == 1 and os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
            print("retained=true", file=output)
    return result


if __name__ == "__main__":
    raise SystemExit(cli())
