#!/usr/bin/env python3
"""Cross-exchange funding-rate monitor (public data only, no keys, no trading)."""
import argparse, time, sys
import requests

BINANCE = "https://fapi.binance.com/fapi/v1/premiumIndex"
BYBIT = "https://api.bybit.com/v5/market/tickers"

def binance_rates(symbols):
    data = requests.get(BINANCE, timeout=15).json()
    if not isinstance(data, list):  # e.g. geo-restriction error {"code":..,"msg":..}
        raise SystemExit(f"Binance API error: {data.get('msg', data) if isinstance(data, dict) else data}")
    return {d["symbol"]: float(d["lastFundingRate"]) * 100
            for d in data if not symbols or d["symbol"] in symbols}

def bybit_rates(symbols):
    data = requests.get(BYBIT, params={"category": "linear"}, timeout=15).json()
    out = {}
    for d in data.get("result", {}).get("list", []):
        s = d["symbol"]
        if symbols and s not in symbols:
            continue
        if d.get("fundingRate") not in ("", None):
            out[s] = float(d["fundingRate"]) * 100
    return out

def snapshot(symbols, min_spread):
    b, y = binance_rates(symbols), bybit_rates(symbols)
    rows = []
    for s in sorted(set(b) & set(y)):
        spread = b[s] - y[s]
        rows.append((abs(spread), s, b[s], y[s], spread))
    rows.sort(reverse=True)
    print(f"{'Symbol':<12}{'Binance%':>10}{'Bybit%':>10}{'Spread%':>10}  Flag")
    for _, s, bv, yv, sp in rows:
        print(f"{s:<12}{bv:>10.4f}{yv:>10.4f}{sp:>10.4f}  {'<<< SPREAD' if abs(sp) >= min_spread else ''}")
    if not rows:
        print("No overlapping symbols returned — check network / symbols.", file=sys.stderr)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--symbols", default="BTCUSDT,ETHUSDT,SOLUSDT")
    p.add_argument("--min-spread", type=float, default=0.05, help="flag threshold, percentage points")
    p.add_argument("--watch", type=int, default=0, help="refresh interval in seconds (0 = once)")
    a = p.parse_args()
    symbols = {s.strip() for s in a.symbols.split(",") if s.strip()} or None
    while True:
        snapshot(symbols, a.min_spread)
        if not a.watch:
            break
        time.sleep(a.watch)

if __name__ == "__main__":
    main()
