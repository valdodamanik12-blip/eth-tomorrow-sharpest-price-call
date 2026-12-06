# Calibration — held-out REAL data only

Rule (trophy-forecast post-mortem, binding): calibrate the number on
held-out real data only — never a synthetic-refresh backtest. This
note records the check beside the nominal rate.

## Data

- 90 daily ETH closes, 8 Sep – 6 Dec 2026, CoinGecko
  `/coins/ethereum/market_chart` (vs USD), fetched 2026-12-06T02:30Z.
  Shipped in `data/closes.json`.
- Intraday low 5 Dec: $1,313.14 (Coinbase, lowest since Jan 2023).
- Flow facts (same-day reporting): $2.29B liquidations in one hour
  (~89% longs), OKX ETH open interest $1,414M → $1,282M in one hour
  (−9%), one Aave borrower liquidated ~35,000 wETH, spot ETH ETF
  net outflows $364.7M in the week to 4 Dec (14 straight sessions,
  ~$957M), weekly RSI oversold for the third time on record.

## Held-out check (reproduced by `python3 main.py` on every run)

- Fit: daily log-return sigma on closes before 23 Nov 2026 →
  sigma = 2.77%/day.
- Test: naive ±1.2816·sigma band (80% nominal) on the held-out closes
  23 Nov – 6 Dec 2026 (14 days).
- Result: **13/14 covered = 92.9%** (nominal 80%). The single miss
  was 5 Dec (−13.4% log return), outside even a ±3-sigma band.
- The call (+4.8% from $1,365 to $1,430) sits just outside that 80%
  band on purpose: it is a directional relief call after a cascade,
  not a central forecast. The invalidation ($1,300, −4.8%) is
  symmetric in size. A ±3.5% band would have been breached by the
  cascade itself, so neither level pretends to be a high-confidence
  interval — the thesis is the mechanism (forced selling spent),
  and the invalidation is the check that the mechanism failed.

## What this does not claim

- No synthetic-refresh backtest was run and none is presented as
  calibration. The trophy-rarity forecast (Nov 2026) lost on exactly
  this: a synthetic backtest claimed the model beat the house
  baseline, while the real final showed 90% coverage of 0.5455
  against a 0.9 nominal — intervals too narrow.
- Practice scores do not exist for this competition (server-graded);
  nothing here tunes to a practice case.
