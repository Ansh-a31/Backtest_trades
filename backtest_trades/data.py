from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pandas as pd

from backtest_trades.models import Bar

REQUIRED_COLUMNS = ("timestamp", "open", "high", "low", "close")


def load_bars_csv(path: str | Path) -> list[Bar]:
    frame = pd.read_csv(path)
    missing = [col for col in REQUIRED_COLUMNS if col not in frame.columns]
    if missing:
        raise ValueError(f"CSV missing columns: {', '.join(missing)}")
    if "volume" not in frame.columns:
        frame["volume"] = 0.0
    frame["timestamp"] = pd.to_datetime(frame["timestamp"], utc=False)
    frame = frame.sort_values("timestamp")
    bars: list[Bar] = []
    for row in frame.itertuples(index=False):
        ts = row.timestamp
        if isinstance(ts, pd.Timestamp):
            ts = ts.to_pydatetime()
        bars.append(
            Bar(
                timestamp=ts,
                open=float(row.open),
                high=float(row.high),
                low=float(row.low),
                close=float(row.close),
                volume=float(row.volume),
            )
        )
    return bars


def bars_from_frame(frame: pd.DataFrame) -> list[Bar]:
    required = {"timestamp", "open", "high", "low", "close"}
    missing = required - set(frame.columns)
    if missing:
        raise ValueError(f"frame missing columns: {', '.join(sorted(missing))}")
    volume = frame["volume"] if "volume" in frame.columns else 0.0
    bars: list[Bar] = []
    for ts, o, h, l, c, v in zip(
        frame["timestamp"],
        frame["open"],
        frame["high"],
        frame["low"],
        frame["close"],
        volume if isinstance(volume, pd.Series) else [0.0] * len(frame),
        strict=False,
    ):
        if isinstance(ts, pd.Timestamp):
            ts = ts.to_pydatetime()
        elif not isinstance(ts, datetime):
            ts = pd.Timestamp(ts).to_pydatetime()
        bars.append(Bar(timestamp=ts, open=float(o), high=float(h), low=float(l), close=float(c), volume=float(v)))
    return bars
