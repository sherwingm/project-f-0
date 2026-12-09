"""Audit S1 Arm A paper trades using read-only copies of the production ledger and bid log."""

from __future__ import annotations

import argparse
import csv
import json
import math
import statistics
from collections import defaultdict
from datetime import datetime, timedelta
from itertools import product
from pathlib import Path


def positive(value) -> bool:
    return isinstance(value, (float, int)) and math.isfinite(value) and value > 0


def pct(price: float, entry: float) -> float:
    return 100 * (price / entry - 1)


def stats(values: list[float]) -> dict:
    if not values:
        return {"n": 0, "mean": None, "median": None}
    return {"n": len(values), "mean": statistics.mean(values), "median": statistics.median(values)}


def read_positions(ledger: dict) -> list[dict]:
    """One record per position, combining booked results for multiple closing fills."""
    closed_by_id = defaultdict(list)
    for row in ledger["closed"]:
        closed_by_id[row["id"]].append(row)
    active = {row["id"]: row for row in ledger["positions"]}
    positions = []
    for ident in closed_by_id.keys() | active.keys():
        closes = sorted(closed_by_id[ident], key=lambda row: row["closed_at"])
        is_open = ident in active
        row = active[ident] if is_open else closes[-1]
        rule = row.get("rule") or {}
        if "A" not in (rule.get("arms") or []) or row.get("side") != "BUY" or row.get("instrument") != "CE":
            continue
        entry = row["entry"]["price"]
        if not positive(entry):
            raise ValueError("Arm A position has an invalid entry price")
        qty = sum(close["qty"] for close in closes) + (row["qty"] if is_open else 0)
        peak = (row.get("held_bid") or {}).get("peak") or {}
        dash = [(close.get("held_peak") or {}).get("price") for close in closes]
        if is_open:
            dash.append((row.get("peak") or {}).get("price"))
        after = [((close.get("after") or {}).get("peak") or {}).get("price") for close in closes]
        dashboard_held = max((p for p in dash if positive(p)), default=None)
        dashboard_any = max((p for p in dash + after if positive(p)), default=None)
        position = {
            "id": ident,
            "symbol": row["symbol"],
            "contract": row["tradingsymbol"],
            "signal_date": rule.get("signal_date"),
            "entry_mode": rule.get("entry_mode"),
            "arms": rule.get("arms"),
            "opened": datetime.fromisoformat(row["opened_at"]),
            "closed": None if is_open else datetime.fromisoformat(row["closed_at"]),
            "qty": qty,
            "entry": entry,
            "premium": entry * qty,
            "peak_bid": peak.get("price"),
            "peak_at": peak.get("at"),
            "peak_bid_qty": peak.get("qty"),
            "dashboard_held_maxup": pct(dashboard_held, entry) if dashboard_held else None,
            "dashboard_any_maxup": pct(dashboard_any, entry) if dashboard_any else None,
            "quote_gaps_s": (row.get("held_bid") or {}).get("max_gap_s"),
            "quotes": (row.get("held_bid") or {}).get("n"),
            "entry_spread_pct": (row.get("entry_quote") or {}).get("spread_pct"),
            "net": None if is_open else sum(close["net_pnl"] for close in closes),
            "gross": None if is_open else sum(close["gross_pnl"] for close in closes),
            "costs": None if is_open else sum(close["charges_total"] for close in closes),
            "entry_costs": None if is_open else sum(close["entry_charges"] for close in closes),
            "label": None,
            "checkpoint_row": None,
            "seen_through": None,
            "seen_after": None,
            "first_sized_after": None,
            "highest_sized_bid": None,
        }
        if positive(position["peak_bid"]):
            position["label"] = position["peak_bid"] >= 1.5 * entry
        positions.append(position)
    return sorted(positions, key=lambda row: (row["opened"], row["symbol"], row["contract"]))


def peak_from_log(position: dict, quote: dict) -> None:
    """Retain only information required for the pre-registered 30-minute decisions."""
    bid, size = quote.get("bid"), quote.get("bid_qty")
    if not positive(bid):
        return
    time = datetime.fromisoformat(quote["t"])
    if time < position["opened"] or (position["closed"] and time > position["closed"]):
        return
    sized = positive(size) and size >= position["qty"]
    if sized and (position["highest_sized_bid"] is None or bid > position["highest_sized_bid"]):
        position["highest_sized_bid"] = bid
    if position["closed"] is None or position["entry_mode"] != "open":
        return
    checkpoint = position["opened"] + timedelta(minutes=30)
    if time <= checkpoint:
        rec = position["checkpoint_row"]
        if rec is None or time >= rec[0]:
            position["checkpoint_row"] = (time, bid)
        through = position["seen_through"]
        position["seen_through"] = bid if through is None else max(through, bid)
    else:
        after = position["seen_after"]
        position["seen_after"] = bid if after is None else max(after, bid)
        first = position["first_sized_after"]
        if sized and time - checkpoint <= timedelta(seconds=120) and (first is None or time < first[0]):
            position["first_sized_after"] = (time, bid)


