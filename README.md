# Stock Brokerage Simulator

OOP final project. Python + Streamlit. Users start with $100,000 of fake cash, trade stocks and ETFs while prices move, and track their portfolio.

## Who owns what

| Person | Part | Files | Done when |
|---|---|---|---|
| **Diego** | A. Market and assets | `sim/market.py` | All "Diego" tests PASS |
| **Cyrus** | B. Orders and broker | `sim/orders.py`, `sim/broker.py` | All "Cyrus" tests PASS |
| **Jacob** | C. Accounts and portfolio | `sim/portfolio.py`, `sim/accounts.py` | All "Jacob" tests PASS |
| **Jose** | D. Streamlit UI | `app.py` | `streamlit run app.py` works start to finish |

**Only edit your own files.** If you need something changed in someone else's file, ask in Discord.

## Setup (once)

```bash
git clone https://github.com/DLozF/stock-brokerage-simulator
cd stock-sim
python -m venv .venv
# Windows:      .venv\Scripts\activate
# Mac / Linux:  source .venv/bin/activate
pip install -r requirements.txt
```

## Your workflow

1. Open your file. Search for `TODO(YourName)`. Every TODO says exactly what to write.
2. Replace each `raise NotImplementedError(...)` with real code.
3. Test your part:
   ```bash
   python tests/smoke_test.py
   ```
   Each line says **PASS**, **TODO** (not written yet), or **FAIL** (written but wrong). Lines for other people's parts will say TODO until they push. That's fine. Only your lines matter. Add `-v` to see the full error for a FAIL.
4. Push:
   ```bash
   git pull
   git add <your files>
   git commit -m "Market: simulate_tick done"
   git push
   ```
   Pull before you push, every time. Since nobody edits anyone else's files, there shouldn't be merge conflicts.

## Rules

- **Don't rename** any class, method, or parameter. Other people's code calls them by name.
- **Don't change the tests** to make them pass. Fix the code.
- **Write your own code.** "Code you didn't write does NOT count" for the OOP slides, and you have to be able to explain it.
- **Push at least once a day**, even if it's half done (as long as it doesn't crash on import).
- **Feature freeze: end of Fri, Dec 5.** After that, bug fixes only.

## Schedule

| When | What |
|---|---|
| Wed Dec 2 | Everyone starts. Diego finishes `market.py` first (everyone depends on `Market.get_price`) |
| Wed Dec 2 to Thu Dec 4 | Code your part until your tests PASS |
| Fri Dec 5 | Jose wires everything into Streamlit, all 20 tests PASS, feature freeze at night |
| Sat Dec 6 | Slides done, backup demo video recorded, everyone sends their code snippet to Diego |
| Week of Dec 7 | Present |

## Daily update (post in Discord by 10 PM)

```
Name:
Done today:
Tests passing (mine): x / y
Blocked on:
```

## OOP concepts: where each one lives

| Concept | Where | Slide by |
|---|---|---|
| Classes & Objects | `Position`, `Portfolio`, `Transaction`, `Trader` | Jacob |
| Static | `Market` class-level state, `Broker.COMMISSION_RATE` + `calculate_commission()`, `_next_id` counters | Diego |
| Encapsulation | `Account.__cash`, only changed by `deposit()` / `withdraw()` | Jacob |
| Inheritance | `Asset` to `Stock`/`ETF`, `Order` to 3 order types, `Account` to `CashAccount` | Jacob |
| Polymorphism | `Broker.process_orders()` calls `order.can_fill(price)` on mixed order types | Cyrus |
| Abstraction | `Asset`, `Order`, `Account` are `ABC`s with `@abstractmethod` | Diego |

UML visibility: `name` = public (+), `_name` = protected (#), `__name` = private (-).

## Decisions (final)

- UI: **Streamlit**
- Prices: **yfinance for starting prices only**, then simulated. Hardcoded fallback prices if yfinance fails.
- **Margin account cut.** Cash account only.
