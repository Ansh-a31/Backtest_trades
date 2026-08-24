from __future__ import annotations

from abc import ABC, abstractmethod
from collections import deque

from backtest_trades.models import Bar, Signal
from backtest_trades.portfolio import Portfolio


class Strategy(ABC):
    """Produces a target position signal from each completed bar."""

    name: str = "strategy"

    def reset(self) -> None:
        """Clear any rolling state before a new backtest."""

    @abstractmethod
    def on_bar(self, bar: Bar, portfolio: Portfolio) -> Signal:
        """Return LONG (fully invested) or FLAT (all cash). HOLD is unused."""


class SmaCrossoverStrategy(Strategy):
    """Go long when fast SMA crosses above slow SMA; flatten on the opposite cross."""

    name = "sma_crossover"

    def __init__(self, fast: int = 10, slow: int = 30) -> None:
        if fast < 1 or slow < 2:
            raise ValueError("SMA windows must be positive, with slow >= 2")
        if fast >= slow:
            raise ValueError("fast window must be smaller than slow window")
        self.fast = fast
        self.slow = slow
        self._closes: deque[float] = deque(maxlen=slow)
        self._prev_fast: float | None = None
        self._prev_slow: float | None = None
        self._in_long = False

    def reset(self) -> None:
        self._closes.clear()
        self._prev_fast = None
        self._prev_slow = None
        self._in_long = False

    def on_bar(self, bar: Bar, portfolio: Portfolio) -> Signal:
        del portfolio
        self._closes.append(bar.close)
        if len(self._closes) < self.slow:
            return Signal.FLAT

        closes = list(self._closes)
        fast_sma = sum(closes[-self.fast :]) / self.fast
        slow_sma = sum(closes) / self.slow

        if self._prev_fast is not None and self._prev_slow is not None:
            crossed_up = self._prev_fast <= self._prev_slow and fast_sma > slow_sma
            crossed_down = self._prev_fast >= self._prev_slow and fast_sma < slow_sma
            if crossed_up:
                self._in_long = True
            elif crossed_down:
                self._in_long = False

        self._prev_fast = fast_sma
        self._prev_slow = slow_sma
        return Signal.LONG if self._in_long else Signal.FLAT


class BuyAndHoldStrategy(Strategy):
    """Stay fully invested after the first bar."""

    name = "buy_and_hold"

    def on_bar(self, bar: Bar, portfolio: Portfolio) -> Signal:
        del bar, portfolio
        return Signal.LONG
