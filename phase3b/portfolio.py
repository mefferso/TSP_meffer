"""Frozen monthly C/S portfolio experiment using the accepted simulator."""

import numpy as np
import pandas as pd

from study import require_development, simulate

from .predictive import finite, positive, weak_momentum


NEUTRAL = np.array([0.5, 0.5, 0, 0])
C_ONLY = np.array([1, 0, 0, 0])
S_ONLY = np.array([0, 1, 0, 0])
PRIMARY_START = "2008-01-01"


def orders_for(dates, s_weight):
    s_weight = np.asarray(s_weight)
    return pd.DataFrame(
        {"C": 1 - s_weight, "S": s_weight, "I": 0, "G": 0}, index=dates
    )


def book(nav, initial, orders, delay):
    ledger = simulate(nav, initial, orders, delay=delay)
    dates = nav.index
    request_origins = dates.get_indexer(orders.index)
    if (request_origins < 0).any():
        raise ValueError("order outside simulator calendar")
    queued = dict(zip(request_origins + delay, orders.S, strict=True))
    weight = np.empty(len(nav))
    weight[0] = initial[1]
    traded = ledger.trades.to_numpy(dtype=bool)
    blocked = ledger.blocked.to_numpy(dtype=bool)
    ratios = nav.S.to_numpy()[1:] / nav.S.to_numpy()[:-1]
    portfolio_ratios = 1 + ledger["return"].to_numpy()
    turnover = np.zeros(len(nav))
    for i in range(1, len(nav)):
        before_trade = weight[i - 1] * ratios[i - 1] / portfolio_ratios[i]
        weight[i] = queued[i] if traded[i] else before_trade
        # C and S are the only assets, so half the L1 trade is |change in S|.
        turnover[i] = abs(weight[i] - before_trade) if traded[i] else 0.0
    requests = []
    for origin in request_origins:
        fill = origin + delay
        if fill >= len(nav):
            requests.append((dates[origin], "out_of_range", None))
            continue
        status = "filled" if traded[fill] else "blocked" if blocked[fill] else "no_op"
        requests.append((dates[fill], status, delay))
    return ledger.assign(
        opening_s=pd.Series(weight, index=dates).shift(1),
        turnover=turnover,
    ), requests


def matched_orders(candidate, origins):
    target_by_year = {}
    for year in origins.year.unique():
        until_prior_end = candidate.loc[candidate.index.year < year, "opening_s"]
        eligible = until_prior_end.iloc[:-5].dropna()
        mean = eligible.mean() if len(eligible) else 0.5
        target_by_year[year] = np.floor(mean * 100 + 0.5) / 100
    orders = orders_for(origins, origins.year.map(target_by_year).to_numpy())
    return orders, target_by_year


def windows(ledger):
    boundary = int(ledger.index.searchsorted(PRIMARY_START))
    if boundary < 2 or boundary >= len(ledger):
        raise ValueError("missing rebasing close")
    return {"initialization": ledger.iloc[:boundary], "primary": ledger.iloc[boundary - 1 :]}


def period_metrics(ledger, positive_months, capture_denominator, requests):
    require_development(ledger.index)
    intervals = ledger.iloc[1:]
    monthly = (1 + intervals["return"]).groupby(intervals.index.to_period("M")).prod()
    rally_gain = monthly.loc[positive_months].prod() - 1
    active = [
        (status, lag)
        for date, status, lag in requests
        if intervals.index[0] <= date <= intervals.index[-1]
        or (date == ledger.index[0] and ledger.index[0].year == 2005)
    ]
    counts = {name: sum(status == name for status, _ in active) for name in (
        "filled", "blocked", "out_of_range", "no_op"
    )}
    posted_lags = [lag for status, lag in active if status == "filled"]
    # The opening row is the rebasing close, outside the period's return intervals.
    wealth_path = ledger.wealth / ledger.wealth.iloc[0]
    rebased_wealth = wealth_path.iloc[-1]
    elapsed_days = (ledger.index[-1] - ledger.index[0]).days
    return {
        "cagr": float(rebased_wealth ** (365.2425 / elapsed_days) - 1),
        "max_drawdown": float((wealth_path / wealth_path.cummax() - 1).min()),
        "terminal_rebased_wealth": float(10000 * rebased_wealth),
        "actual_terminal_wealth": float(ledger.wealth.iloc[-1]),
        "net_return": float(rebased_wealth - 1),
        "rally_capture": finite(rally_gain / capture_denominator) if capture_denominator > 0 else None,
        "rally_months": int(positive_months.sum()),
        "mean_opening_s": float(intervals.opening_s.mean()),
        "submitted": len(active),
        **counts,
        "fills_later_than_next_session": sum(lag > 1 for lag in posted_lags),
        "mean_filled_lag_sessions": float(np.mean(posted_lags)) if posted_lags else None,
        "one_way_turnover": float(intervals.turnover.sum()),
    }


