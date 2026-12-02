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
        raise NotImplementedError("TODO(Cyrus): Order.__init__")

    @property
    def order_id(self) -> int:
        raise NotImplementedError("TODO(Cyrus): return self._order_id")

    @property
    def ticker(self) -> str:
        raise NotImplementedError("TODO(Cyrus): return self._ticker")

    @property
    def quantity(self) -> int:
        raise NotImplementedError("TODO(Cyrus): return self._quantity")

    @property
    def side(self) -> str:
        raise NotImplementedError("TODO(Cyrus): return self._side")

    @property
    def status(self) -> str:
        """"PENDING", "FILLED", or "CANCELLED"."""
        raise NotImplementedError("TODO(Cyrus): return self._status")

    def mark_filled(self) -> None:
        raise NotImplementedError("TODO(Cyrus): set status to 'FILLED'")

    def cancel(self) -> None:
        raise NotImplementedError("TODO(Cyrus): set status to 'CANCELLED'")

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
        raise NotImplementedError("TODO(Cyrus): return 'Market'")

    def can_fill(self, price: float) -> bool:
        raise NotImplementedError("TODO(Cyrus): always True")


class LimitOrder(Order):
    """BUY only at limit_price or lower. SELL only at limit_price or higher."""

    def __init__(self, ticker: str, quantity: int, side: str, limit_price: float):
        """TODO(Cyrus): super().__init__(...), raise ValueError if limit_price <= 0, store self._limit_price."""
        raise NotImplementedError("TODO(Cyrus): LimitOrder.__init__")

    @property
    def limit_price(self) -> float:
        raise NotImplementedError("TODO(Cyrus): return self._limit_price")

    def order_type(self) -> str:
        raise NotImplementedError("TODO(Cyrus): return 'Limit'")

    def can_fill(self, price: float) -> bool:
        """BUY: price <= limit.  SELL: price >= limit."""
        raise NotImplementedError("TODO(Cyrus): LimitOrder.can_fill")


class StopLossOrder(Order):
    """Always a SELL. Fills once the price drops to stop_price or lower."""

    def __init__(self, ticker: str, quantity: int, stop_price: float):
        """TODO(Cyrus): super().__init__(ticker, quantity, "SELL"), raise ValueError if stop_price <= 0, store self._stop_price."""
        raise NotImplementedError("TODO(Cyrus): StopLossOrder.__init__")

    @property
    def stop_price(self) -> float:
        raise NotImplementedError("TODO(Cyrus): return self._stop_price")

    def order_type(self) -> str:
        raise NotImplementedError("TODO(Cyrus): return 'Stop-Loss'")

    def can_fill(self, price: float) -> bool:
        """price <= stop."""
        raise NotImplementedError("TODO(Cyrus): StopLossOrder.can_fill")
