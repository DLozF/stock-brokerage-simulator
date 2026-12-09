"""
PART B: Order types
OWNER:  Cyrus
FILE:   sim/orders.py  (you also own sim/broker.py)

You're done when every "Cyrus" line in `python tests/smoke_test.py` says PASS.

OOP concepts this file shows:
  - Abstraction:   Order is an abstract base class
  - Inheritance:   MarketOrder, LimitOrder, StopLossOrder extend Order
  - Polymorphism:  each type overrides can_fill(); the Broker calls it
                   without knowing which type it has  <- your slide
  - Static:        Order._next_id is shared by every order

DO NOT rename any class, method, or parameter. Other people code against them.
"""
from __future__ import annotations

from abc import ABC, abstractmethod


class Order(ABC):
    _next_id = 1                      # static: shared by ALL orders
    VALID_SIDES = ("BUY", "SELL")

    def __init__(self, ticker: str, quantity: int, side: str):
        """
        TODO(Cyrus):
          - side = side.upper(); raise ValueError if it's not in VALID_SIDES
          - raise ValueError if quantity <= 0
          - self._order_id = Order._next_id, then add 1 to Order._next_id
          - self._ticker = ticker UPPERCASE, self._quantity = int(quantity)
          - self._side = side, self._status = "PENDING"
        """
        side = side.upper()
        if side not in self.VALID_SIDES:
            raise ValueError("Invalid Side")
        if quantity <= 0:
            raise ValueError("quantity is at or below 0")
        self._order_id = Order._next_id
        Order._next_id += 1
        self._ticker = ticker.upper()
        self._quantity = int(quantity)
        self._side = side
        self._status = "PENDING"



    @property
    def order_id(self) -> int:
        return self._order_id

    @property
    def ticker(self) -> str:
        return self._ticker

    @property
    def quantity(self) -> int:
        return self._quantity

    @property
    def side(self) -> str:
        return self._side

    @property
    def status(self) -> str:
        """"PENDING", "FILLED", or "CANCELLED"."""
        return self._status

    def mark_filled(self) -> None:
        self._status = "FILLED"

    def cancel(self) -> None:
        self._status = "CANCELLED"

    @abstractmethod
    def order_type(self) -> str:
        """Return "Market", "Limit", or "Stop-Loss"."""

    @abstractmethod
    def can_fill(self, price: float) -> bool:
        """Given the current market price, should this order fill right now?"""

    def __str__(self) -> str:
        return f"#{self.order_id} {self.side} {self.quantity} {self.ticker} ({self.order_type()}) [{self.status}]"


class MarketOrder(Order):
    """Fills immediately at whatever the price is."""

    def order_type(self) -> str:
        return "Market"

    def can_fill(self, price: float) -> bool:
        return True


class LimitOrder(Order):
    """BUY only at limit_price or lower. SELL only at limit_price or higher."""

    def __init__(self, ticker: str, quantity: int, side: str, limit_price: float):
        """TODO(Cyrus): super().__init__(...), raise ValueError if limit_price <= 0, store self._limit_price."""
        super().__init__(ticker, quantity, side)
        if limit_price <= 0:
            raise ValueError("limit_price is at or below 0")
        self._limit_price = float(limit_price)

    @property
    def limit_price(self) -> float:
        return self._limit_price

    def order_type(self) -> str:
        return "Limit"

    def can_fill(self, price: float) -> bool:
        """BUY: price <= limit.  SELL: price >= limit."""
        if self.side == "BUY":
            return price <= self._limit_price
        else:
            return price >= self._limit_price


class StopLossOrder(Order):
    """Always a SELL. Fills once the price drops to stop_price or lower."""

    def __init__(self, ticker: str, quantity: int, stop_price: float):
        """TODO(Cyrus): super().__init__(ticker, quantity, "SELL"), raise ValueError if stop_price <= 0, store self._stop_price."""
        super().__init__(ticker, quantity, "SELL")
        if stop_price <= 0:
            raise ValueError("stop_price is at or below 0")
        self._stop_price = float(stop_price)

    @property
    def stop_price(self) -> float:
        return self._stop_price

    def order_type(self) -> str:
        return "Stop-Loss"

    def can_fill(self, price: float) -> bool:
        """price <= stop."""
        return price <= self.stop_price
            
