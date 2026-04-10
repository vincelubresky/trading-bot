import pytest
import pandas as pd
import numpy as np
from bot.strategy import (
    SMACrossoverStrategy,
    RSIStrategy,
    CombinedStrategy,
    Signal,
    compute_sma,
    compute_rsi,
)


def make_df(closes: list[float]) -> pd.DataFrame:
    return pd.DataFrame({"close": closes})


# --- compute_sma ---

def test_sma_basic():
    series = pd.Series([1.0, 2.0, 3.0, 4.0, 5.0])
    result = compute_sma(series, 3)
    assert result.iloc[-1] == pytest.approx(4.0)


def test_sma_returns_nan_before_window():
    series = pd.Series([1.0, 2.0, 3.0])
    result = compute_sma(series, 5)
    assert result.isna().all()


# --- compute_rsi ---

def test_rsi_range():
    closes = [float(i) for i in range(50, 100)]
    series = pd.Series(closes)
    rsi = compute_rsi(series, 14)
    valid = rsi.dropna()
    assert (valid >= 0).all() and (valid <= 100).all()


def test_rsi_all_gains_near_100():
    closes = [float(i) for i in range(1, 30)]
    series = pd.Series(closes)
    rsi = compute_rsi(series, 14)
    assert rsi.iloc[-1] > 90


def test_rsi_all_losses_near_0():
    closes = [float(i) for i in range(30, 1, -1)]
    series = pd.Series(closes)
    rsi = compute_rsi(series, 14)
    assert rsi.iloc[-1] < 10


# --- SMACrossoverStrategy ---

def test_sma_buy_signal():
    # 30 bars at 100, then 5 bars at 50 (drags short SMA below long),
    # then 1 bar at 1000 (short SMA rockets above long on the final bar).
    # prev: short_sma=50 < long_sma=87.5 → curr: short_sma=240 > long_sma=132.5
    closes = [100.0] * 30 + [50.0] * 5 + [1000.0]
    df = make_df(closes)
    strategy = SMACrossoverStrategy(short_period=5, long_period=20)
    signal = strategy.evaluate(df)
    assert signal == Signal.BUY


def test_sma_hold_signal_insufficient_data():
    df = make_df([100.0] * 5)
    strategy = SMACrossoverStrategy(short_period=5, long_period=30)
    assert strategy.evaluate(df) == Signal.HOLD


# --- RSIStrategy ---

def test_rsi_buy_on_oversold():
    # Falling prices create oversold RSI
    closes = [float(100 - i) for i in range(40)]
    df = make_df(closes)
    strategy = RSIStrategy(period=14, oversold=30, overbought=70)
    assert strategy.evaluate(df) == Signal.BUY


def test_rsi_sell_on_overbought():
    # Rising prices create overbought RSI
    closes = [float(i) for i in range(1, 41)]
    df = make_df(closes)
    strategy = RSIStrategy(period=14, oversold=30, overbought=70)
    assert strategy.evaluate(df) == Signal.SELL


def test_rsi_hold_insufficient_data():
    df = make_df([100.0] * 5)
    strategy = RSIStrategy(period=14)
    assert strategy.evaluate(df) == Signal.HOLD


# --- CombinedStrategy ---

def test_combined_hold_when_strategies_disagree():
    # Flat prices: SMA holds, RSI holds
    closes = [100.0] * 50
    df = make_df(closes)
    strategy = CombinedStrategy()
    assert strategy.evaluate(df) == Signal.HOLD
