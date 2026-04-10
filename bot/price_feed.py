import logging
from alpaca.data.historical import CryptoHistoricalDataClient
from alpaca.data.requests import CryptoBarsRequest
from alpaca.data.timeframe import TimeFrame
from datetime import datetime, timedelta
import pandas as pd

logger = logging.getLogger(__name__)


class PriceFeed:
    def __init__(self):
        # Crypto historical data client doesn't require auth for market data
        self.client = CryptoHistoricalDataClient()

    def get_bars(self, symbol: str, period: int = 50, timeframe: TimeFrame = TimeFrame.Hour) -> pd.DataFrame:
        """Fetch historical bars for a symbol.

        Args:
            symbol: Trading pair e.g. "BTC/USD"
            period: Number of bars to fetch
            timeframe: Bar timeframe (default: 1 hour)

        Returns:
            DataFrame with columns: open, high, low, close, volume
        """
        end = datetime.utcnow()
        # Add buffer to ensure we get enough bars
        start = end - timedelta(hours=period * 2)

        request = CryptoBarsRequest(
            symbol_or_symbols=symbol,
            timeframe=timeframe,
            start=start,
            end=end,
        )

        try:
            bars = self.client.get_crypto_bars(request)
            df = bars.df

            if df.empty:
                logger.warning(f"No bar data returned for {symbol}")
                return pd.DataFrame()

            # Flatten multi-index if present
            if isinstance(df.index, pd.MultiIndex):
                df = df.xs(symbol, level=0)

            df = df.sort_index().tail(period)
            logger.debug(f"Fetched {len(df)} bars for {symbol}")
            return df

        except Exception as e:
            logger.error(f"Error fetching bars for {symbol}: {e}")
            return pd.DataFrame()

    def get_latest_price(self, symbol: str) -> float | None:
        """Return the latest close price for a symbol."""
        df = self.get_bars(symbol, period=2)
        if df.empty:
            return None
        return float(df["close"].iloc[-1])