def scan_quotes(obs_dir: Path, positions: list[dict]) -> list[str]:
    """Read the in-place files once. Quote-level data and private IDs stay on the input host."""
    by_id = {row["id"]: row for row in positions}
    if not by_id:
        return []
    first = positions[0]["opened"].date().isoformat()
    files = [p for p in sorted(obs_dir.glob("*.jsonl")) if p.stem >= first]
    markers = {f'"id":"{key}"': key for key in by_id}
    for path in files:
        with path.open(encoding="utf-8") as handle:
            for line in handle:
                # ObsLog writes the ID first, in compact JSON. Do not parse other positions' rows.
                ident = markers.get(line.partition(",")[0].removeprefix("{"))
                if ident is None:
                    continue
                try:
                    row = json.loads(line)
                except json.JSONDecodeError:
                    # The recorder may be appending the last line when read.
                    continue
                if row.get("phase", "held") == "held":
                    peak_from_log(by_id[ident], row)
    return [p.stem for p in files]


def result_group(positions: list[dict]) -> dict:
    valid = [row for row in positions if row["label"] is not None]
    outcomes = [pct(row["peak_bid"], row["entry"]) for row in valid]
    booked = [row for row in positions if row["net"] is not None]
    return {
        "positions": len(positions),
        "unique_signals": len({(row["symbol"], row["signal_date"]) for row in positions}),
        "maxup": stats(outcomes),
        "reaches_pct": {k: {"count": sum(v >= k for v in outcomes), "denominator": len(outcomes)}
                        for k in (50, 100, 200)},
        "missing_bid": len(positions) - len(valid),
        "wins": sum(row["net"] > 0 for row in booked),
        "booked_net_pct": stats([100 * row["net"] / row["premium"] for row in booked]),
        "booked_net_rs": sum(row["net"] for row in booked),
    }


def checkpoints(closed: list[dict]) -> dict:
    from server import charges

    groups = {"at_least_10_pct": [], "below_10_pct": []}
    exclusions = defaultdict(int)
    trigger_rows = []
    eligible = [row for row in closed if row["entry_mode"] == "open"]
    for row in eligible:
        cutoff = row["opened"] + timedelta(minutes=30)
        rec = row["checkpoint_row"]
        if cutoff >= row["closed"]:
            exclusions["already_closed"] += 1
            continue
        if rec is None:
            exclusions["no_checkpoint_bid"] += 1
            continue
        if cutoff - rec[0] > timedelta(seconds=120):
            exclusions["stale_checkpoint_bid"] += 1
            continue
        checkpoint_pct = pct(rec[1], row["entry"])
        if row["seen_through"] is not None and pct(row["seen_through"], row["entry"]) >= 50:
            exclusions["already_hit_50"] += 1
        elif row["seen_after"] is None:
            exclusions["no_subsequent_bid"] += 1
        else:
            key = "at_least_10_pct" if checkpoint_pct >= 10 else "below_10_pct"
            groups[key].append(pct(row["seen_after"], row["entry"]) >= 50)
        if checkpoint_pct < 0:
            trigger_rows.append(row)

    paired = []
    for row in trigger_rows:
        fill = row["first_sized_after"]
        if fill is None:
            continue
        qty = row["qty"]
        outcome_gross = (fill[1] - row["entry"]) * qty
        outcome_costs = row["entry_costs"] + charges.leg("CE", "SELL", qty, fill[1])["total"]
        pairs = {}
        for multiple in (1, 2):
            baseline = row["gross"] - multiple * row["costs"]
            proxy = outcome_gross - multiple * outcome_costs
            pairs[multiple] = 100 * (proxy - baseline) / row["premium"]
        paired.append((row, pairs))

    by_date = defaultdict(list)
    for row, deltas in paired:
        by_date[row["signal_date"]].append(deltas)

    def paired_diagnostics(cost_multiple: int) -> dict:
        by_date_total = {day: sum(delta[cost_multiple] for delta in deltas)
                         for day, deltas in by_date.items()}
        observed = sum(by_date_total.values())
        assignments = list(product((-1, 1), repeat=len(by_date_total)))
        flip_p = sum(sum(s * v for s, v in zip(signs, by_date_total.values())) >= observed - 1e-9
                     for signs in assignments) / len(assignments) if by_date_total else None
        leave_one_date_out = [
            (observed - total) / (len(paired) - len(by_date[day]))
            for day, total in by_date_total.items() if len(paired) > len(by_date[day])
        ]
        return {
            "paired_delta_pp": stats([deltas[cost_multiple] for _, deltas in paired]),
            "whole_morning_cohort_mean_delta_pp": observed / len(eligible) if eligible else None,
            "one_sided_date_sign_flip_p": flip_p,
            "mean_delta_pp_leave_one_date_out": stats(leave_one_date_out),
            "mean_delta_pp_leave_one_date_out_min": min(leave_one_date_out, default=None),
            "mean_delta_pp_leave_one_date_out_max": max(leave_one_date_out, default=None),
        }

    return {
        "morning_closed": len(eligible),
        "classification_groups": {k: {"hits": sum(v), "n": len(v)} for k, v in groups.items()},
        "classification_exclusions": dict(exclusions),
        "exit_triggers": len(trigger_rows),
        "exit_sized_fills": len(paired),
        "exit_results_by_cost_multiple": {c: paired_diagnostics(c) for c in (1, 2)},
        "exit_day_count": len({row["signal_date"] for row, _ in paired}),
    }


