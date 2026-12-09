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

import math
import random
from abc import ABC, abstractmethod


class Asset(ABC):
    """Abstract base class for anything that can be traded."""

    def __init__(self, ticker: str, name: str, price: float):
        """Store the ticker (uppercase), name, and starting price (rounded to 2)."""
        # A price has to be positive
        if price <= 0:
            raise ValueError("Price must be greater than 0.")

        self._ticker = ticker.upper()
        self._name = name
        self._price = round(float(price), 2)

    # Read-only properties (no setters). Outsiders can read price, not change it.
    @property
    def ticker(self) -> str:
        return self._ticker

    @property
    def name(self) -> str:
        return self._name

    @property
    def price(self) -> float:
        return self._price

    def _set_price(self, new_price: float) -> None:
        """Protected: only Market should call this. Raise ValueError if new_price <= 0, round to 2 decimals."""
        if new_price <= 0:
            raise ValueError("Price must be greater than 0.")

        self._price = round(float(new_price), 2)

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
        """A single company's shares. Adds a sector on top of Asset."""
        # Let Asset handle ticker, name, and price
        super().__init__(ticker, name, price)
        self._sector = sector

    @property
    def sector(self) -> str:
        return self._sector

    def asset_type(self) -> str:
        return "Stock"

    def get_risk_level(self) -> str:
        return "High"

    def volatility(self) -> float:
        # One company can swing a lot: about 2% per tick
        return 0.02


class ETF(Asset):
    def __init__(self, ticker: str, name: str, price: float, expense_ratio: float):
        """A fund that holds many stocks. Adds an expense ratio on top of Asset."""
        # Let Asset handle ticker, name, and price
        super().__init__(ticker, name, price)
        self._expense_ratio = expense_ratio

    @property
    def expense_ratio(self) -> float:
        return self._expense_ratio

    def asset_type(self) -> str:
        return "ETF"

    def get_risk_level(self) -> str:
        return "Medium"

    def volatility(self) -> float:
        # A basket of stocks is more stable: about 1% per tick
        return 0.01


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
        """Empty the market and set the clock back to 0."""
        # New dicts, so nothing is left over from an old game
        cls._assets = {}
        cls._history = {}
        cls._tick_count = 0

    @classmethod
    def load_default_assets(cls, use_yfinance: bool = True) -> None:
        """Start a fresh market with every asset in DEFAULT_UNIVERSE."""
        cls.reset()

        for ticker, name, kind, extra, fallback_price in cls.DEFAULT_UNIVERSE:
            # Try a real starting price first
            price = None
            if use_yfinance:
                price = cls.fetch_starting_price(ticker)

            # No real price (offline, error, or turned off): use the fallback
            if price is None:
                price = fallback_price

            # extra is the sector for a Stock, the expense ratio for an ETF
            if kind == "Stock":
                asset = Stock(ticker, name, price, extra)
            else:
                asset = ETF(ticker, name, price, extra)

            cls.add_asset(asset)

    @staticmethod
    def fetch_starting_price(ticker: str) -> float | None:
        """
        Get the latest closing price with yfinance, or None on any error.
        This is the ONLY place we use yfinance (starting prices only).
        """
        try:
            # Import here so the app still runs if yfinance isn't installed
            import yfinance as yf

            data = yf.Ticker(ticker).history(period="5d")
            if data.empty:
                return None

            # Last closing price in the 5 days
            price = float(data["Close"].iloc[-1])

            # Skip bad data (missing or not positive)
            if math.isnan(price) or price <= 0:
                return None

            return round(price, 2)
        except Exception:
            # No Wi-Fi, bad ticker, yfinance change, anything: fall back
            return None

    @classmethod
    def add_asset(cls, asset: Asset) -> None:
        """Store the asset by ticker and start its history at its current price."""
        cls._assets[asset.ticker] = asset
        cls._history[asset.ticker] = [asset.price]

    @classmethod
    def get_asset(cls, ticker: str) -> Asset:
        """Case-insensitive lookup. Raises ValueError for a ticker we don't have."""
        key = ticker.upper()
        if key not in cls._assets:
            raise ValueError(f"Unknown ticker: {ticker}")

        return cls._assets[key]

    @classmethod
    def get_price(cls, ticker: str) -> float:
        return cls.get_asset(ticker).price

    @classmethod
    def all_assets(cls) -> list:
        return list(cls._assets.values())

    @classmethod
    def get_history(cls, ticker: str) -> list:
        """Return a COPY of the price list, so nobody can change the real one."""
        # get_asset raises ValueError if the ticker is unknown
        asset = cls.get_asset(ticker)
        return list(cls._history[asset.ticker])

    @classmethod
    def tick_count(cls) -> int:
        return cls._tick_count

    @staticmethod
    def random_walk(price: float, volatility: float) -> float:
        """Move the price by a random % (bell curve), never below $0.01."""
        return max(0.01, price * (1 + random.gauss(0, volatility)))

    @classmethod
    def simulate_tick(cls) -> None:
        """Move every price one step and add 1 to the clock."""
        for asset in cls._assets.values():
            # Polymorphism: Stock and ETF each give their own volatility()
            new_price = cls.random_walk(asset.price, asset.volatility())
            asset._set_price(new_price)
            cls._history[asset.ticker].append(asset.price)

        cls._tick_count += 1