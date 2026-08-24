# Backtest Trades

Long-only backtester for OHLCV bars. Strategies emit a target (`LONG` or `FLAT`) on each completed bar; orders fill at the **next bar's open** so the signal close is not used as the fill price.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
```

## Run the sample backtest

```bash
python -m backtest_trades --data data/sample_ohlcv.csv --strategy sma --fast 10 --slow 30
```

CSV columns: `timestamp,open,high,low,close` and optional `volume`.

Built-in strategies:

- `sma` — SMA crossover (`--fast`, `--slow`)
- `buy_and_hold` — fully invested after the first fill

## Library usage

```python
from backtest_trades import Backtester, SmaCrossoverStrategy
from backtest_trades.data import load_bars_csv

bars = load_bars_csv("data/sample_ohlcv.csv")
result = Backtester(starting_cash=100_000, commission_rate=0.001).run(
    bars, SmaCrossoverStrategy(fast=10, slow=30)
)
print(result.metrics)
```

Write a custom strategy by subclassing `Strategy` and returning `Signal.LONG` or `Signal.FLAT` from `on_bar`.

## Tests

```bash
pytest
```

## Layout

| Path | Role |
| --- | --- |
| `backtest_trades/engine.py` | Next-open fill loop |
| `backtest_trades/strategy.py` | Strategy interface and examples |
| `backtest_trades/portfolio.py` | Cash, inventory, equity curve |
| `backtest_trades/metrics.py` | Return, Sharpe, drawdown, trade stats |
| `data/sample_ohlcv.csv` | Synthetic daily bars for a smoke run |
