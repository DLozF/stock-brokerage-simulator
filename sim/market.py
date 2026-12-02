"""
PART A: Market and assets
OWNER:  Diego
FILE:   sim/market.py

You're done when every "Diego" line in `python tests/smoke_test.py` says PASS.

Everyone else depends on this file (Market.get_price is used by the broker
and the portfolio), so finish this first.

OOP concepts this file shows:
  - Abstraction:   Asset is an abstract base class
  - Inheritance:   Stock and ETF extend Asset
  - Polymorphism:  Market.simulate_tick() calls asset.volatility() on every asset
  - Static:        Market keeps class-level state and uses @classmethod / @staticmethod
  - Encapsulation: price is read-only from outside (property, no setter)

DO NOT rename any class, method, or parameter. Other people code against them.
"""
from __future__ import annotations

import random
from abc import ABC, abstractmethod


class Asset(ABC):
    """Abstract base class for anything that can be traded."""

    def __init__(self, ticker: str, name: str, price: float):
        """
        TODO(Diego):
          - raise ValueError if price <= 0
          - self._ticker = ticker in UPPERCASE
          - self._name = name
          - self._price = price rounded to 2 decimals
        """
        raise NotImplementedError("TODO(Diego): Asset.__init__")

    # Read-only properties (no setters). Outsiders can read price, not change it.
    @property
    def ticker(self) -> str:
        raise NotImplementedError("TODO(Diego): return self._ticker")

    @property
    def name(self) -> str:
        raise NotImplementedError("TODO(Diego): return self._name")

    @property
    def price(self) -> float:
        raise NotImplementedError("TODO(Diego): return self._price")

    def _set_price(self, new_price: float) -> None:
        """Protected: only Market should call this. Raise ValueError if new_price <= 0, round to 2 decimals."""
        raise NotImplementedError("TODO(Diego): Asset._set_price")

    @abstractmethod
    def asset_type(self) -> str:
        """Return "Stock" or "ETF"."""

    @abstractmethod
    def get_risk_level(self) -> str:
        """Return "High", "Medium", or "Low"."""

    @abstractmethod
    def volatility(self) -> float:
        """How much the price can move per tick (0.02 = about 2%)."""

    def __str__(self) -> str:
        return f"{self.ticker} ({self.asset_type()}) ${self.price:,.2f}"


class Stock(Asset):
    def __init__(self, ticker: str, name: str, price: float, sector: str):
        """TODO(Diego): call super().__init__(...), then store self._sector."""
        raise NotImplementedError("TODO(Diego): Stock.__init__")

    @property
    def sector(self) -> str:
        raise NotImplementedError("TODO(Diego): return self._sector")

    def asset_type(self) -> str:
        raise NotImplementedError("TODO(Diego): return 'Stock'")

    def get_risk_level(self) -> str:
        raise NotImplementedError("TODO(Diego): return 'High'")

    def volatility(self) -> float:
        raise NotImplementedError("TODO(Diego): return 0.02")


class ETF(Asset):
    def __init__(self, ticker: str, name: str, price: float, expense_ratio: float):
        """TODO(Diego): call super().__init__(...), then store self._expense_ratio."""
        raise NotImplementedError("TODO(Diego): ETF.__init__")

    @property
    def expense_ratio(self) -> float:
        raise NotImplementedError("TODO(Diego): return self._expense_ratio")

    def asset_type(self) -> str:
        raise NotImplementedError("TODO(Diego): return 'ETF'")

    def get_risk_level(self) -> str:
        raise NotImplementedError("TODO(Diego): return 'Medium'")

    def volatility(self) -> float:
        raise NotImplementedError("TODO(Diego): return 0.01")


