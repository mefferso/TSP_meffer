"""Independent adversarial checks of Codex Phase 1 engine (study.py @ 4efa032).
All scenarios synthetic. Calendar dates are either pre-2022 (development era)
or, for the quarantine-rejection check only, synthetic dates >= 2022 with
fabricated flat prices -- no real post-2021 market data is used anywhere.
Expected values below were derived by hand, not from the engine.
"""
import numpy as np
import pandas as pd
import sys
sys.path.insert(0, ".")
from study import simulate, metrics, allowed, G

C, S, I = np.eye(4)[0], np.eye(4)[1], np.eye(4)[2]
fails = []
def check(name, cond, detail=""):
    print(("PASS" if cond else "FAIL"), name, detail)
    if not cond:
        fails.append(name)

def frame(start, periods, c=1.0):
    return pd.DataFrame(1.0, index=pd.bdate_range(start, periods=periods),
                        columns=list("CSIG"))

def orders(p, *targets):
    return pd.DataFrame(targets, index=p.index[:len(targets)], columns=p.columns)

# 1. Flat market, buy & hold C: wealth constant, all risk metrics zero/NaN-free
p = frame("2021-01-04", 20)
log = simulate(p, C, orders(p))
m = metrics(log)
check("flat wealth", log.wealth.iloc[-1] == 10000 and m["CAGR"] == 0)

# 2. C doubles daily for 3 days then flat; start G, order to C on day0, delay=1
# Hand calc: trade posts day1 close. Day1 return earned by G (flat G) = 0.
# Days 2,3 in C: C price 1,2,4,8 -> wealth 10000 * (8/2) = 40000? C at day1 close=2,
# day2=4, day3=8 => x4 => 40000.
p = frame("2021-01-04", 4); p["C"] = [1.0, 2.0, 4.0, 8.0]
log = simulate(p, G, orders(p, C), delay=1, capital=10000)
check("delayed entry captures only post-posting returns",
      abs(log.wealth.iloc[-1] - 40000) < 1e-6, f"got {log.wealth.iloc[-1]}")
check("trade posts on day index 1", log.trades.iloc[1] == 1)

# 3. Drift + rebalance math, hand calc:
# Day0: 50/50 C/S, $10000 -> 5000/5000. Day1: C +10%, S -10% -> 5500/4500=10000.
# Order dated day0 target 50/50, delay=1 posts day1 close -> still 5000/5000 after
# rebalance (wealth unchanged 10000). Day2: C +10%, S 0% -> 5500+5000=10500.
p = frame("2021-01-04", 3)
p["C"] = [100.0, 110.0, 121.0]; p["S"] = [100.0, 90.0, 90.0]
init = 0.5 * C + 0.5 * S
log = simulate(p, init, orders(p, init), delay=1, capital=10000)
check("drift+rebalance terminal", abs(log.wealth.iloc[-1] - 10500) < 1e-6,
      f"got {log.wealth.iloc[-1]}")

# 4. Quota exhaustion immediately before a recovery (synthetic, March 2021).
# Prices flat through day4, then C doubles on day5 (the 'recovery').
# Orders: d0 ->S (IFT1), d1 ->I (IFT2), d2 ->C (must BLOCK: quota out, G not up),
# d3 ->G (allowed G-only), d4 ->C (must BLOCK: would decrease G).
# delay=1, so postings are d1..d5. Engine must sit in G through the day5 doubling.
p = frame("2021-03-01", 6); p["C"] = [1, 1, 1, 1, 1, 2.0]
log = simulate(p, C, orders(p, S, I, C, G, C), delay=1, capital=10000)
check("recovery re-entry blocked #1 (d2 order)", log.blocked.iloc[3] == 1,
      f"blocked={log.blocked.tolist()}")
check("G-only move allowed after quota", log.trades.iloc[4] == 1)
check("recovery re-entry blocked #2 (d4 order)", log.blocked.iloc[5] == 1)
check("missed recovery: wealth flat despite C doubling",
      abs(log.wealth.iloc[-1] - 10000) < 1e-6, f"got {log.wealth.iloc[-1]}")

