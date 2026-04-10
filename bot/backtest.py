import logging
import pandas as pd
from bot.strategy import CombinedStrategy, Signal

logger = logging.getLogger(__name__)


class BacktestResult:
    def __init__(self):
        self.trades: list[dict] = []
        self.starting_capital: float = 0.0
        self.ending_capital: float = 0.0

    @property
    def total_return_pct(self) -> float:
        if self.starting_capital == 0:
            return 0.0
        return (self.ending_capital - self.starting_capital) / self.starting_capital * 100

    @property
    def num_trades(self) -> int:
        return len(self.trades)

    def summary(self) -> str:
        wins = sum(1 for t in self.trades if t.get("pnl", 0) > 0)
        losses = sum(1 for t in self.trades if t.get("pnl", 0) <= 0)
        return (
            f"Starting capital: ${self.starting_capital:,.2f}\n"
            f"Ending capital:   ${self.ending_capital:,.2f}\n"
            f"Total return:     {self.total_return_pct:.2f}%\n"
            f"Total trades:     {self.num_trades}\n"
            f"Wins / Losses:    {wins} / {losses}"
        )


def run_backtest(
    df: pd.DataFrame,
    strategy: CombinedStrategy | None = None,
    starting_capital: float = 10_000.0,
    risk_pct: float = 0.10,
) -> BacktestResult:
    """Run a simple long-only backtest on historical bar data.

    Args:
        df: DataFrame with a 'close' column, indexed by time.
        strategy: Strategy instance (defaults to CombinedStrategy).
        starting_capital: Initial portfolio value in USD.
        risk_pct: Fraction of portfolio to risk per trade.

    Returns:
        BacktestResult with trade log and performance metrics.
    """
    if strategy is None:
        strategy = CombinedStrategy()

    result = BacktestResult()
    result.starting_capital = starting_capital
    capital = starting_capital
    position_qty: float = 0.0
    entry_price: float = 0.0

    # Need at least enough rows for the longest indicator
    min_rows = max(30, 15)  # SMA long period + buffer
    if len(df) < min_rows:
        logger.warning(f"Not enough data to backtest: {len(df)} rows (need {min_rows})")
        result.ending_capital = capital
        return result

    for i in range(min_rows, len(df)):
        window = df.iloc[: i + 1]
        price = float(window["close"].iloc[-1])
        signal = strategy.evaluate(window)

        if signal == Signal.BUY and position_qty == 0:
            qty = (capital * risk_pct) / price
            position_qty = qty
            entry_price = price
            capital -= qty * price
            result.trades.append({"action": "BUY", "price": price, "qty": qty, "capital": capital})

        elif signal == Signal.SELL and position_qty > 0:
            proceeds = position_qty * price
            pnl = proceeds - position_qty * entry_price
            capital += proceeds
            result.trades.append(
                {"action": "SELL", "price": price, "qty": position_qty, "pnl": pnl, "capital": capital}
            )
            position_qty = 0.0
            entry_price = 0.0

    # Close any open position at last price
    if position_qty > 0:
        last_price = float(df["close"].iloc[-1])
        proceeds = position_qty * last_price
        pnl = proceeds - position_qty * entry_price
        capital += proceeds
        result.trades.append(
            {"action": "SELL (close)", "price": last_price, "qty": position_qty, "pnl": pnl, "capital": capital}
        )

    result.ending_capital = capital
    return result
