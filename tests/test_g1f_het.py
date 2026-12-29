"""Replay the saved heavy50/compare.py HET predictions and verify the post-study frozen fit."""
import csv
from datetime import date
from pathlib import Path

import numpy as np
import pytest


def inputs(r):
    days = (date.fromisoformat(r["expiry"]) - date.fromisoformat(r["day"])).days
    return [float(r["heavy"]), float(r["hret"]), float(days == 1), float(r["theta"]), float(r["theta_pct"]), float(r["decay24"])]


def fit(rows):
    x = np.array([inputs(r) for r in rows])
    y = np.array([int(r["hit"]) for r in rows])
    mean, scale = x.mean(0), np.maximum(x.std(0), 1e-7)
    z = np.c_[np.ones(len(x)), np.clip((x - mean) / scale, -4, 4)]
    penalty = np.diag([0.] + [20.] * 6)
    b = np.zeros(7)
    for _ in range(25):
        p = 1 / (1 + np.exp(-z @ b))
        h = (z.T * (p * (1 - p))) @ z + penalty
        step = np.linalg.solve(h, z.T @ (p - y) + penalty @ b)
        b -= step
        if abs(step).max() < 1e-8:
            break
    return mean.tolist(), scale.tolist(), b.tolist()


with Path(__file__).with_name("g1f_het.csv").open() as fh:
    ROWS = list(csv.DictReader(fh))

from server import g1f_het as eh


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

        def nifty_option_closes(self, expiry, strike, day, end):
            assert strike == 25000
            return 120, 110

        def history(self, key, tf, day):
            assert tf == 1
            if key[4:] in eh.BASKET[:self.missing]:
                return []
            def stamp(t):
                return int(datetime.fromisoformat(day + " " + t).replace(tzinfo=eh.IST).timestamp())
            return [dict(time=stamp("09:15"), open=100), dict(time=stamp("09:32"), close=99),
                    dict(time=stamp("09:33"), close=200)]

    provider = Provider()
    args = (provider, "2026-11-02", "09:32", "2026-11-05", 25001)
    result = eh.estimate(*args)
    assert result["down"] == result["n"] == 7
    assert 0 < result["pct"] < 100 and result["decay_pct"] < 0
    provider.missing = 2
    assert "pct" not in eh.estimate(*args)
    assert "pct" not in eh.estimate(provider, "2026-10-23", "09:33", "2026-10-27", 25001)

def test_black_decay_matches_replay():
    actual = eh.decay(25800, 92, 97.45, 2.207638888888889/365, 0.06591737114887625)
    assert actual == pytest.approx([-21.424860971437063, -.2198549099175837, -.25281287987305834])


def test_close_requires_exact_timestamp_and_volume():
    from types import SimpleNamespace
    from server.upstox import UpstoxProvider
    bars = [dict(time=1, close=99, volume=0), dict(time=2, close=100, volume=1)]
    provider = SimpleNamespace(_nifty={("exp", side, 25000.): side for side in ("CE","PE")},
                               _instrument_history=lambda *args: bars)
    with pytest.raises(ValueError):
        UpstoxProvider.nifty_option_closes(provider,"exp",25000,"day",1)
    assert UpstoxProvider.nifty_option_closes(provider,"exp",25000,"day",2) == [100,100]

def test_forecast_persists_when_completion_follows_entry(tmp_path, monkeypatch):
    import json
    import threading
    from server.g1_live import G1Trader
    from tests.test_g1_live import Stream, Upstox
    tr = G1Trader(Stream(), Upstox(), tmp_path)
    day = "2026-11-02"
    tr.state["days"][day] = {"signal": "09:32"}
    result = dict(model="HET", pct=51.2)
    monkeypatch.setattr(eh, "estimate", lambda *args: result)
    finished = threading.Event()
    save = tr._save
    def record():
        save()
        finished.set()
    monkeypatch.setattr(tr, "_save", record)
    with tr.lock:
        eh.start(tr, day, "09:32", "2026-11-05", 25000)
        tr.state["open"] = dict(day=day, signal="09:32", expiry="2026-11-05")
    assert finished.wait(3)
    ledger = json.loads(tr.file.read_text(encoding="utf8"))
    assert ledger["open"]["het"] == ledger["days"][day]["het"] == result
