"""Display-only G1-F expiry + heavyweight (EH) model. Never invoked by the trading loop."""
import logging
import math
import threading
import time
from datetime import date, datetime, timedelta

from server.sessions import IST

BASKET = "HDFCBANK ICICIBANK RELIANCE INFY ITC TCS LT BHARTIARTL".split()
# Frozen after all 154 outcomes closed. See tests/test_g1f_eh.py for the fit and historical replay.
CUTOFF = "2026-10-26 14:09"
MODEL = (
    [0.19480519480519481, 0.6503942486085342, -0.002003797826308463],
    [0.3960506670643355, 0.1887167042123356, 0.00241031935263758],
    [0.18417899552489897, -0.32639261212142456, 0.06512987470024632, 0.1990173585913231],
)


def predict(features, model=MODEL):
    mean, scale, b = model
    z = [max(-4, min(4, (v - m) / s)) for v, m, s in zip(features, mean, scale)]
    return 1 / (1 + math.exp(-b[0] - sum(x * w for x, w in zip(z, b[1:]))))


def estimate(provider, day, signal, expiry):
    at = datetime.fromisoformat(f"{day} {signal}").replace(tzinfo=IST)
    days = (date.fromisoformat(expiry) - at.date()).days
    if f"{day} {signal}" <= CUTOFF or days < 1:
        return {"status": "Outside model period"}
    if datetime.now(IST) < at + timedelta(minutes=1):
        return {"status": "Waiting for signal close"}
    start = int(at.replace(hour=9, minute=15).timestamp())
    end = int(at.timestamp())
    returns = []
    for symbol in BASKET:
        try:
            bars = {b["time"]: b for b in provider.history("NSE:" + symbol, 1, day)}
            op, close = bars[start]["open"], bars[end]["close"]
            if op > 0 and close > 0 and math.isfinite(op) and math.isfinite(close):
                returns.append(close / op - 1)
        except (KeyError, TypeError, ValueError):
            continue
    n = len(returns)
    if n < 7:
        return {"status": f"Insufficient candles ({n}/8)"}
    down = sum(r < 0 for r in returns)
    avg = sum(returns) / n
    p = predict([int(days == 1), down / n, avg])
    return {"pct": round(100 * p, 1), "days": days, "down": down, "n": n, "mean_pct": round(avg * 100, 3)}


_lock = threading.Lock()
_cache = {}
_busy = False


def _fetch(provider, key):
    global _busy
    result = {"status": "Candles unavailable"}
    try:
        result = estimate(provider, *key)
        if "pct" in result:
            # The dashboard can first request a signal after exit, even for a replay
            # of a previously cached estimate following a process restart.
            result = {**result, "computed_at": datetime.now(IST).isoformat()}
    except Exception:
        logging.getLogger(__name__).warning("G1-F forecast unavailable for %s", key[0])
    finally:
        with _lock:
            ttl = math.inf if "pct" in result or result["status"] == "Outside model period" else 300
            _cache[key] = (time.monotonic() + ttl, result)
            _busy = False


def enrich(view, trader):
    """Only decorate the detached API snapshot. One background basket at a time, newest first."""
    global _busy
    today = view.get("today")
    rows = [view.get("open"), *view.get("trades", [])]
    if today and today.get("signal") and not today.get("g1f_skip"):
        now = datetime.now(IST).date()
        same = next((r for r in rows if r and r.get("day") == now.isoformat()), None)
        today["day"] = now.isoformat()
        today["expiry"] = same["expiry"] if same else trader.expiry_after(now)
        rows.insert(0, today)
    with _lock:
        for r in rows:
            if not r or r.get("g1f_skip") or not all(r.get(k) for k in ("day", "signal", "expiry")):
                continue
            key = (r["day"], r["signal"], r["expiry"])
            until, result = _cache.get(key, (0, {"status": "Loading candles"}))
            r["eh"] = result
            if not _busy and time.monotonic() >= until:
                _busy = True
                try:
                    threading.Thread(target=_fetch, args=(trader.upstox, key), daemon=True).start()
                except RuntimeError:
                    _busy = False
    return view
