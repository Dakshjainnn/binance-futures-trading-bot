# Binance Futures Trading Bot

A command-line trading bot for **Binance USDⓈ-M Futures**, built on the official `binance-futures-connector`. Ships with basic order types and several advanced execution strategies.

> **Runs against the Binance Futures testnet** (`https://testnet.binancefuture.com`) by default. Review `src/config.py` before pointing it anywhere else.

## Features

**Core orders**
- Market orders — `src/market_orders.py`
- Limit orders — `src/limit_orders.py`

**Advanced strategies** (`src/advanced/`)
- `stop_limit_orders.py` — stop-limit entries and exits
- `oco_orders.py` — one-cancels-the-other bracket orders
- `twap_strategy.py` — time-weighted average price execution, slicing a large order over time
- `grid_strategy.py` — grid trading across a price range

Every action is logged to both console and `bot.log` via `src/logger_setup.py`.

## Setup

```bash
pip install -r requirements.txt
```

Create a `.env` in the project root:

```
BINANCE_API_KEY=your_testnet_api_key
BINANCE_SECRET_KEY=your_testnet_secret_key
```

Get testnet credentials at [testnet.binancefuture.com](https://testnet.binancefuture.com).

## Usage

```bash
# Market order
python src/market_orders.py --symbol BTCUSDT --side BUY --quantity 0.01

# Limit order
python src/limit_orders.py --symbol BTCUSDT --side BUY --quantity 0.01 --price 60000
```

Each module exposes its own `--help`.

## Project layout

| Path | Description |
|---|---|
| `src/config.py` | Client setup, credential loading, leverage init |
| `src/logger_setup.py` | Console + file logging |
| `src/market_orders.py` | Market order CLI |
| `src/limit_orders.py` | Limit order CLI |
| `src/advanced/` | Stop-limit, OCO, TWAP and grid strategies |
| `bot.log` | Runtime log |

## Disclaimer

For educational use. Trading futures carries substantial risk of loss — test on the testnet and never commit API keys.
