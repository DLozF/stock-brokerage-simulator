"""
PART D: Streamlit UI and integration
OWNER:  Jose
FILE:   app.py

Run it:   streamlit run app.py

You can build the page layout right away. Sections will start working as
Diego (market), Cyrus (orders/broker), and Jacob (accounts) push their code.

------------------------------------------------------------------
CHEAT SHEET: everything you need from the other three parts
------------------------------------------------------------------
Market (Diego), all class-level, never create a Market object:
    Market.load_default_assets(use_yfinance=True)   # call ONCE at startup
    Market.all_assets()        -> list of Asset (.ticker .name .price .asset_type() .get_risk_level())
    Market.get_price("AAPL")   -> float
    Market.get_history("AAPL") -> list of prices (for st.line_chart)
    Market.simulate_tick()     # move every price one step
    Market.tick_count()        -> int

Orders (Cyrus):
    MarketOrder(ticker, qty, side)                  side = "BUY" or "SELL"
    LimitOrder(ticker, qty, side, limit_price)
    StopLossOrder(ticker, qty, stop_price)          always a SELL
    str(order) gives a readable one-line summary; order.status

Broker (Cyrus):
    broker = Broker()
    broker.submit(order)                 # raises ValueError for a fake ticker / bad input
    broker.process_orders(account)       -> list of Transactions that just filled
    broker.pending_orders()              -> list of Orders still waiting
    broker.cancel(order_id)              -> True/False

Accounts (Jacob):
    trader = Trader("Player", 100_000)
    acct = trader.account
    acct.cash, acct.portfolio.market_value(), acct.total_value()
    acct.portfolio.positions()  -> list of Position; p.to_dict(Market.get_price(p.ticker)) for a table row
    acct.history()              -> list of Transaction; t.to_dict() for a table row
------------------------------------------------------------------
"""
import pandas as pd
import streamlit as st

from sim.accounts import Trader
from sim.broker import Broker
from sim.market import Market
from sim.orders import LimitOrder, MarketOrder, StopLossOrder

st.set_page_config(page_title="Stock Brokerage Simulator", layout="wide")


def init_state():
    """
    Streamlit reruns this whole file on every click, so anything that must
    survive a click goes in st.session_state.

    TODO(Jose): only if "trader" is NOT already in st.session_state:
      - Market.load_default_assets(use_yfinance=True)
      - st.session_state.trader = Trader("Player", 100_000)
      - st.session_state.broker = Broker()
      - st.session_state.messages = []      # "Filled: ..." notes to show the user
    """
    pass


def advance(n: int):
    """
    TODO(Jose): repeat n times:
      - Market.simulate_tick()
      - filled = broker.process_orders(account)
      - add a message for each filled Transaction (tx.side, tx.quantity, tx.ticker, tx.price)
    """
    pass


init_state()

# ---------------- Sidebar: market clock ----------------
# TODO(Jose):
#   - show "Tick: N"  (Market.tick_count())
#   - button "Next tick"            -> advance(1)
#   - button "Fast forward 10 ticks" -> advance(10)
#   - button "Reset game"           -> st.session_state.clear(); st.rerun()

# ---------------- Header: 3 metrics ----------------
st.title("Stock Brokerage Simulator")
# TODO(Jose): st.columns(3) with st.metric for Cash, Holdings (portfolio.market_value()),
#             and Total value (show the change from $100,000 as the delta)
# TODO(Jose): show the last 5 messages with st.success

# ---------------- Market table + chart (left) / order form (right) ----------------
# TODO(Jose): left column
#   - st.dataframe of every asset: Ticker, Name, Type, Risk, Price   (hide_index=True)
#   - st.selectbox to pick a ticker, then st.line_chart(Market.get_history(ticker))
#
# TODO(Jose): right column, inside st.form("order"):
#   - ticker selectbox, order type radio (Market / Limit / Stop-Loss), side radio (BUY / SELL)
#   - quantity number_input (min 1), limit/stop price number_input (default = current price)
#   - on submit: build the right Order type, broker.submit(order), broker.process_orders(acct)
#       filled    -> add a "Filled: ..." message
#       CANCELLED -> st.error("not enough cash or shares")
#       still PENDING -> st.info
#     wrap it in try/except ValueError and show st.error(str(e))
#     then st.rerun() so the numbers refresh

# ---------------- Pending orders ----------------
# TODO(Jose): list broker.pending_orders(); each row gets a "Cancel" button
#             (key=f"cancel{order.order_id}") that calls broker.cancel(order.order_id)

# ---------------- Portfolio ----------------
# TODO(Jose): st.dataframe of p.to_dict(Market.get_price(p.ticker)) for every position
#             (or st.caption("No positions yet."))

# ---------------- Transaction history ----------------
# TODO(Jose): st.dataframe of t.to_dict() for every transaction, newest first
#             (or st.caption("No trades yet."))