def winners(positions: list[dict]) -> list[dict]:
    out = []
    for row in positions:
        if not row["label"] and max(row["dashboard_held_maxup"] or 0, row["dashboard_any_maxup"] or 0) < 50:
            continue
        out.append({
            "symbol": row["symbol"], "contract": row["contract"], "signal_date": row["signal_date"],
            "entry_mode": row["entry_mode"], "opened": row["opened"].isoformat(),
            "status": "open" if row["closed"] is None else "closed", "entry": row["entry"],
            "premium": row["premium"], "peak_bid": row["peak_bid"], "peak_bid_at": row["peak_at"],
            "maxup_bid_pct": pct(row["peak_bid"], row["entry"]) if row["label"] is not None else None,
            "maxup_held_ltp_pct": row["dashboard_held_maxup"], "maxup_any_ltp_pct": row["dashboard_any_maxup"],
            "peak_bid_qty": row["peak_bid_qty"], "qty": row["qty"],
            "lot_fits_at_peak": None if row["peak_bid_qty"] is None else row["peak_bid_qty"] >= row["qty"],
            "sized_peak_bid": row["highest_sized_bid"],
            "net_rs": row["net"], "booked_pct": None if row["net"] is None else 100 * row["net"] / row["premium"],
        })
    return out


def audit(data_dir: Path) -> dict:
    ledger = json.loads((data_dir / "paper_ledger.json").read_text(encoding="utf-8"))
    positions = read_positions(ledger)
    files = scan_quotes(data_dir / "observations", positions)
    closed = [row for row in positions if row["closed"] is not None]
    valid = [row for row in closed if row["label"] is not None]
    hit = [row for row in valid if row["label"]]
    dash = {}
    for k in ("dashboard_held_maxup", "dashboard_any_maxup"):
        measured = [row for row in closed if row[k] is not None]
        dash[k] = {"n": len(measured), "hits": sum(row[k] >= 50 for row in measured)}
    return {
        "ledger_saved_at": ledger.get("saved_at"),
        "observation_files": len(files),
        "observation_span": [files[0], files[-1]] if files else [],
        "closed": result_group(closed),
        "open": result_group([row for row in positions if row["closed"] is None]),
        "by_entry_mode": {mode: result_group([r for r in closed if r["entry_mode"] == mode])
                          for mode in ("open", "close")},
        "bid_winners_unique_signals": len({(row["symbol"], row["signal_date"]) for row in hit}),
        "bid_measured_unique_signals": len({(row["symbol"], row["signal_date"]) for row in valid}),
        "bid_winners_lot_at_peak": {
            "yes": sum(row["peak_bid_qty"] is not None and row["peak_bid_qty"] >= row["qty"] for row in hit),
            "no": sum(row["peak_bid_qty"] is not None and row["peak_bid_qty"] < row["qty"] for row in hit),
            "unknown": sum(row["peak_bid_qty"] is None for row in hit),
        },
        "bid_winner_spread_pct": stats([row["entry_spread_pct"] for row in hit if row["entry_spread_pct"] is not None]),
        "bid_nonwinner_spread_pct": stats([row["entry_spread_pct"] for row in valid if not row["label"]
                                         and row["entry_spread_pct"] is not None]),
        "bid_winner_booked_pct": stats([100 * row["net"] / row["premium"] for row in hit]),
        "dashboard_comparison": dash,
        "cost_groups": {key: result_group([row for row in valid if (row["premium"] <= 4000) == low])
                        for key, low in (("at_most_4000", True), ("above_4000", False))},
        "checkpoint": checkpoints(closed),
        "winners_in_either_definition": winners(positions),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument("--winners-csv", type=Path, help="Optional path for a sanitized winners table")
    args = parser.parse_args()
    result = audit(args.data_dir)
    rows = result["winners_in_either_definition"]
    if args.winners_csv and rows:
        with args.winners_csv.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
