"""Replay the saved flow50/compare.py EH predictions and verify the post-study frozen fit."""
import csv
from datetime import date
from pathlib import Path

import numpy as np
import pytest


def inputs(r):
    days = (date.fromisoformat(r["expiry"]) - date.fromisoformat(r["day"])).days
    return [float(days == 1), float(r["heavy"]), float(r["hret"])]


def fit(rows):
    x = np.array([inputs(r) for r in rows])
    y = np.array([int(r["hit"]) for r in rows])
    mean, scale = x.mean(0), np.maximum(x.std(0), 1e-7)
    z = np.c_[np.ones(len(x)), np.clip((x - mean) / scale, -4, 4)]
    penalty = np.diag([0., 20., 20., 20.])
    b = np.zeros(4)
    for _ in range(25):
        p = 1 / (1 + np.exp(-z @ b))
        h = (z.T * (p * (1 - p))) @ z + penalty
        step = np.linalg.solve(h, z.T @ (p - y) + penalty @ b)
        b -= step
        if abs(step).max() < 1e-8:
            break
    return mean.tolist(), scale.tolist(), b.tolist()


with Path(__file__).with_name("g1f_eh.csv").open() as fh:
    ROWS = list(csv.DictReader(fh))

from server import g1f_eh as eh


def test_saved_predictions_and_frozen_fit():
    assert len(ROWS) == 154 and max(r["exit"] for r in ROWS) == eh.CUTOFF
    for row in ROWS:
        prior = [r for r in ROWS if r["exit"] < row["day"] + " " + row["signal"]]
        hits = [int(r["hit"]) for r in prior]
        value = ((sum(hits) + 1) / (len(hits) + 2) if len(set(hits)) < 2
                 else eh.predict(inputs(row), fit(prior)))
        assert value == pytest.approx(float(row["forecast"]), abs=1e-10)
    for actual, expected in zip(eh.MODEL, fit(ROWS)):
        assert actual == pytest.approx(expected, abs=1e-12)


def test_only_open_and_signal_minute_used():
    from datetime import datetime

    class Provider:
        missing = 1

        def history(self, key, tf, day):
            assert tf == 1
            if key[4:] in eh.BASKET[:self.missing]:
                return []
            def stamp(t):
                return int(datetime.fromisoformat(day + " " + t).replace(tzinfo=eh.IST).timestamp())
            return [dict(time=stamp("09:15"), open=100), dict(time=stamp("09:32"), close=99),
                    dict(time=stamp("09:33"), close=200)]

    provider = Provider()
    args = (provider, "2026-11-02", "09:32", "2026-11-03")
    result = eh.estimate(*args)
    assert result["down"] == result["n"] == 7
    assert result["pct"] == round(100 * eh.predict([1, 1, -.01]), 1)
    provider.missing = 2
    assert "pct" not in eh.estimate(*args)
    assert "pct" not in eh.estimate(provider, "2026-10-23", "09:33", "2026-10-27")

def test_api_skips_filtered_trades_and_caches_candles(monkeypatch):
    import threading
    from types import SimpleNamespace
    from server import index_api
    from server.app import state

    calls = []
    done = threading.Event()
    def fake(provider, *key):
        calls.append(key)
        done.set()
        return {"pct": 41.5}

    trade = dict(day="2026-11-02", signal="09:32", expiry="2026-11-03")
    def view():
        return {"trades": [dict(trade, g1f_skip="VIX"), trade.copy()]}

    monkeypatch.setattr(eh, "_cache", {})
    monkeypatch.setattr(eh, "estimate", fake)
    monkeypatch.setattr(state, "g1", SimpleNamespace(view=view, upstox=None))
    first = index_api.g1()["trades"]
    assert "eh" not in first[0] and "status" in first[1]["eh"]
    assert done.wait(2)
    for _ in range(100):
        second = index_api.g1()["trades"]
        if "pct" in second[1]["eh"]:
            break
        eh.time.sleep(.01)
    assert second[1]["eh"]["pct"] == 41.5
    assert eh.datetime.fromisoformat(second[1]["eh"]["computed_at"]).tzinfo is not None
    assert calls == [("2026-11-02", "09:32", "2026-11-03")]
