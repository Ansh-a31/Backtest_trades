import pandas as pd
import pytest

from backtest_trades.metrics import compute_metrics


def test_metrics_on_flat_equity():
    equity = pd.Series([100.0, 100.0, 100.0], index=pd.date_range("2024-01-01", periods=3))
    metrics = compute_metrics(equity, 100.0, fills=[])
    assert metrics.total_return == 0.0
    assert metrics.sharpe == 0.0
    assert metrics.max_drawdown == 0.0
    assert metrics.trade_count == 0


def test_metrics_drawdown_and_return():
    equity = pd.Series(
        [100.0, 120.0, 90.0, 110.0],
        index=pd.date_range("2024-01-01", periods=4),
    )
    metrics = compute_metrics(equity, 100.0, fills=[])
    assert metrics.total_return == pytest.approx(0.10)
    assert metrics.max_drawdown == pytest.approx(90 / 120 - 1)