def replay(nav, delay):
    prices = nav.loc["2005":]
    origins = prices.index[~prices.index.to_period("M").duplicated()]
    momentum = weak_momentum(nav).loc[origins].to_numpy()
    candidate_orders = orders_for(origins, np.where(momentum, 0.4, 0.6))
    candidate, candidates = book(prices, NEUTRAL, candidate_orders, delay)
    match, targets = matched_orders(candidate, origins)
    empty = orders_for(origins[:0], np.array([]))
    fixed = orders_for(origins, np.repeat(0.5, len(origins)))
    books = {
        "tilt": (candidate, candidates),
        "monthly_50_50": book(prices, NEUTRAL, fixed, delay),
        "exposure_match": book(prices, NEUTRAL, match, delay),
        "c_buy_hold": book(prices, C_ONLY, empty, delay),
        "s_buy_hold": book(prices, S_ONLY, empty, delay),
    }
    results = {"matched_annual_s_targets": {int(year): float(target) for year, target in targets.items()}}
    curves = {}
    fixed_windows = windows(books["monthly_50_50"][0])
    for period, benchmark in fixed_windows.items():
        benchmark_returns = benchmark["return"].iloc[1:]
        monthly = (1 + benchmark_returns).groupby(benchmark_returns.index.to_period("M")).prod()
        positive_months = monthly > 1
        denominator = monthly[positive_months].prod() - 1
        results[period] = {}
        for name, (ledger, requests) in books.items():
            selected = windows(ledger)[period]
            results[period][name] = period_metrics(selected, positive_months, denominator, requests)
            if period == "primary":
                is_month_end = ~selected.index.to_period("M").duplicated(keep="last")
                is_month_end[0] = True
                curves[name] = (10000 * selected.wealth / selected.wealth.iloc[0])[is_month_end]
    return results, pd.DataFrame(curves), books


def growth_interval(candidate, control, draws=9999):
    a = windows(candidate)["primary"]["return"]
    b = windows(control)["primary"]["return"]
    years = (a.index[-1] - a.index[0]).days / 365.2425
    gains = np.log1p(a.iloc[1:].to_numpy()) - np.log1p(b.iloc[1:].to_numpy())
    n = len(gains)
    rng = np.random.default_rng(31031)
    starts = rng.integers(n, size=(draws, (n + 62) // 63))
    cyclic = np.r_[0.0, np.cumsum(np.tile(gains, 2))]
    lengths = np.minimum(63, n - 63 * np.arange(starts.shape[1]))
    annual = (cyclic[starts + lengths] - cyclic[starts]).sum(axis=1) / years
    return {
        "estimate": float(gains.sum() / years),
        "bounds": np.quantile(annual, [0.025, 0.975]).tolist(),
        "draws": draws,
    }


def evaluate(nav):
    primary, curves, books = replay(nav, 1)
    delayed, delayed_curves, _ = replay(nav, 2)
    interval = growth_interval(books["tilt"][0], books["exposure_match"][0])
    gains = {}
    for label, replay_results in (("primary", primary), ("extra_session", delayed)):
        period = replay_results["primary"]
        gains[label] = {
            name: period["tilt"]["cagr"] - period[name]["cagr"]
            for name in ("monthly_50_50", "exposure_match")
        }
        replay_results["mean_s_exposure_gap"] = (
            period["tilt"]["mean_opening_s"] - period["exposure_match"]["mean_opening_s"]
        )
    base = primary["primary"]
    rally = base["tilt"]["rally_capture"]
    gates = {
        "50_50_cagr_floor": gains["primary"]["monthly_50_50"] >= 0.0025,
        "exposure_match_positive": positive(gains["primary"]["exposure_match"]),
        "paired_lower_positive": positive(interval["bounds"][0]),
        "drawdown": base["tilt"]["max_drawdown"] >= base["monthly_50_50"]["max_drawdown"] - 0.02,
        "rally_capture": rally is not None and rally >= 0.95,
        "extra_delay_both_positive": all(map(positive, gains["extra_session"].values())),
    }
    return {
        "primary": primary,
        "extra_session": delayed,
        "cagr_advantages": gains,
        "annualized_log_growth": interval,
        "gates": gates,
        "disposition": "inconclusive" if rally is None else "pass" if all(gates.values()) else "fail",
    }, {"primary": curves, "extra_session": delayed_curves}
