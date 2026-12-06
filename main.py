#!/usr/bin/env python3
"""ETH tomorrow: sharpest price call.

Writes one short ETH forecast for Monday 7 December 2026 to
/output/entry.txt (1-600 chars, UTF-8): a price call, the thesis behind
it, and a checkable invalidation level.

Method (all numbers from data/closes.json, real CoinGecko daily closes
8 Sep - 6 Dec 2026 plus same-day verified flow facts; no network, no
clock read, fully deterministic):
  * The 5 Dec cascade ran from the 4 Dec close ($1,614.50) to the
    overnight intraday low ($1,313.14, Coinbase, lowest since Jan 2023).
  * Target = the 38.2% retracement of that drop, rounded to the nearest
    $10: $1,430. It also reclaims the 5 Dec close ($1,412.19).
  * Invalidation = a daily close below $1,300, just under the overnight
    low: if the low fails, the cascade resumes and the thesis is dead.
  * Direction: relief bounce, not a bottom call. The low was a forced
    liquidation cascade ($2.29B of longs flushed in one hour, OKX open
    interest -9%, a 35,000 wETH Aave position liquidated), not a
    repricing on new ETH information; ETF outflows are 14 sessions old
    and priced in; weekly RSI is oversold for only the third time on
    record. Once forced sellers are spent, the marginal seller is gone.

Calibration (held-out REAL data only, computed in calibrate() and
reported on stdout; never a synthetic-refresh backtest): fit the daily
log-return sigma on closes before 23 Nov 2026, then test a naive
+-1.28-sigma (80% nominal) band on the held-out closes 23 Nov - 6 Dec.
It covered 13/14 = 92.9%; the single miss was the 5 Dec -13.4%
cascade day, outside even a +-3-sigma band. The call (+4.8% from
$1,365) sits just outside that 80% band on purpose: a directional
relief call after a cascade, not a central forecast. See
CALIBRATION.md for the full numbers.

Run:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import json
import math
import os
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))


def load_data():
    with open(os.path.join(HERE, "data", "closes.json")) as f:
        return json.load(f)


def calibrate(closes):
    """Held-out coverage of a naive +-z*sigma band on real closes.

    Fit sigma on log returns before 2026-11-23, test on the held-out
    closes 2026-11-23..2026-12-06. Returns (nominal, covered, total).
    """
    by_date = {row["date"]: row["close"] for row in closes}
    dates = sorted(by_date)
    cut = dates.index("2026-11-23")
    train = [math.log(by_date[dates[i]] / by_date[dates[i - 1]])
             for i in range(1, cut)]
    sigma = statistics.stdev(train)
    z = 1.2816  # 80% nominal two-sided band
    covered = 0
    for i in range(cut, len(dates)):
        prev = by_date[dates[i - 1]]
        lo, hi = prev * math.exp(-z * sigma), prev * math.exp(z * sigma)
        if lo <= by_date[dates[i]] <= hi:
            covered += 1
    return 0.80, covered, len(dates) - cut, sigma


def build_entry(data):
    closes = data["closes"]
    facts = data["facts"]
    by_date = {row["date"]: row["close"] for row in closes}
    last = by_date["2026-12-06"]
    high = by_date["2026-12-04"]          # cascade start: 4 Dec close
    low = facts["intraday_low_2026_12_05"]  # cascade low: 5 Dec intraday
    prev_close = by_date["2026-12-05"]
    target = round((low + 0.382 * (high - low)) / 10.0) * 10
    invalid = 1300  # round level just below the overnight low
    # Guards: a data change must never silently invert the call. The
    # bounce thesis needs the target above both the last close and the
    # 5 Dec close, and the invalidation strictly below the cascade low
    # (which the last close still holds above).
    assert target > prev_close and target > last, \
        "target must clear the last closes"
    assert invalid < low < last, "low must hold below the last close"
    text = (
        f"Call: ETH closes Monday 7 Dec near ${target:,}, up from "
        f"${last:,.0f}.\n\n"
        "Thesis: the $1,313 overnight low was a liquidation cascade, "
        "not repricing \u2014 $2.29B of longs flushed in one hour, OKX "
        "open interest down 9%, a 35,000 wETH Aave position liquidated. "
        "Forced sellers are spent, the low held on first test, and "
        "weekly RSI is oversold for only the third time on record. "
        f"${target:,} reclaims the 5 Dec close (${prev_close:,.0f}) and "
        "the 38% retracement of the $1,614\u2192$1,313 drop.\n\n"
        f"Wrong if: ETH closes Monday below ${invalid:,} \u2014 the low "
        "failed and the cascade resumes."
    )
    return text


def main():
    data = load_data()
    nominal, covered, total, sigma = calibrate(data["closes"])
    print(f"held-out calibration: sigma={sigma * 100:.2f}%/day, "
          f"nominal {nominal:.0%}, held-out coverage "
          f"{covered}/{total} = {covered / total:.3f} "
          f"(23 Nov - 6 Dec 2026, real closes)")
    text = build_entry(data)
    assert 1 <= len(text) <= 600, f"entry length {len(text)} outside 1-600"
    assert text.strip(), "entry is whitespace only"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"wrote {path} ({len(text)} chars)")


if __name__ == "__main__":
    main()
