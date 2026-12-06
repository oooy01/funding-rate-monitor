# Funding Rate Monitor

Cross-exchange perpetual funding-rate monitor for **delta-neutral
arbitrage research**.

It only *reads* public market data — no API keys, no account, no trading.
Built from the monitoring layer of my 24/7 multi-wallet arbitrage
scripts running on Linux VPS, stripped down to a safe public version.

## Run

```bash
pip install -r requirements.txt
python monitor.py                 # one snapshot: Binance vs Bybit
python monitor.py --watch 60      # refresh every 60 seconds
python monitor.py --min-spread 0.05 --symbols BTCUSDT,ETHUSDT,SOLUSDT
```

Output is a table sorted by absolute funding-rate spread (percentage
points), flagging symbols where `|spread| >= --min-spread`.

## How it works

- Binance USDⓈ-M: `GET /fapi/v1/premiumIndex`
- Bybit v5: `GET /v5/market/tickers?category=linear`
- Normalises both to an 8h funding rate, compares per symbol.

## Disclaimer

Research tool only. Funding rates change every interval; a spread is
not a guaranteed profit. Not financial advice.

## License

MIT
