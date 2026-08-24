from __future__ import annotations

from datetime import datetime, timedelta

import numpy as np
import pandas as pd

from backtest_trades.models import Bar


def make_trending_bars(n: int = 120, seed: int = 7, start: float = 100.0) -> list[Bar]:
    rng = np.random.default_rng(seed)
    prices = [start]
    for i in range(1, n):
        drift = 0.002 if i < n // 2 else -0.001
        prices.append(max(1.0, prices[-1] * (1.0 + drift + rng.normal(0, 0.005))))
    start_ts = datetime(2024, 1, 2)
    bars: list[Bar] = []
    for i, close in enumerate(prices):
        open_px = prices[i - 1] if i else close
        high = max(open_px, close) * 1.002
        low = min(open_px, close) * 0.998
        bars.append(
            Bar(
                timestamp=start_ts + timedelta(days=i),
                open=float(open_px),
                high=float(high),
                low=float(low),
                close=float(close),
                volume=1_000.0,
            )
        )
    return bars


def bars_to_frame(bars: list[Bar]) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "timestamp": [b.timestamp for b in bars],
            "open": [b.open for b in bars],
            "high": [b.high for b in bars],
            "low": [b.low for b in bars],
            "close": [b.close for b in bars],
            "volume": [b.volume for b in bars],
        }
    )
