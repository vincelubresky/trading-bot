import logging
import schedule
import time
from bot.config import SYMBOLS, POLL_INTERVAL_SECONDS, LOG_LEVEL
from bot.price_feed import PriceFeed
from bot.strategy import CombinedStrategy, Signal
from bot.trader import Trader

logging.basicConfig(
    level=getattr(logging, LOG_LEVEL.upper(), logging.INFO),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S",
)
logger = logging.getLogger(__name__)


def run_once(feed: PriceFeed, strategy: CombinedStrategy, trader: Trader):
    """Single evaluation cycle: check signals and act for each symbol."""
    portfolio_value = trader.get_portfolio_value()
    logger.info(f"Portfolio value: ${portfolio_value:,.2f}")

    for symbol in SYMBOLS:
        logger.info(f"--- Evaluating {symbol} ---")
        df = feed.get_bars(symbol)

        if df.empty:
            logger.warning(f"No data for {symbol}, skipping")
            continue

        price = float(df["close"].iloc[-1])
        signal = strategy.evaluate(df)
        position = trader.get_position(symbol)

        logger.info(f"{symbol} | price=${price:,.2f} | signal={signal} | position={'open' if position else 'none'}")

        if signal == Signal.BUY and position is None:
            trader.buy(symbol, price)
        elif signal == Signal.SELL and position is not None:
            trader.sell(symbol)
        else:
            logger.info(f"{symbol}: no action taken")


def main():
    logger.info("Starting trading bot (paper mode)")
    feed = PriceFeed()
    strategy = CombinedStrategy()
    trader = Trader(paper=True)

    # Run immediately on startup, then on schedule
    run_once(feed, strategy, trader)

    schedule.every(POLL_INTERVAL_SECONDS).seconds.do(run_once, feed, strategy, trader)
    logger.info(f"Scheduler running every {POLL_INTERVAL_SECONDS}s. Press Ctrl+C to stop.")

    while True:
        schedule.run_pending()
        time.sleep(1)


if __name__ == "__main__":
    main()
