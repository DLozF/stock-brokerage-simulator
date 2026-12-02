"""
Smoke tests for the whole project.

Run from the repo root:
    python tests/smoke_test.py

Each person's section runs on its own, so a TODO in someone else's
file won't hide whether YOUR part works. Goal: every line says PASS.
"""
import os
import sys
import traceback

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sim.market import Market, Asset, Stock, ETF
from sim.orders import Order, MarketOrder, LimitOrder, StopLossOrder
from sim.broker import Broker
from sim.portfolio import Position, Portfolio, Transaction
from sim.accounts import Account, CashAccount, Trader

results = []


def check(owner, name, fn):
    try:
        fn()
        results.append((owner, name, "PASS", ""))
    except NotImplementedError as e:
        results.append((owner, name, "TODO", str(e)))
    except Exception as e:
        results.append((owner, name, "FAIL", f"{type(e).__name__}: {e}"))
        if "-v" in sys.argv:
            traceback.print_exc()


def raises(exc, fn):
    try:
        fn()
    except exc:
        return True
    return False


# ---------------- Part A: Diego (market.py) ----------------
def a_load_market():
    Market.load_default_assets(use_yfinance=False)
    assert len(Market.all_assets()) == len(Market.DEFAULT_UNIVERSE)
    assert Market.get_price("AAPL") == 230.00
    assert isinstance(Market.get_asset("AAPL"), Stock)
    assert isinstance(Market.get_asset("SPY"), ETF)


def a_abstract_asset():
    assert raises(TypeError, lambda: Asset("X", "X", 10))


def a_polymorphic_risk():
    assert Market.get_asset("AAPL").get_risk_level() == "High"
    assert Market.get_asset("SPY").get_risk_level() == "Medium"


def a_unknown_ticker():
    assert raises(ValueError, lambda: Market.get_price("FAKE"))


def a_tick():
    Market.load_default_assets(use_yfinance=False)
    before = Market.tick_count()
    Market.simulate_tick()
    assert Market.tick_count() == before + 1
    assert len(Market.get_history("AAPL")) == 2
    assert Market.get_price("AAPL") > 0


def a_price_read_only():
    assert raises(AttributeError, lambda: setattr(Market.get_asset("AAPL"), "price", 1))


check("Diego", "load default assets (fallback prices)", a_load_market)
check("Diego", "Asset is abstract", a_abstract_asset)
check("Diego", "Stock vs ETF risk level", a_polymorphic_risk)
check("Diego", "unknown ticker raises ValueError", a_unknown_ticker)
check("Diego", "simulate_tick moves prices + history", a_tick)
check("Diego", "price is read-only from outside", a_price_read_only)


# ---------------- Part B: Cyrus (orders.py, broker.py) ----------------
def b_order_abstract():
    assert raises(TypeError, lambda: Order("AAPL", 1, "BUY"))


def b_market_order():
    o = MarketOrder("aapl", 5, "buy")
    assert o.ticker == "AAPL" and o.side == "BUY" and o.status == "PENDING"
    assert o.can_fill(1) and o.can_fill(10_000)


def b_limit_order():
    buy = LimitOrder("AAPL", 1, "BUY", 100)
    assert buy.can_fill(99) and buy.can_fill(100) and not buy.can_fill(101)
    sell = LimitOrder("AAPL", 1, "SELL", 100)
    assert sell.can_fill(101) and not sell.can_fill(99)


def b_stop_loss():
    o = StopLossOrder("AAPL", 1, 90)
    assert o.side == "SELL"
    assert o.can_fill(89) and not o.can_fill(91)


def b_ids_static():
    a, b = MarketOrder("AAPL", 1, "BUY"), MarketOrder("AAPL", 1, "BUY")
    assert b.order_id == a.order_id + 1


def b_bad_input():
    assert raises(ValueError, lambda: MarketOrder("AAPL", 0, "BUY"))
    assert raises(ValueError, lambda: MarketOrder("AAPL", 1, "HOLD"))


def b_commission():
    assert Broker.calculate_commission(1, 10) == 1.00          # minimum fee
    assert Broker.calculate_commission(100, 500) == 50.00      # 0.1% of $50,000


