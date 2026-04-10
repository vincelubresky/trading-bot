# Trading Bot

An automated cryptocurrency trading bot with paper trading on [Alpaca](https://alpaca.markets), deployable as a background worker on [Render](https://render.com).

## Roadmap

| Phase | Description | Status |
|-------|-------------|--------|
| 1 | BTC/ETH paper trading on Alpaca (SMA + RSI) | In progress |
| 2 | Go live with real money once consistently profitable | Planned |
| 3 | Expand to gold/silver futures via Tastytrade | Planned |

## Architecture

```
bot/
  config.py       — environment variables and tunable constants
  price_feed.py   — fetches historical bars via Alpaca market data API
  strategy.py     — SMA crossover, RSI, and combined signal logic
  trader.py       — submits buy/sell market orders via Alpaca trading API
  backtest.py     — offline backtest runner
  main.py         — entry point; runs evaluation loop on a schedule
tests/
  test_strategy.py — unit tests for indicators and signal logic
```

## Strategies

### SMA Crossover
Triggers a **BUY** when the short SMA (default 10) crosses above the long SMA (default 30), and a **SELL** when it crosses below.

### RSI
Triggers a **BUY** when RSI(14) falls below 30 (oversold) and a **SELL** when it rises above 70 (overbought).

### Combined (default)
Both SMA and RSI must agree on the same signal before any order is placed.

## Risk Management

- Max **10%** of portfolio value per trade (configurable via `MAX_PORTFOLIO_RISK_PCT`)
- Fractional quantities calculated at order time
- Paper trading by default — no real money at risk

## Quick Start

### 1. Clone and install

```bash
git clone https://github.com/vincelubresky/trading-bot.git
cd trading-bot
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure credentials

```bash
cp .env.example .env
# Edit .env — add your Alpaca paper API key and secret
```

Get your paper trading keys at [app.alpaca.markets](https://app.alpaca.markets) → API Keys → Paper.

### 3. Run

```bash
python -m bot.main
```

The bot evaluates BTC/USD and ETH/USD every 60 seconds and logs signals and orders to stdout.

### 4. Backtest

```python
from bot.price_feed import PriceFeed
from bot.backtest import run_backtest

feed = PriceFeed()
df = feed.get_bars("BTC/USD", period=500)
result = run_backtest(df)
print(result.summary())
```

### 5. Run tests

```bash
pytest tests/ -v
```

## Deployment on Render

1. Push this repo to GitHub.
2. Create a new **Background Worker** service on [Render](https://render.com), pointing at this repo.
3. Render will use `render.yaml` automatically.
4. In the Render dashboard → Environment → add `ALPACA_API_KEY` and `ALPACA_SECRET_KEY`.

## Configuration Reference

| Variable | Default | Description |
|----------|---------|-------------|
| `ALPACA_API_KEY` | — | Alpaca API key (required) |
| `ALPACA_SECRET_KEY` | — | Alpaca secret key (required) |
| `ALPACA_BASE_URL` | `https://paper-api.alpaca.markets` | Switch to live URL for Phase 2 |
| `LOG_LEVEL` | `INFO` | Logging verbosity |

Constants in `bot/config.py`:

| Constant | Default | Description |
|----------|---------|-------------|
| `SYMBOLS` | `["BTC/USD", "ETH/USD"]` | Trading pairs |
| `MAX_PORTFOLIO_RISK_PCT` | `0.10` | Max allocation per trade |
| `SMA_SHORT_PERIOD` | `10` | Short SMA window |
| `SMA_LONG_PERIOD` | `30` | Long SMA window |
| `RSI_PERIOD` | `14` | RSI lookback |
| `RSI_OVERSOLD` | `30` | RSI buy threshold |
| `RSI_OVERBOUGHT` | `70` | RSI sell threshold |
| `POLL_INTERVAL_SECONDS` | `60` | Evaluation frequency |

## License

MIT