# 5. Posting-month counting: order requested late Jan posts in Feb (delay spans
# month boundary) and must count against FEBRUARY quota, not January.
# Jan 28,29 = Thu,Fri; Feb 1 = Mon. Orders d0->S, d1->I post Feb1,Feb2.
# Then Feb orders ->C and ->S post Feb3,Feb4: Feb count reaches 2 at Feb2 posting,
# so Feb3 posting (C, G not increasing) must block if Feb counting is right.
p = frame("2021-01-28", 6)  # Jan28,29, Feb1,2,3,4
log = simulate(p, C, orders(p, S, I, C, S), delay=2, capital=10000)
check("cross-month posting counts in posting month",
      log.trades.sum() == 2 and log.blocked.sum() >= 1,
      f"trades={log.trades.tolist()} blocked={log.blocked.tolist()}")

# 6. Whole-percentage requirement: TSP reallocations are whole percents.
# A 33.3/33.3/33.4 target is NOT executable in TSP. Engine should reject it.
p = frame("2021-01-04", 5)
try:
    simulate(p, C, orders(p, [0.333, 0.333, 0.334, 0.0]), capital=10000)
    check("whole-percent enforcement", False, "fractional target ACCEPTED (defect)")
except ValueError:
    check("whole-percent enforcement", True)

# 7. Metrics hand-check on a fabricated log (independent formulas).
idx = pd.bdate_range("2021-01-04", periods=5)
rets = pd.Series([0.0, 0.10, -0.05, 0.02, 0.0], index=idx)
log = pd.DataFrame({"return": rets, "wealth": 10000 * (1 + rets).cumprod(),
                    "risk": 1.0, "trades": 0, "blocked": 0, "flow": 0.0}, index=idx)
m = metrics(log)
r = rets.iloc[1:]
exp_sharpe = r.mean() / r.std(ddof=1) * np.sqrt(252)
exp_sortino = r.mean() / np.sqrt((np.minimum(r, 0) ** 2).mean()) * np.sqrt(252)
nav = (1 + rets).cumprod(); exp_dd = (nav / nav.cummax() - 1).min()
years = (idx[-1] - idx[0]).days / 365.2425
exp_cagr = nav.iloc[-1] ** (1 / years) - 1
check("metrics match independent formulas",
      all(abs(m[k] - v) < 1e-12 for k, v in
          [("Sharpe", exp_sharpe), ("Sortino", exp_sortino),
           ("drawdown", exp_dd), ("CAGR", exp_cagr)]))

# 8. Contributions: $500/mo into a flat market, election=C, start C $10000.
# Jan->Feb->Mar first sessions add 500 twice in a 3-month window; returns stay 0,
# terminal = 10000 + flows actually posted inside the window.
p = frame("2021-01-04", 45)  # spans Jan-Mar 2021
log = simulate(p, C, orders(p), monthly=500, election=C, capital=10000)
check("contribution flows additive, CAGR stays 0",
      metrics(log)["CAGR"] == 0 and log.wealth.iloc[-1] == 10000 + log.flow.sum(),
      f"terminal={log.wealth.iloc[-1]} flows={log.flow.sum()}")

# 9. Quarantine: synthetic flat prices dated >= 2022 must be rejected outright.
p = frame("2023-06-05", 5)
try:
    simulate(p, C, orders(p))
    check("quarantine rejection", False, "2023 synthetic prices ACCEPTED (defect)")
except ValueError:
    check("quarantine rejection", True)

# 10. allowed(): post-quota partial transfer C->G allowed; C->S with G up but S
# also up must block (another holding increases).
day = pd.Timestamp("2021-06-01")
check("allowed partial C->G", allowed(day, 2, C, 0.7 * C + 0.3 * G))
check("allowed blocks hidden equity increase",
      not allowed(day, 2, 0.5 * C + 0.5 * G, 0.4 * C + 0.2 * S + 0.4 * G))

print("\nFAILURES:", fails if fails else "none (except any defect checks noted above)")
