"""
PART C: Accounts and the trader
OWNER:  Jacob
FILE:   sim/accounts.py

OOP concepts this file shows:
  - Encapsulation: cash is PRIVATE (self.__cash). The only way to change it
                   is deposit() / withdraw(), which validate first.  <- your slide
  - Abstraction:   Account is an abstract base class
  - Inheritance:   CashAccount extends Account
  - Static:        Account._next_id is shared by every account

(MarginAccount was cut to keep scope small.)
"""
from __future__ import annotations

from abc import ABC, abstractmethod

from sim.portfolio import Portfolio, Transaction


class Account(ABC):
    _next_id = 1000   # static

    def __init__(self, owner: str, starting_cash: float):
        """
        TODO(Jacob):
          - ValueError if starting_cash < 0
          - self._account_id = Account._next_id, then add 1
          - self._owner = owner
          - self.__cash = float(starting_cash)       <- private (two underscores)
          - self._portfolio = Portfolio()
          - self._history = []                        <- list of Transactions
        """
        if starting_cash < 0:
            raise ValueError("Starting cash cannot be negative.")

        self._account_id = Account._next_id
        Account._next_id += 1
        self._owner = owner
        self.__cash = float(starting_cash)
        self._portfolio = Portfolio()
        self._history: list[Transaction] = []

    @property
    def account_id(self) -> int:
        return self._account_id

    @property
    def owner(self) -> str:
        return self._owner

    @property
    def cash(self) -> float:
        """Read-only. NO setter, so `account.cash = 1000000` raises AttributeError."""
        return round(self.__cash, 2)

    @property
    def portfolio(self) -> Portfolio:
        return self._portfolio

    def history(self) -> list:
        """TODO(Jacob): return a COPY of self._history."""
        return list(self._history)  

    def deposit(self, amount: float) -> None:
        """TODO(Jacob): ValueError if amount <= 0. Add to self.__cash."""
        if amount <= 0:
            raise ValueError("Deposit amount must be positive.")
        self.__cash += amount

    def withdraw(self, amount: float) -> None:
        """TODO(Jacob): ValueError if amount <= 0 or amount > cash. Subtract from self.__cash."""
        if amount <= 0:
            raise ValueError("Withdrawal amount must be positive.")
        if amount > self.__cash:
            raise ValueError("Insufficient funds.")
        self.__cash -= amount

    @abstractmethod
    def account_type(self) -> str:
        """Return "Cash"."""

    @abstractmethod
    def buying_power(self) -> float:
        """How much this account is allowed to spend."""

    def buy(self, ticker: str, quantity: int, price: float, fee: float) -> Transaction:
        """
        Called by Cyrus's Broker.
        TODO(Jacob):
          cost = quantity * price + fee
          ValueError("Not enough buying power") if cost > self.buying_power()
          self.withdraw(cost)
          self._portfolio.add(ticker, quantity, price)
          create Transaction(ticker, "BUY", quantity, price, fee), add to history, return it
        """
        cost = round(quantity * price + fee, 2)
        if cost > self.buying_power():
            raise ValueError("Not enough buying power.")
        self.withdraw(cost)
        self._portfolio.add(ticker, quantity, price)
        tx = Transaction(ticker, "BUY", quantity, price, fee)
        self._history.append(tx)
        return tx

    def sell(self, ticker: str, quantity: int, price: float, fee: float) -> Transaction:
        """
        Called by Cyrus's Broker.
        TODO(Jacob):
          self._portfolio.remove(ticker, quantity)    (raises ValueError if you don't have the shares)
          proceeds = quantity * price - fee; deposit it if it's > 0
          create Transaction(ticker, "SELL", quantity, price, fee), add to history, return it
        """
        self._portfolio.remove(ticker, quantity)
        proceeds = round(quantity * price - fee, 2)
        if proceeds > 0:
            self.deposit(proceeds)
        tx = Transaction(ticker, "SELL", quantity, price, fee)
        self._history.append(tx)
        return tx

    def total_value(self) -> float:
        """TODO(Jacob): cash + portfolio.market_value(), rounded to 2."""
        return round(self.cash + self._portfolio.market_value(), 2)


class CashAccount(Account):
    def account_type(self) -> str:
        return "Cash"

    def buying_power(self) -> float:
        return self.cash


class Trader:
    """The user. Owns one CashAccount."""

    def __init__(self, name: str, starting_cash: float = 100_000):
        """TODO(Jacob): self._name = name, self._account = CashAccount(name, starting_cash)"""
        self._name = name
        self._account = CashAccount(name, starting_cash)

    @property
    def name(self) -> str:
        return self._name

    @property
    def account(self) -> CashAccount:
        return self._account
