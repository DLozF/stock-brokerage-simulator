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
        self._transaction_id = Transaction._next_id
        Transaction._next_id += 1
        self._ticker = ticker.upper()
        self._side = side.upper()
        self._quantity = int(quantity)
        self._price = float(price)
        self._fee = float (fee)
        self._timestamp = datetime.now()

    # TODO(Jacob): read-only properties for each field
    @property
    def transaction_id(self) -> int:
        return self._transaction_id

    @property
    def ticker(self) -> str:
        return self._ticker

    @property
    def side(self) -> str:
        return self._side

    @property
    def quantity(self) -> int:
        return self._quantity

    @property
    def price(self) -> float:
        return self._price

    @property
    def fee(self) -> float:
        return self._fee

    @property
    def timestamp(self) -> datetime:
        return self._timestamp

    @property
    def total(self) -> float:
        """BUY: quantity * price + fee.  SELL: quantity * price - fee.  Round to 2."""
        gross = self.quantity * self.price
        if self.side == "BUY":
            return round(gross + self.fee, 2)
        if self.side == "SELL":
            return round(gross - self.fee, 2)
        

    def to_dict(self) -> dict:
        """
        For Jose's history table. TODO(Jacob): return
        {"ID", "Time" (HH:MM:SS), "Side", "Ticker", "Qty", "Price", "Fee", "Total"}
        """
        return{
            "ID": self.transaction_id,
            "Time": self.timestamp.strftime("%H:%M:%S"),
            "Side": self.side,
            "Ticker": self.ticker,
            "Qty": self.quantity,
            "Price": round(self.price, 2),
            "Fee": round(self.fee, 2),
            "Total": self.total
        }
        


class Position:
    """How many shares of ONE ticker you own, and what you paid on average."""

    def __init__(self, ticker: str):
        """TODO(Jacob): self._ticker = UPPERCASE, self.__shares = 0, self.__avg_cost = 0.0"""
        self._ticker = ticker.upper()
        self.__shares = 0
        self.__avg_cost = 0.0
       

    @property
    def ticker(self) -> str:
        return self._ticker

    @property
    def shares(self) -> int:
        return self.__shares

    @property
    def avg_cost(self) -> float:
        return round(self.__avg_cost, 2)

    def add(self, quantity: int, price: float) -> None:
        """
        TODO(Jacob): new average = (old shares * old avg + quantity * price) / (old shares + quantity)
        Example: 10 @ $100, then 10 @ $110  ->  20 shares, avg $105
        """
        if quantity <= 0 or price <= 0:
            raise ValueError("Quantity and price must be positive.")
        total_cost = self.__shares * self.__avg_cost + quantity * price
        self.__shares += quantity
        self.__avg_cost = total_cost / self.__shares
        

    def remove(self, quantity: int) -> None:
        """TODO(Jacob): ValueError if quantity > shares. Subtract. If shares hit 0, reset avg to 0."""
        if quantity <= 0:
            raise ValueError("Quantity must be positive.")
        if quantity > self.__shares:
            raise ValueError(f"Not enough shares of {self.ticker} to sell.")
        self.__shares -= quantity
        if self.__shares == 0:
            self.__avg_cost = 0.0
        

    def market_value(self, price: float) -> float:
        """TODO(Jacob): shares * price, rounded to 2."""
        return round(self.__shares * price, 2)  
        

    def unrealized_pnl(self, price: float) -> float:
        """TODO(Jacob): (price - avg_cost) * shares, rounded to 2."""
        return round((price - self.__avg_cost) * self.__shares, 2)
        

    def to_dict(self, price: float) -> dict:
        """For Jose's portfolio table. TODO(Jacob): {"Ticker", "Shares", "Avg Cost", "Price", "Value", "P&L"}"""
        return {
            "Ticker": self._ticker,
            "Shares": self.__shares,
            "Avg Cost": self.avg_cost,
            "Price": round(price, 2),
            "Value": self.market_value(price),
            "P&L": self.unrealized_pnl(price)
        }
    


class Portfolio:
    """All of your positions, one per ticker."""

    def __init__(self):
        """TODO(Jacob): self.__positions = {}   (ticker -> Position)"""
        self.__positions: dict[str, Position] = {}
        

    def add(self, ticker: str, quantity: int, price: float) -> None:
        """TODO(Jacob): create the Position if it doesn't exist, then position.add(quantity, price)."""
        key = ticker.upper()
        if key not in self.__positions:
            self.__positions[key] = Position(key)
        self.__positions[key].add(quantity, price)
        

    def remove(self, ticker: str, quantity: int) -> None:
        """TODO(Jacob): ValueError if you don't own it. position.remove(quantity). Delete it if shares hit 0."""
        key = ticker.upper()
        if key not in self.__positions:
            raise ValueError(f"You don't own any shares of {key}.")
        position = self.__positions[key]
        position.remove(quantity)
        if position.shares == 0:
            del self.__positions[key]
       

    def get_position(self, ticker: str):
        """TODO(Jacob): return the Position, or None if you don't own it."""
        return self.__positions.get(ticker.upper())
     

    def positions(self) -> list:
        """TODO(Jacob): return a list of every Position."""
        return list(self.__positions.values())
      

    def market_value(self) -> float:
        """TODO(Jacob): sum of position.market_value(Market.get_price(position.ticker)), rounded to 2."""
        total = sum(
            pos.market_value(Market.get_price(pos.ticker)) 
            for pos in self.__positions.values()
        )
        return round(total, 2)
    
        
