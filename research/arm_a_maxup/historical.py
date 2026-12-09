"""Run the registered Arm A study against the local minute backtest inputs."""
from __future__ import annotations

import argparse
import itertools
import math
from collections import Counter
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy.stats import fisher_exact

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from scanner.backtest_s1_v4 import SLIPPAGE, net_of
from scanner.option_engine import TICK


PERIODS = ("discovery", "validation")
SPLIT = "2026-01-01"
ENTRY, CHECKPOINT, EARLY_EXIT, BASELINE_EXIT = "09:16", "09:46", "09:47", "15:20"


def load(inputs):
    result = inputs / "data" / "results"
    saved = pd.read_csv(result / "S1_armab_minutes_trades.csv")
    arm_b = saved.query('arm == "B" and variant == "LIVE-CLOSE"')
    overlap = set(zip(arm_b["symbol"], arm_b["entry_date"]))
    saved = saved.query('arm == "A" and variant == "LIVE-CLOSE" and excluded.isna()')
    picks = pd.read_csv(result / "S1_armb_hold_and_nifty_trades.csv")
    picks = picks.query('arm == "A" and variant == "LIVE" and excluded.isna() and expiry >= "2024-10-01"')
    picks = picks[["symbol", "signal_date", "entry_date", "expiry", "strike", "category", "lot"]]
    cohort = picks.merge(
        saved[["symbol", "entry_date", "exit_date", "entry", "exit_price", "max_up_pct", "net_pct"]],
        on=["symbol", "entry_date"], how="left", validate="one_to_one",
    )
    manifest = pd.read_csv(result / "S1_v10_bandarmab2_contracts.csv")
    manifest = manifest.query('side == "CE"').rename(columns={"day0": "signal_date", "from": "entry_date"})
    key = ["symbol", "signal_date", "strike", "expiry", "entry_date"]
    cohort = cohort.merge(manifest[key], on=key, how="left", validate="one_to_one", indicator=True)
    # The minute file omits expiry. Its manifest must identify one contract per raw path key.
    if manifest.duplicated(["symbol", "signal_date", "strike"]).any():
        raise ValueError("The manifest no longer maps a path key to one expiry")
    minutes = pd.read_csv(result / "S1_v10_bandarmab2_minutes.csv", usecols=[
        "symbol", "day0", "side", "strike", "ts", "o", "h", "c", "volume",
    ]).query('side == "CE"')
    minutes["day"] = minutes["ts"].str[:10]
    minutes["time"] = minutes["ts"].str[11:16]
    minutes = minutes.sort_values("ts")
    if minutes.duplicated(["symbol", "day0", "strike", "day", "time"]).any():
        raise ValueError("Duplicate minute timestamps within an option path")
    paths = dict(tuple(minutes.groupby(["symbol", "day0", "strike"], sort=False)))
    calendar = {f.stem[-8:-4] + "-" + f.stem[-4:-2] + "-" + f.stem[-2:]
                for f in (inputs / "data" / "cache").glob("fo_bhavcopy_2*.csv")}
    return cohort, paths, overlap, calendar


def bar_state(path, day, time, col):
    rows = path[(path["day"] == day) & (path["time"] == time)]
    if len(rows) != 1:
        return None, "absent bar"
    row = rows.iloc[0]
    if not row["volume"] > 0:
        return None, "zero or unknown volume"
    price = float(row[col])
    if not np.isfinite(price) or price <= 0:
        return None, "invalid price"
    return price, "traded"


def paired_net(entry, exit_fill, lot, category, multiplier):
    slip = SLIPPAGE.get(category, SLIPPAGE["unknown"])
    charges, slippage, net = net_of(entry, exit_fill, lot, slip)
    return net if multiplier == 1 else round(net - (multiplier - 1) * (charges + slippage), 2)


