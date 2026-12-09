"""
PART B: The broker
OWNER:  Cyrus
FILE:   sim/broker.py

The Broker holds pending orders and fills them when they can fill.

OOP concepts this file shows:
  - Polymorphism:  process_orders() calls order.can_fill(price) on a list of
                   MIXED order types. Same call, different behavior.
  - Static:        COMMISSION_RATE / MIN_COMMISSION + @staticmethod calculate_commission
  - Encapsulation: the pending list is private (self.__pending)

Uses:  Market.get_price(ticker)                  (Diego)
       account.buy(...) / account.sell(...)      (Jacob)  both return a Transaction
"""
from __future__ import annotations

from sim.market import Market


class Broker:
    COMMISSION_RATE = 0.001   # 0.1% of the trade
    MIN_COMMISSION = 1.00     # but never less than $1

    def __init__(self):
        """TODO(Cyrus): self.__pending = []  (private list of Order objects)"""
        self.__pending = []

    @staticmethod
    def calculate_commission(quantity: int, price: float) -> float:
        """TODO(Cyrus): return round(max(Broker.MIN_COMMISSION, quantity * price * Broker.COMMISSION_RATE), 2)"""
        return round(max(Broker.MIN_COMMISSION, quantity * price * Broker.COMMISSION_RATE), 2)
    def submit(self, order) -> None:
        """TODO(Cyrus): call Market.get_asset(order.ticker) (raises if the ticker is fake), then append to the pending list."""
        Market.get_asset(order.ticker)
        self.__pending.append(order)


    def cancel(self, order_id: int) -> bool:
        """TODO(Cyrus): find the pending order with that id, call order.cancel(), remove it, return True. Return False if not found."""
        for x in self.__pending:
            if x.id == order_id:
                x.cancel()
                self.__pending.remove(x)
                return True
        return False


    def pending_orders(self) -> list:
        """TODO(Cyrus): return a COPY of the pending list."""
        return self.__pending.copy()

    def process_orders(self, account) -> list:
        """
        TODO(Cyrus): try to fill every pending order. Return the list of Transactions that filled.

        for order in a COPY of the pending list:
            price = Market.get_price(order.ticker)
            if not order.can_fill(price): skip it (stays pending)     <- polymorphism
            fee = self.calculate_commission(order.quantity, price)
            try:
                BUY  -> tx = account.buy(order.ticker, order.quantity, price, fee)
                SELL -> tx = account.sell(order.ticker, order.quantity, price, fee)
            except ValueError:            (not enough cash or shares)
                order.cancel(), remove it from pending, skip to the next order
            order.mark_filled(), remove it from pending, add tx to the result list
        """
        result = []
        for order in self.pending_orders():
            price = Market.get_price(order.ticker)
            if not order.can_fill(price):
                continue
            fee = self.calculate_commission(order.quantity, price)
            try: 
                if order.order_type == "BUY":
                    tx = account.buy(order.ticker, order.quantity, price, fee)
                elif order.order_type == "SELL":
                    tx = account.sell(order.ticker, order.quantity, price, fee)
                else:
                    continue
            except ValueError:
                order.cancel()
                self.__pending.remove(order)
                continue
            order.mark_filled()
            self.__pending.remove(order)
            result.append(tx)
        return result
            