class Market:
    """
    The whole market lives at the CLASS level (static). There is only one
    market, so nobody creates a Market object: call Market.get_price("AAPL").
    """

    # (ticker, name, kind, sector-or-expense-ratio, fallback price)
    # Fallback prices are used if yfinance fails (no Wi-Fi during the demo).
    DEFAULT_UNIVERSE = [
        ("AAPL", "Apple", "Stock", "Technology", 230.00),
        ("MSFT", "Microsoft", "Stock", "Technology", 420.00),
        ("NVDA", "NVIDIA", "Stock", "Technology", 140.00),
        ("JPM", "JPMorgan Chase", "Stock", "Financials", 240.00),
        ("TSLA", "Tesla", "Stock", "Consumer", 300.00),
        ("SPY", "SPDR S&P 500 ETF", "ETF", 0.0009, 600.00),
        ("QQQ", "Invesco QQQ ETF", "ETF", 0.0020, 520.00),
    ]

    _assets: dict = {}    # ticker -> Asset
    _history: dict = {}   # ticker -> list of prices, oldest first
    _tick_count: int = 0

    @classmethod
    def reset(cls) -> None:
        """TODO(Diego): set _assets and _history to new empty dicts, _tick_count to 0."""
        raise NotImplementedError("TODO(Diego): Market.reset")

    @classmethod
    def load_default_assets(cls, use_yfinance: bool = True) -> None:
        """
        TODO(Diego):
          - call cls.reset()
          - for each row in DEFAULT_UNIVERSE:
              price = cls.fetch_starting_price(ticker) if use_yfinance, else None
              if price is None, use the fallback price
              build a Stock or ETF (based on kind) and cls.add_asset(it)
        """
        raise NotImplementedError("TODO(Diego): Market.load_default_assets")

    @staticmethod
    def fetch_starting_price(ticker: str) -> float | None:
        """
        TODO(Diego): get the latest closing price with yfinance.
          - wrap EVERYTHING in try/except and return None on any error
          - yf.Ticker(ticker).history(period="5d"), take the last "Close"
          - return None if the result is empty
        This is the ONLY place we use yfinance (starting prices only).
        """
        raise NotImplementedError("TODO(Diego): Market.fetch_starting_price")

    @classmethod
    def add_asset(cls, asset: Asset) -> None:
        """TODO(Diego): store the asset by ticker and start its history as [asset.price]."""
        raise NotImplementedError("TODO(Diego): Market.add_asset")

    @classmethod
    def get_asset(cls, ticker: str) -> Asset:
        """TODO(Diego): case-insensitive lookup. Raise ValueError("Unknown ticker: ...") if missing."""
        raise NotImplementedError("TODO(Diego): Market.get_asset")

    @classmethod
    def get_price(cls, ticker: str) -> float:
        """TODO(Diego): return cls.get_asset(ticker).price"""
        raise NotImplementedError("TODO(Diego): Market.get_price")

    @classmethod
    def all_assets(cls) -> list:
        """TODO(Diego): return a list of every Asset."""
        raise NotImplementedError("TODO(Diego): Market.all_assets")

    @classmethod
    def get_history(cls, ticker: str) -> list:
        """TODO(Diego): return a COPY of the price list for that ticker (ValueError if unknown)."""
        raise NotImplementedError("TODO(Diego): Market.get_history")

    @classmethod
    def tick_count(cls) -> int:
        """TODO(Diego): return cls._tick_count"""
        raise NotImplementedError("TODO(Diego): Market.tick_count")

    @staticmethod
    def random_walk(price: float, volatility: float) -> float:
        """TODO(Diego): return max(0.01, price * (1 + random.gauss(0, volatility)))"""
        raise NotImplementedError("TODO(Diego): Market.random_walk")

    @classmethod
    def simulate_tick(cls) -> None:
        """
        TODO(Diego): move every price one step.
          for each asset:
              new = cls.random_walk(asset.price, asset.volatility())   <- polymorphism
              asset._set_price(new)
              append asset.price to its history
          add 1 to cls._tick_count
        """
        raise NotImplementedError("TODO(Diego): Market.simulate_tick")
