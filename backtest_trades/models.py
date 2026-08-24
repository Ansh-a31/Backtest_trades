from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class Side(str, Enum):
    BUY = "BUY"
    SELL = "SELL"


class Signal(str, Enum):
    """Discrete strategy intent for a single symbol."""

    HOLD = "HOLD"
    LONG = "LONG"
    FLAT = "FLAT"


@dataclass(frozen=True)
class Bar:
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float = 0.0

    def __post_init__(self) -> None:
        if self.high < max(self.open, self.close, self.low):
            raise ValueError("high must be at least as large as open, close, and low")
        if self.low > min(self.open, self.close, self.high):
            raise ValueError("low must be at most as small as open, close, and high")
        if self.open < 0 or self.close < 0:
            raise ValueError("prices must be non-negative")


@dataclass(frozen=True)
class Order:
    side: Side
    quantity: float
    reason: str = ""

    def __post_init__(self) -> None:
        if self.quantity <= 0:
            raise ValueError("order quantity must be positive")


@dataclass(frozen=True)
class Fill:
    timestamp: datetime
    side: Side
    quantity: float
    price: float
    commission: float
    reason: str = ""
