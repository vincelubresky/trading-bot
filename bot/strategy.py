import logging
import pandas as pd
from bot.config import SMA_SHORT_PERIOD, SMA_LONG_PERIOD, RSI_PERIOD, RSI_OVERSOLD, RSI_OVERBOUGHT

logger = logging.getLogger(__name__)


def compute_sma(series: pd.Series, period: int) -> pd.Series:
    return series.rolling(window=period).mean()


def compute_rsi(series: pd.Series, period: int = RSI_PERIOD) -> pd.Series:
    delta = series.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    avg_gain = gain.ewm(com=period - 1, min_periods=period).mean()
    avg_loss = loss.ewm(com=period - 1, min_periods=period).mean()
    # When avg_loss == 0, pandas yields inf for rs → 100 - 0 = 100 (fully overbought)
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))


class Signal:
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"


class SMACrossoverStrategy:
    """Generates signals based on a short/long SMA crossover."""

    def __init__(
        self,
        short_period: int = SMA_SHORT_PERIOD,
        long_period: int = SMA_LONG_PERIOD,
    ):
        self.short_period = short_period
        self.long_period = long_period

    def evaluate(self, df: pd.DataFrame) -> str:
        if len(df) < self.long_period:
            logger.debug("Not enough data for SMA strategy")
            return Signal.HOLD

        closes = df["close"]
        sma_short = compute_sma(closes, self.short_period)
        sma_long = compute_sma(closes, self.long_period)

        prev_short = sma_short.iloc[-2]
        prev_long = sma_long.iloc[-2]
        curr_short = sma_short.iloc[-1]
        curr_long = sma_long.iloc[-1]

        if prev_short <= prev_long and curr_short > curr_long:
            logger.info("SMA crossover: BUY signal")
            return Signal.BUY
        if prev_short >= prev_long and curr_short < curr_long:
            logger.info("SMA crossover: SELL signal")
            return Signal.SELL
        return Signal.HOLD


class RSIStrategy:
    """Generates signals based on RSI oversold/overbought levels."""

    def __init__(
        self,
        period: int = RSI_PERIOD,
        oversold: float = RSI_OVERSOLD,
        overbought: float = RSI_OVERBOUGHT,
    ):
        self.period = period
        self.oversold = oversold
        self.overbought = overbought

    def evaluate(self, df: pd.DataFrame) -> str:
        if len(df) < self.period + 1:
            logger.debug("Not enough data for RSI strategy")
            return Signal.HOLD

        rsi = compute_rsi(df["close"], self.period)
        current_rsi = rsi.iloc[-1]
        logger.debug(f"RSI: {current_rsi:.2f}")

        if current_rsi < self.oversold:
            logger.info(f"RSI oversold ({current_rsi:.2f}): BUY signal")
            return Signal.BUY
        if current_rsi > self.overbought:
            logger.info(f"RSI overbought ({current_rsi:.2f}): SELL signal")
            return Signal.SELL
        return Signal.HOLD


class CombinedStrategy:
    """Requires agreement between SMA and RSI before acting."""

    def __init__(self):
        self.sma = SMACrossoverStrategy()
        self.rsi = RSIStrategy()

    def evaluate(self, df: pd.DataFrame) -> str:
        sma_signal = self.sma.evaluate(df)
        rsi_signal = self.rsi.evaluate(df)

        if sma_signal == rsi_signal and sma_signal != Signal.HOLD:
            logger.info(f"Combined strategy: {sma_signal} (SMA + RSI agree)")
            return sma_signal

        logger.debug(f"Combined strategy: HOLD (SMA={sma_signal}, RSI={rsi_signal})")
        return Signal.HOLD