def audit(cohort, paths, overlap, calendar, stored_fills=False):
    output, coverage, missing_paths = [], Counter(), []
    for _, row in cohort.iterrows():
        period = PERIODS[row.entry_date >= SPLIT]
        def count(name):
            coverage[period, name] += 1

        count("picked")
        if row["_merge"] != "both":
            count("manifest mismatch")
            continue
        path = paths.get((row.symbol, row.signal_date, row.strike))
        if pd.isna(row.exit_date):
            count("no saved baseline exit")
            if path is None:
                count("no saved exit and no contract path")
                missing_paths.append((row.symbol, row.signal_date, row.entry_date, row.expiry, row.strike))
            else:
                _, state = bar_state(path, row.entry_date, ENTRY, "o")
                count(f"no saved exit and 09:16 {state}")
            continue
        count("saved baseline exit")
        if path is None:
            count("no contract path")
            continue
        entry_open, state = bar_state(path, row.entry_date, ENTRY, "o")
        if entry_open is None and not stored_fills:
            count(f"09:16 entry {state}")
            continue
        entry = float(row.entry) if stored_fills else round(entry_open + TICK, 2)
        if not np.isclose(entry, row.entry, atol=0.005):
            raise ValueError(f"{row.symbol} {row.entry_date}: saved entry differs from replay")
        baseline_open, state = bar_state(path, row.exit_date, BASELINE_EXIT, "o")
        if baseline_open is None and not stored_fills:
            count(f"15:20 baseline exit {state}")
            continue
        observed = set(path["day"])
        if any(d not in observed for d in calendar if row.entry_date <= d <= row.exit_date):
            count("missing held session")
            continue
        baseline_fill = float(row.exit_price) if stored_fills else max(0.0, round(baseline_open - TICK, 2))
        timestamps = path["day"] + " " + path["time"]
        start, stop = f"{row.entry_date} {ENTRY}", f"{row.exit_date} {BASELINE_EXIT}"
        valid = path["volume"].gt(0) & path["h"].gt(0) & np.isfinite(path["h"])
        held = valid & timestamps.ge(start) & timestamps.lt(stop)
        cutoff = f"{row.entry_date} {CHECKPOINT}"
        early_peak = path.loc[held & timestamps.le(cutoff), "h"].max()
        later_peak = path.loc[held & timestamps.gt(cutoff), "h"].max()
        peak = max(baseline_open if baseline_open is not None else -math.inf,
                   path.loc[held, "h"].max()) / entry - 1
        threshold = entry * 1.5
        mark, mark_state = bar_state(path, row.entry_date, CHECKPOINT, "c")
        next_open, exit_state = bar_state(path, row.entry_date, EARLY_EXIT, "o")
        pre_hit = early_peak + 1e-9 >= threshold
        eligible = mark is not None and not pre_hit
        trigger = mark is not None and mark < entry
        # Earlier +50% excursions censor the forecast sample only. The exit rule still applies.
        early_fill = max(0.0, round(next_open - TICK, 2)) if trigger and next_open is not None else None
        if mark is None:
            count(f"09:46 checkpoint {mark_state}")
        elif pre_hit:
            count("already +50% by checkpoint")
        if trigger:
            count("early exit triggered")
            if early_fill is None:
                count(f"09:47 early exit {exit_state}")
        if eligible:
            count("checkpoint forecast eligible")
        if early_fill is not None:
            count("early exit paired")
        lot = int(row.lot)
        premium = entry * lot
        result = dict(
            period=period, symbol=row.symbol, signal_date=row.signal_date, entry_date=row.entry_date,
            premium=premium, max_up_pct=peak * 100, saved_max_up_pct=row.max_up_pct,
            cheap=premium <= 4000, checkpoint_eligible=eligible,
            early_strength=mark is not None and mark + 1e-9 >= entry * 1.10,
            later_hit=max(baseline_open if baseline_open is not None else -math.inf, later_peak) + 1e-9 >= threshold,
            paired=early_fill is not None, overlap_b=(row.symbol, row.entry_date) in overlap,
            saved_net_pct=row.net_pct,
        )
        for cost in (1, 2):
            result[f"base{cost}"] = paired_net(entry, baseline_fill, lot, row.category, cost)
            proxy_exit = early_fill if early_fill is not None else baseline_fill
            result[f"rule{cost}"] = paired_net(entry, proxy_exit, lot, row.category, cost)
        output.append(result)
        count("replayed")
    return pd.DataFrame(output), coverage, missing_paths


def distribution(frame, pct_col, net_col):
    pct, net = frame[pct_col], frame[net_col]
    return f"{(pct > 0).mean():.1%} win, {pct.mean():+.2f}% mean, {pct.median():+.2f}% median, ₹{net.sum():,.0f} net"


