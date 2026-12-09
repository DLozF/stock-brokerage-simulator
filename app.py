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
    # Initialize the game only once
    if "trader" not in st.session_state:

        # Load market assets
        Market.load_default_assets(use_yfinance=True)

        # Create the player with $100,000
        st.session_state.trader = Trader("Player", 100_000)

        # Create the broker
        st.session_state.broker = Broker()

        # Save trade messages
        st.session_state.messages = []

        # Save order notifications
        st.session_state.notice = None


def advance(n: int):
    """
    TODO(Jose): repeat n times:
      - Market.simulate_tick()
      - filled = broker.process_orders(account)
      - add a message for each filled Transaction (tx.side, tx.quantity, tx.ticker, tx.price)
    """
    # Get the broker and account
    broker = st.session_state.broker
    account = st.session_state.trader.account

    # Repeat for n ticks
    for _ in range(n):

        # Update market prices
        Market.simulate_tick()

        # Process orders
        filled = broker.process_orders(account)

        # Loop through filled trades
        for tx in filled:

            # Save the trade message
            st.session_state.messages.append(
                f"Filled: {tx.side} {tx.quantity} "
                f"{tx.ticker} at ${tx.price:.2f}"
            )


init_state()

# Get the account and broker
acct = st.session_state.trader.account
broker = st.session_state.broker

# ---------------- Sidebar: market clock ----------------
# TODO(Jose):
#   - show "Tick: N"  (Market.tick_count())
#   - button "Next tick"            -> advance(1)
#   - button "Fast forward 10 ticks" -> advance(10)
#   - button "Reset game"           -> st.session_state.clear(); st.rerun()
# Market controls
with st.sidebar:
    st.header("Market Clock")

    # Show current tick
    st.write(f"Tick: {Market.tick_count()}")

    # Advance one tick
    if st.button("Next tick"):
        advance(1)
        st.rerun()

    # Advance ten ticks
    if st.button("Fast forward 10 ticks"):
        advance(10)
        st.rerun()

    st.divider()

    # Reset the game
    if st.button("Reset game"):
        st.session_state.clear()
        st.rerun()

# ---------------- Header: 3 metrics ----------------
st.title("Stock Brokerage Simulator")
# TODO(Jose): st.columns(3) with st.metric for Cash, Holdings (portfolio.market_value()),
#             and Total value (show the change from $100,000 as the delta)
# TODO(Jose): show the last 5 messages with st.success
# Create three columns
col1, col2, col3 = st.columns(3)

# Show cash
col1.metric("Cash", f"${acct.cash:,.2f}")

# Show holdings
col2.metric(
    "Holdings",
    f"${acct.portfolio.market_value():,.2f}"
)

# Calculate total value and profit or loss
total = acct.total_value()
change = total - 100_000

# Show total value and change
col3.metric(
    "Total Value",
    f"${total:,.2f}",
    delta=f"{change:+,.2f} USD"
)

# Show last five trades
for message in st.session_state.messages[-5:]:
    st.success(message)

# Show order notifications
if st.session_state.notice is not None:
    level, message = st.session_state.notice

    if level == "error":
        st.error(message)
    else:
        st.info(message)

    # Clear notification
    st.session_state.notice = None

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
# Create market and order columns
left, right = st.columns(2)

# Get market assets
assets = Market.all_assets()

# Get ticker symbols
tickers = [asset.ticker for asset in assets]

with left:
    st.header("Market")

    # Store asset information
    rows = []

    for asset in assets:
        rows.append({
            "Ticker": asset.ticker,
            "Name": asset.name,
            "Type": asset.asset_type(),
            "Risk": asset.get_risk_level(),
            "Price": asset.price
        })

    # Show market table
    st.dataframe(pd.DataFrame(rows), hide_index=True)

    # Select an asset
    ticker = st.selectbox(
        "Select ticker",
        tickers,
        key="chart_ticker"
    )

    # Show price history
    st.line_chart(Market.get_history(ticker))

with right:
    st.header("Place an Order")

    # Select ticker
    ticker = st.selectbox(
        "Ticker",
        tickers,
        key="order_ticker"
    )

    # Get current price
    current_price = Market.get_price(ticker)

    # Create order form
    with st.form("order"):

        # Select order type
        order_type = st.radio(
            "Order Type",
            ["Market", "Limit", "Stop-Loss"]
        )

        # Select buy or sell
        side = st.radio("Side", ["BUY", "SELL"])

        # Enter quantity
        qty = st.number_input(
            "Quantity",
            min_value=1,
            step=1
        )

        # Enter limit or stop price
        price = st.number_input(
            "Limit / Stop Price",
            min_value=0.01,
            value=float(current_price),
            key=f"price_{ticker}"
        )

        # Submit order
        submitted = st.form_submit_button("Submit Order")

        if submitted:
            try:
                # Create order
                if order_type == "Market":
                    order = MarketOrder(ticker, qty, side)

                elif order_type == "Limit":
                    order = LimitOrder(ticker, qty, side, price)

                else:
                    # Stop-loss orders must be sell orders
                    if side == "BUY":
                        raise ValueError("Stop-loss orders must be SELL orders.")

                    order = StopLossOrder(ticker, qty, price)

                # Send order to broker
                broker.submit(order)

                # Process orders
                filled = broker.process_orders(acct)

                # Save filled trade messages
                for tx in filled:
                    st.session_state.messages.append(
                        f"Filled: {tx.side} {tx.quantity} "
                        f"{tx.ticker} at ${tx.price:.2f}"
                    )

                # Show cancelled order error
                if order.status == "CANCELLED":
                    st.session_state.notice = (
                        "error",
                        "Not enough cash or shares"
                    )

                # Save pending order message
                elif order.status == "PENDING":
                    st.session_state.notice = (
                        "info",
                        "Order is pending"
                    )

            # Handle invalid orders
            except ValueError as e:
                st.session_state.notice = ("error", str(e))

            # Refresh the page
            st.rerun()

# ---------------- Pending orders ----------------
# TODO(Jose): list broker.pending_orders(); each row gets a "Cancel" button
#             (key=f"cancel{order.order_id}") that calls broker.cancel(order.order_id)
st.header("Pending Orders")

# Get pending orders
pending = broker.pending_orders()

# Show pending orders
for order in pending:
    col1, col2 = st.columns([4, 1])

    # Show order details
    col1.write(str(order))

    # Cancel order
    if col2.button("Cancel", key=f"cancel{order.order_id}"):
        broker.cancel(order.order_id)
        st.rerun()

# ---------------- Portfolio ----------------
# TODO(Jose): st.dataframe of p.to_dict(Market.get_price(p.ticker)) for every position
#             (or st.caption("No positions yet."))
st.header("Portfolio")

# Get positions
positions = acct.portfolio.positions()

if positions:
    rows = []

    # Get position details
    for p in positions:
        rows.append(
            p.to_dict(Market.get_price(p.ticker))
        )

    # Show portfolio table
    st.dataframe(pd.DataFrame(rows), hide_index=True)

else:
    # No holdings
    st.caption("No positions yet.")

# ---------------- Transaction history ----------------
# TODO(Jose): st.dataframe of t.to_dict() for every transaction, newest first
#             (or st.caption("No trades yet."))
st.header("Transaction History")

# Get trade history
history = acct.history()

if history:
    rows = []

    # Show newest trades first
    for t in reversed(history):
        rows.append(t.to_dict())

    # Show trade history table
    st.dataframe(pd.DataFrame(rows), hide_index=True)
else:
    # No trades yet
    st.caption("No trades yet.")