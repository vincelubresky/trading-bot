import os
from dotenv import load_dotenv

load_dotenv()

# Alpaca API credentials
ALPACA_API_KEY = os.getenv("ALPACA_API_KEY", "")
ALPACA_SECRET_KEY = os.getenv("ALPACA_SECRET_KEY", "")
ALPACA_BASE_URL = os.getenv("ALPACA_BASE_URL", "https://paper-api.alpaca.markets")

# Trading symbols
SYMBOLS = ["BTC/USD", "ETH/USD"]

# Risk management
MAX_PORTFOLIO_RISK_PCT = 0.10  # Max 10% of portfolio per trade

# SMA crossover settings
SMA_SHORT_PERIOD = 10
SMA_LONG_PERIOD = 30

# RSI settings
RSI_PERIOD = 14
RSI_OVERSOLD = 30
RSI_OVERBOUGHT = 70

# Scheduling
POLL_INTERVAL_SECONDS = 60

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
