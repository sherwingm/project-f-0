"""G1-F heavyweight, expiry and theta forecast. No trading decisions."""
import logging
import math
import threading
from time import sleep
from statistics import NormalDist
from datetime import date, datetime, timedelta

from server.sessions import IST

BASKET = "HDFCBANK ICICIBANK RELIANCE INFY ITC TCS LT BHARTIARTL".split()
# Frozen after all 154 outcomes closed. See tests/test_g1f_het.py for the fit and historical replay.
CUTOFF = "2026-10-26 14:09"
MODEL = (
    [0.6503942486085342, -0.0020037978263084334, 0.19480519480519481, -17.43693975870846, -0.17604712251976165, -0.21442896991865035],
    [0.18871670421233563, 0.002410319352637553, 0.3960506670643352, 9.042496524296602, 0.13602181229718277, 0.19739557197439564],
    [0.18337245687795706, 0.05438453197566468, 0.20516469968282128, -0.16466896893730582, 0.1272238524977041, 0.06922587537008441, 0.09245528785432461],
)
# Last available 91-day auction rate in the training archive, continuously compounded.
RATE = 0.0535410557906608


def decay(strike, call, put, years, rate=RATE):
    """Black forward pricing using signal-close put-call parity. Hold forward and IV fixed."""
    if years <= 1 / 365 or not all(math.isfinite(x) and x > 0 for x in (call, put, strike)):
        raise ValueError("Invalid prices or time to expiry")
    disc = math.exp(-rate * years)
    forward = strike + (call - put) / disc
    normal = NormalDist()

    def price(iv, t):
        w = iv * math.sqrt(t)
        b = math.log(forward / strike) / w + w / 2
        return math.exp(-rate * t) * (strike * normal.cdf(w - b) - forward * normal.cdf(-b))

    low, high = 1e-5, 5.
    if not price(low, years) < put < price(high, years):
        raise ValueError("No implied volatility")
    for _ in range(60):
        iv = (low + high) / 2
        if price(iv, years) < put:
            low = iv
        else:
            high = iv
    w = iv * math.sqrt(years)
    b = math.log(forward / strike) / w + w / 2
    theta = (rate * put - disc * forward * normal.pdf(b) * iv / (2 * math.sqrt(years))) / 365
    return theta, theta / put, price(iv, years - 1 / 365) / put - 1


def predict(features, model=MODEL):
    mean, scale, b = model
    if len(features) != len(mean) or not all(map(math.isfinite, features)):
        raise ValueError("Incomplete HET features")
    z = [max(-4, min(4, (v - m) / s)) for v, m, s in zip(features, mean, scale)]
    return 1 / (1 + math.exp(-b[0] - sum(x * w for x, w in zip(z, b[1:]))))


def estimate(provider, day, signal, expiry, spot):
    at = datetime.fromisoformat(f"{day} {signal}").replace(tzinfo=IST)
    days = (date.fromisoformat(expiry) - at.date()).days
    if f"{day} {signal}" <= CUTOFF or days <= 1:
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
    strike = round(spot / 50) * 50
    call, put = provider.nifty_option_closes(expiry, strike, day, end)
    until = datetime.fromisoformat(expiry + " 15:30").replace(tzinfo=IST)
    years = (until - at - timedelta(minutes=1)).total_seconds() / 31536000
    theta, relative, loss = decay(strike, call, put, years)
    p = predict([down / n, avg, int(days == 1), theta, relative, loss])
    return dict(model="HET", pct=round(100 * p, 1), days=days, down=down, n=n,
                mean_pct=round(avg * 100, 3), theta=round(theta, 2),
                decay_pct=round(loss * 100, 2), strike=strike, call=call, put=put,
                computed_at=datetime.now(IST).isoformat())


def start(trader, day, signal, expiry, spot):
    """Fetch only closed signal bars in the background, including when the page is closed."""
    def run():
        result = {"status": "Signal candles unavailable"}
        for delay in (0, 15, 50):
            if delay:
                sleep(delay)
            try:
                result = estimate(trader.upstox, day, signal, expiry, spot)
                if "pct" in result or result.get("status") == "Outside model period":
                    break
            except Exception:
                logging.getLogger(__name__).warning("G1-F signal data unavailable for %s", day)
        with trader.lock:
            state = trader.state
            today = state["days"].get(day)
            if not today or today.get("signal") != signal:
                return
            today["het"] = result
            for r in [state.get("open"), *state["trades"]]:
                if r and r["day"] == day and r["signal"] == signal and r["expiry"] == expiry:
                    r["het"] = result
            trader._save()

    threading.Thread(target=run, name="g1f-forecast", daemon=True).start()