check("Cyrus", "Order is abstract", b_order_abstract)
check("Cyrus", "MarketOrder always fills", b_market_order)
check("Cyrus", "LimitOrder fill rules", b_limit_order)
check("Cyrus", "StopLossOrder fill rules", b_stop_loss)
check("Cyrus", "order ids count up (static)", b_ids_static)
check("Cyrus", "bad quantity / side raise ValueError", b_bad_input)
check("Cyrus", "commission math", b_commission)


# ---------------- Part C: Jacob (portfolio.py, accounts.py) ----------------
def c_position_avg_cost():
    p = Position("AAPL")
    p.add(10, 100)
    p.add(10, 110)
    assert p.shares == 20 and round(p.avg_cost, 2) == 105.00
    assert p.unrealized_pnl(120) == 300.00
    p.remove(20)
    assert p.shares == 0
    assert raises(ValueError, lambda: p.remove(1))


def c_portfolio():
    pf = Portfolio()
    pf.add("AAPL", 5, 100)
    assert pf.get_position("AAPL").shares == 5
    assert raises(ValueError, lambda: pf.remove("AAPL", 6))
    pf.remove("AAPL", 5)
    assert pf.get_position("AAPL") is None


def c_account_abstract():
    assert raises(TypeError, lambda: Account("X", 100))


def c_encapsulation():
    acct = CashAccount("Test", 1000)
    acct.deposit(500)
    assert acct.cash == 1500
    assert raises(ValueError, lambda: acct.withdraw(5000))
    assert raises(ValueError, lambda: acct.deposit(-5))
    assert raises(AttributeError, lambda: setattr(acct, "cash", 1_000_000))


def c_buy_sell():
    acct = CashAccount("Test", 1000)
    tx = acct.buy("AAPL", 5, 100, 1)
    assert acct.cash == 499 and tx.total == 501
    assert raises(ValueError, lambda: acct.buy("AAPL", 100, 100, 1))   # can't afford
    acct.sell("AAPL", 5, 110, 1)
    assert acct.cash == 499 + 549
    assert len(acct.history()) == 2


def c_trader():
    t = Trader("Diego", 50_000)
    assert t.account.cash == 50_000 and t.account.account_type() == "Cash"


check("Jacob", "Position average cost + P&L", c_position_avg_cost)
check("Jacob", "Portfolio add/remove", c_portfolio)
check("Jacob", "Account is abstract", c_account_abstract)
check("Jacob", "cash is private (encapsulation)", c_encapsulation)
check("Jacob", "buy and sell update cash + history", c_buy_sell)
check("Jacob", "Trader starts with a CashAccount", c_trader)


# ---------------- Everyone: full flow (needs A + B + C) ----------------
def full_flow():
    Market.load_default_assets(use_yfinance=False)
    trader = Trader("Demo", 100_000)
    broker = Broker()
    acct = trader.account

    broker.submit(MarketOrder("AAPL", 10, "BUY"))
    filled = broker.process_orders(acct)
    assert len(filled) == 1
    assert acct.portfolio.get_position("AAPL").shares == 10
    assert acct.cash < 100_000

    broker.submit(LimitOrder("AAPL", 10, "SELL", 1_000_000))   # never fills
    broker.process_orders(acct)
    assert len(broker.pending_orders()) == 1
    assert broker.cancel(broker.pending_orders()[0].order_id)
    assert broker.pending_orders() == []

    broker.submit(MarketOrder("TSLA", 10_000, "BUY"))           # can't afford: cancelled
    assert broker.process_orders(acct) == []
    assert broker.pending_orders() == []

    for _ in range(5):
        Market.simulate_tick()
        broker.process_orders(acct)
    assert acct.total_value() > 0


check("Everyone", "market order -> limit -> cancel -> ticks", full_flow)


# ---------------- Report ----------------
width = max(len(n) for _, n, _, _ in results)
for owner, name, status, msg in results:
    line = f"[{status}] {owner:<8} {name:<{width}}"
    if msg and status != "PASS":
        line += f"   {msg}"
    print(line)
passed = sum(1 for r in results if r[2] == "PASS")
print(f"\n{passed}/{len(results)} passing")