def describe(frame):
    peak = frame["max_up_pct"]
    hits = " / ".join(f"{(peak >= threshold - 1e-7).mean():.1%}" for threshold in (50, 100, 200))
    out = f"n={len(frame)}, hit +50/+100/+200% {hits}, mean {peak.mean():+.2f}%, median {peak.median():+.2f}%."
    for cost in (1, 2):
        f = frame.assign(pct=frame[f"base{cost}"] / frame["premium"] * 100)
        out += f" Booked {cost}×: {distribution(f, 'pct', f'base{cost}')}."
    return out


def classify(frame, feature, outcome):
    yes, no = frame[frame[feature]], frame[~frame[feature]]
    y, n = int(yes[outcome].sum()), int(no[outcome].sum())
    lift = y / len(yes) - n / len(no) if len(yes) and len(no) else np.nan
    p = fisher_exact([[y, len(yes) - y], [n, len(no) - n]], alternative="greater").pvalue
    return y, len(yes), n, len(no), lift, p


def holm(p_values):
    ordering = np.argsort(p_values)
    adjusted = np.empty(len(p_values))
    running = 0.0
    for rank, position in enumerate(ordering):
        running = max(running, min(1.0, (len(p_values) - rank) * p_values[position]))
        adjusted[position] = running
    return adjusted


def sign_flip(date_sums):
    scores = date_sums.to_numpy()
    observed = scores.sum()
    if len(scores) <= 16:
        hits = sum(np.dot(signs, scores) >= observed - 1e-9
                   for signs in itertools.product((-1, 1), repeat=len(scores)))
        return hits / (2 ** len(scores))
    rng = np.random.default_rng(20261209)
    sims = 99_999
    hits = 0
    for start in range(0, sims, 2_000):
        signs = 2 * rng.integers(0, 2, size=(min(2_000, sims - start), len(scores))) - 1
        hits += np.count_nonzero(signs @ scores >= observed - 1e-9)
    return (hits + 1) / (sims + 1)


def report(frame, coverage):
    lines = ["# Arm A historical replay", "", "See the registered S1_arm_a_maxup_20261209_PREREG.md.",
             "", "## Recorded max up first", ""]
    for period in PERIODS:
        part = frame[frame.period == period]
        lines.append(f"- {period.title()} ({part.entry_date.min()} to {part.entry_date.max()}): "
                     f"{describe(part)} Arm B overlap {part.overlap_b.sum()} of {len(part)}.")
        lines.append(f"  Saved results on these same trades: mean max up {part.saved_max_up_pct.mean():.2f}%, "
                     f"+50% on {(part.saved_max_up_pct >= 50 - 1e-7).mean():.1%}; "
                     f"saved booked mean {part.saved_net_pct.mean():+.2f}%.")
    lines += ["", "## Classification", ""]
    full = frame.assign(hit=frame.max_up_pct >= 50 - 1e-7)
    alternatives = {
        "Entry premium at most ₹4,000": (full, "cheap", "hit"),
        "09:46 mark up at least 10%, future +50% only": (
            full[full.checkpoint_eligible], "early_strength", "later_hit",
        ),
    }
    comparisons = {}
    for name, (source, feature, outcome) in alternatives.items():
        comparisons[name] = {}
        for period in PERIODS:
            result = classify(source[source.period == period], feature, outcome)
            comparisons[name][period] = result
            y, n_y, n, n_n, lift, p = result
            lines.append(f"- {name}, {period}: {y}/{n_y} vs {n}/{n_n}; lift {lift * 100:+.2f} points, "
                         f"one-sided Fisher p={p:.4f}.")
    p_adj = holm([v["validation"][-1] for v in comparisons.values()])
    for (name, values), adj in zip(comparisons.items(), p_adj):
        _, n1, _, n2, lift, _ = values["validation"]
        passed = values["discovery"][-2] > 0 and min(n1, n2) >= 20 and lift >= 0.10 and adj < 0.05
        lines.append(f"- {name}: validation Holm p={adj:.4f}; gate {'passed' if passed else 'failed'}.")
    lines += ["", "## 30-minute weak-mark exit", ""]
    checks = {}
    for period in PERIODS:
        part = frame[frame.period == period]
        measured = part[part.paired].copy()
        checks[period] = []
        for cost in (1, 2):
            d = measured.assign(delta=(measured[f"rule{cost}"] - measured[f"base{cost}"]) / measured.premium * 100)
            date_sums = d.groupby("signal_date")["delta"].sum()
            p = sign_flip(date_sums)
            improvement = d.delta.mean()
            checks[period].append((len(d), improvement, p))
            best_date = date_sums.idxmax() if len(date_sums) else None
            minus_date = d.loc[d.signal_date != best_date, "delta"].mean()
            delta = ((part[f"rule{cost}"] - part[f"base{cost}"]) / part.premium * 100).mean()
            gross = (d[f"rule{cost}"] - d[f"base{cost}"]).sum()
            f = part.assign(rule_pct=part[f"rule{cost}"] / part.premium * 100)
            lines.append(f"- {period.title()}, {cost}× costs: {len(d)} triggered pairs across {len(date_sums)} "
                         f"signal dates. Paired mean {improvement:+.2f} points, median {d.delta.median():+.2f}, "
                         f"date sign-flip p={p:.4f}, impact ₹{gross:,.0f}; "
                         f"without biggest positive-impact date ({best_date}), {minus_date:+.2f} points. "
                         f"All-trades mean change {delta:+.2f} points. "
                         f"All-trades new booked result: {distribution(f, 'rule_pct', f'rule{cost}')}.")
    passed = all(n >= 20 and improvement >= 2 and p < .05 for n, improvement, p in checks["validation"])
    passed &= all(improvement > 0 for _, improvement, _ in checks["discovery"])
    lines += [f"- Exit gate {'passed' if passed else 'failed'}.", "", "## Coverage and method", ""]
    for period in PERIODS:
        counts = ", ".join(f"{name}: {count}" for (p, name), count in sorted(coverage.items()) if p == period)
        lines.append(f"- {period.title()}: {counts}.")
    lines += [
        "",
        "- A/B overlaps contribute once to Arm A. The raw path and manifest match symbol, existing signal date, "
        "monthly expiry, strike and entry date. The raw candle table omits expiry, so the manifest path key must be unique.",
        "- A historical trade must have a saved baseline exit date and traded, positive 09:16 entry open and "
        "15:20 exit open. Maximum uses positive-volume candle highs before the scheduled exit and the exit candle's open "
        "only. A 09:46 mark and 09:47 modeled early exit also require positive volume. Missing early fills keep baseline.",
        "- Baseline holds the previously recorded exit date fixed and reprices it at the 15:20 open minus one tick. "
        "The saved engine chose those dates from its closing bars, so the replay does not recreate live exit decision timing. "
        "Both scenarios use project category slippage (1%, 2% or 3% per side) and its option charges. "
        "The stress case doubles both booked charges and slippage.",
        "- The saved picker used the total entry day's volume and older expiry and quiet-day rules. "
        "Candle highs do not guarantee a sellable bid. Excluded contracts may bias the comparison. "
        "The historical periods have already been studied and do not establish a prospective edge.",
    ]
    return "\n".join(lines) + "\n"


