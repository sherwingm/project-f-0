"""Read-only replay of the preregistered 75% first-session close exit."""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from scanner.backtest_s1_v4 import SLIPPAGE, net_of
from scanner.option_engine import TICK


def sign_flip_p(rows, column):
    """One-sided test, with a shared sign for all trades on an earnings signal date."""
    totals = rows.groupby("signal_date")[column].sum().to_numpy()
    if not len(totals):
        return None
    observed = totals.sum()
    if len(totals) <= 18:
        codes = np.arange(1 << len(totals))
        directions = 2 * ((codes[:, None] >> np.arange(len(totals))) & 1) - 1
        return float(np.mean(directions @ totals >= observed - 1e-10))
    generator = np.random.default_rng(20261209)
    draws = 200_000
    exceed = 0
    for _ in range(draws // 10_000):
        directions = 2 * generator.integers(0, 2, size=(10_000, len(totals)), dtype=np.int8) - 1
        exceed += np.count_nonzero(directions @ totals >= observed - 1e-10)
    return (int(exceed) + 1) / (draws + 1)


def traded_bar(day, minutes):
    rows = day.loc[day.clock.eq(minutes) & day.volume.gt(0)]
    return rows.iloc[0] if len(rows) == 1 else None


def costs(entry, price, qty, slip):
    charge, slippage, net = net_of(entry, price, qty, slip)
    return net, net - charge - slippage


def replay(path):
    base = pd.read_csv(path / "S1_armab_minutes_trades.csv")
    base = base.loc[base.arm.eq("A") & base.variant.eq("LIVE-CLOSE") & base.excluded.isna()]
    source = pd.read_csv(path / "S1_armb_hold_and_nifty_trades.csv")
    source = source.loc[source.arm.eq("A") & source.variant.eq("LIVE") & source.excluded.isna()]
    contracts = pd.read_csv(path / "S1_v10_bandarmab2_contracts.csv")
    contracts = contracts.loc[contracts.side.eq("CE")]
    keys = ["symbol", "day0", "strike"]
    if contracts.duplicated(keys).any():
        raise ValueError("Minute path cannot identify expiry from an ambiguous contract key")
    source = source.merge(contracts, left_on=["symbol", "signal_date", "strike", "expiry"],
                          right_on=["symbol", "day0", "strike", "expiry"], validate="m:1")
    trades = base.merge(source[["symbol", "entry_date", "signal_date", "strike", "category"]],
                        on=["symbol", "entry_date"], validate="1:1")
    if len(trades) != len(base):
        raise ValueError("An Arm A baseline row has no matching contract")
    bars = pd.read_feather(path / "S1_v10_bandarmab2_minutes.feather")
    bars = bars.loc[bars.side.eq("CE")].copy()
    bars["session"] = bars.ts.str[:10]
    bars["clock"] = bars.ts.str[11:16]
    groups = dict(iter(bars.groupby(keys)))

    rows = []
    for trade in trades.itertuples(index=False):
        record = {"entry_date": trade.entry_date, "signal_date": trade.signal_date, "symbol": trade.symbol,
                  "outcome": "baseline exit on first session", "delta_1x": 0.0, "delta_2x": 0.0,
                  "rupees_1x": 0.0, "rupees_2x": 0.0, "later_50": False, "first_50_surrendered": False}
        rows.append(record)
        if trade.exit_date <= trade.entry_date:
            continue
        group = groups[(trade.symbol, trade.signal_date, trade.strike)]
        day = group.loc[group.session.eq(trade.entry_date)]
        checkpoint = traded_bar(day, "15:19")
        if checkpoint is None or not np.isfinite(checkpoint.c) or checkpoint.c <= 0:
            record["outcome"] = "missing traded 15:19 close"
            continue
        if checkpoint.c > 0.75 * trade.entry:
            record["outcome"] = "above threshold"
            continue
        execution = traded_bar(day, "15:20")
        if execution is None or not np.isfinite(execution.o) or execution.o <= 0:
            record["outcome"] = "missing traded 15:20 open"
            continue
        price = max(0.0, round(float(execution.o) - TICK, 2))
        slip = SLIPPAGE.get(trade.category, SLIPPAGE["unknown"])
        baseline = costs(trade.entry, trade.exit_price, trade.lot, slip)
        variant = costs(trade.entry, price, trade.lot, slip)
        delta_1x, delta_2x = (chosen - original for chosen, original in zip(variant, baseline))
        premium = trade.entry * trade.lot
        threshold = 1.5 * trade.entry
        elapsed = day.loc[day.clock.between("09:16", "15:19"), "h"]
        had_50 = bool(elapsed.ge(threshold).any() or execution.o >= threshold)
        after = group.loc[
            ((group.session > trade.entry_date) | (group.session.eq(trade.entry_date) & group.clock.ge("15:20")))
            & ((group.session < trade.exit_date) | (group.session.eq(trade.exit_date) & group.clock.lt("15:20"))),
            "h",
        ]
        exit_open = group.loc[group.session.eq(trade.exit_date) & group.clock.eq("15:20"), "o"]
        later_50 = bool(after.ge(threshold).any() or exit_open.ge(threshold).any())
        # A presumed exit open that alone equals the level is simultaneously marked as already reached.
        record.update(outcome="triggered", delta_1x=100 * delta_1x / premium, delta_2x=100 * delta_2x / premium,
                      rupees_1x=delta_1x, rupees_2x=delta_2x, later_50=later_50,
                      first_50_surrendered=later_50 and not had_50)
    return pd.DataFrame(rows)


def describe(rows):
    triggered = rows.loc[rows.outcome.eq("triggered")]
    result = {"cohort": len(rows), "observability": rows.outcome.value_counts().to_dict(),
              "triggered_dates": int(triggered.signal_date.nunique()), "later_50": int(triggered.later_50.sum()),
              "first_50_surrendered": int(triggered.first_50_surrendered.sum()),
              "later_50_positions": triggered.loc[triggered.later_50, ["symbol", "entry_date"]].to_dict("records")}
    for scale in ("1x", "2x"):
        column = f"delta_{scale}"
        daily = triggered.groupby("signal_date")[column].sum()
        largest = daily.abs().idxmax() if len(daily) else None
        sensitivity = triggered.loc[triggered.signal_date.ne(largest), column]
        result[scale] = {
            "triggered_mean_delta_points": float(triggered[column].mean()) if len(triggered) else None,
            "portfolio_mean_delta_points": float(rows[column].mean()),
            "net_rupees_delta": float(triggered[f"rupees_{scale}"].sum()),
            "p_one_sided": sign_flip_p(triggered, column),
            "largest_absolute_signal_date": largest,
            "mean_without_largest_date": float(sensitivity.mean()) if len(sensitivity) else None,
        }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True, help="Local project data/results directory")
    args = parser.parse_args()
    rows = replay(args.data)
    discovery = rows.entry_date.lt("2026-01-01")
    print(json.dumps({"discovery": describe(rows.loc[discovery]), "validation": describe(rows.loc[~discovery])},
                     indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
