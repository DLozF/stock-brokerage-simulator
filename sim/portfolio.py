"""
PART C: Positions, portfolio, transactions
OWNER:  Jacob
FILE:   sim/portfolio.py  (you also own sim/accounts.py)

You're done when every "Jacob" line in `python tests/smoke_test.py` says PASS.

OOP concepts this file shows:
  - Classes & Objects: Position, Portfolio, Transaction
  - Encapsulation:     shares and average cost are private (self.__shares)
  - Static:            Transaction._next_id is shared by every transaction

Uses: Market.get_price(ticker) (Diego) in Portfolio.market_value()
"""
from __future__ import annotations

from datetime import datetime

from sim.market import Market


class Transaction:
    """A record of one filled trade. Never changes after it's created."""

    _next_id = 1   # static

    def __init__(self, ticker: str, side: str, quantity: int, price: float, fee: float):
        """
        TODO(Jacob):
          - self._transaction_id = Transaction._next_id, then add 1 to Transaction._next_id
          - store ticker (UPPERCASE), side, quantity, price, fee as self._<name>
          - self._timestamp = datetime.now()
        """
        raise NotImplementedError("TODO(Jacob): Transaction.__init__")

    # TODO(Jacob): read-only properties for each field
    @property
    def transaction_id(self) -> int:
        raise NotImplementedError("TODO(Jacob)")

    @property
    def ticker(self) -> str:
        raise NotImplementedError("TODO(Jacob)")

    @property
    def side(self) -> str:
        raise NotImplementedError("TODO(Jacob)")

    @property
    def quantity(self) -> int:
        raise NotImplementedError("TODO(Jacob)")

    @property
    def price(self) -> float:
        raise NotImplementedError("TODO(Jacob)")

    @property
    def fee(self) -> float:
        raise NotImplementedError("TODO(Jacob)")

    @property
    def timestamp(self) -> datetime:
        raise NotImplementedError("TODO(Jacob)")

    @property
    def total(self) -> float:
        """BUY: quantity * price + fee.  SELL: quantity * price - fee.  Round to 2."""
        raise NotImplementedError("TODO(Jacob): Transaction.total")

    def to_dict(self) -> dict:
        """
        For Jose's history table. TODO(Jacob): return
        {"ID", "Time" (HH:MM:SS), "Side", "Ticker", "Qty", "Price", "Fee", "Total"}
        """
        raise NotImplementedError("TODO(Jacob): Transaction.to_dict")


class Position:
    """How many shares of ONE ticker you own, and what you paid on average."""

    def __init__(self, ticker: str):
        """TODO(Jacob): self._ticker = UPPERCASE, self.__shares = 0, self.__avg_cost = 0.0"""
        raise NotImplementedError("TODO(Jacob): Position.__init__")

    @property
    def ticker(self) -> str:
        raise NotImplementedError("TODO(Jacob)")

    @property
    def shares(self) -> int:
        raise NotImplementedError("TODO(Jacob)")

    @property
    def avg_cost(self) -> float:
        raise NotImplementedError("TODO(Jacob)")

    def add(self, quantity: int, price: float) -> None:
        """
        TODO(Jacob): new average = (old shares * old avg + quantity * price) / (old shares + quantity)
        Example: 10 @ $100, then 10 @ $110  ->  20 shares, avg $105
        """
        raise NotImplementedError("TODO(Jacob): Position.add")

    def remove(self, quantity: int) -> None:
        """TODO(Jacob): ValueError if quantity > shares. Subtract. If shares hit 0, reset avg to 0."""
        raise NotImplementedError("TODO(Jacob): Position.remove")

    def market_value(self, price: float) -> float:
        """TODO(Jacob): shares * price, rounded to 2."""
        raise NotImplementedError("TODO(Jacob): Position.market_value")

    def unrealized_pnl(self, price: float) -> float:
        """TODO(Jacob): (price - avg_cost) * shares, rounded to 2."""
        raise NotImplementedError("TODO(Jacob): Position.unrealized_pnl")

    def to_dict(self, price: float) -> dict:
        """For Jose's portfolio table. TODO(Jacob): {"Ticker", "Shares", "Avg Cost", "Price", "Value", "P&L"}"""
        raise NotImplementedError("TODO(Jacob): Position.to_dict")


class Portfolio:
    """All of your positions, one per ticker."""

    def __init__(self):
        """TODO(Jacob): self.__positions = {}   (ticker -> Position)"""
        raise NotImplementedError("TODO(Jacob): Portfolio.__init__")

    def add(self, ticker: str, quantity: int, price: float) -> None:
        """TODO(Jacob): create the Position if it doesn't exist, then position.add(quantity, price)."""
        raise NotImplementedError("TODO(Jacob): Portfolio.add")

    def remove(self, ticker: str, quantity: int) -> None:
        """TODO(Jacob): ValueError if you don't own it. position.remove(quantity). Delete it if shares hit 0."""
        raise NotImplementedError("TODO(Jacob): Portfolio.remove")

    def get_position(self, ticker: str):
        """TODO(Jacob): return the Position, or None if you don't own it."""
        raise NotImplementedError("TODO(Jacob): Portfolio.get_position")

    def positions(self) -> list:
        """TODO(Jacob): return a list of every Position."""
        raise NotImplementedError("TODO(Jacob): Portfolio.positions")

    def market_value(self) -> float:
        """TODO(Jacob): sum of position.market_value(Market.get_price(position.ticker)), rounded to 2."""
        raise NotImplementedError("TODO(Jacob): Portfolio.market_value")