def sensitivity(frame):
    lines = ["", "## Saved-fill sensitivity", "",
             "This check accepts the historical file's 09:16 entry and saved closing exit fills, including synthetic "
             "zero-volume bars. It keeps the 15:20 cutoff for peak measurement and still requires positive volume at "
             "09:46 and 09:47. It trades stricter execution plausibility for wider coverage.", ""]
    for period in PERIODS:
        part = frame[frame.period == period]
        lines.append(f"- {period.title()}: {describe(part)}")
        for cost in (1, 2):
            d = part[part.paired].copy()
            d["delta"] = (d[f"rule{cost}"] - d[f"base{cost}"]) / d.premium * 100
            p = sign_flip(d.groupby("signal_date")["delta"].sum())
            lines.append(f"  Early-exit comparison at {cost}× costs: n={len(d)}, "
                         f"paired mean {d.delta.mean():+.2f} points, date sign-flip p={p:.5f}.")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    inputs = load(args.inputs)
    frame, counts, missing_paths = audit(*inputs)
    wider, _, _ = audit(*inputs, stored_fills=True)
    missing = ["", "## Completely missing contract paths", ""]
    for symbol, signal, entry, expiry, strike in missing_paths:
        missing.append(f"- {symbol}, signal {signal}, entry {entry}, expiry {expiry}, {strike:g} call.")
    missing.extend([
        "",
        "Only the missing raw paths are straightforward backfill candidates. An absent 09:16 bar is ambiguous "
        "between missing archive data and no trades at that minute. Present zero-volume bars cannot establish the "
        "registered traded-bar fill. Re-fetching the same provider does not create quotes or liquidity.",
    ])
    args.report.write_text(report(frame, counts) + sensitivity(wider) + "\n".join(missing) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
