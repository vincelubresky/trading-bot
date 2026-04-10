import logging
from alpaca.trading.client import TradingClient
from alpaca.trading.requests import MarketOrderRequest
from alpaca.trading.enums import OrderSide, TimeInForce
from bot.config import ALPACA_API_KEY, ALPACA_SECRET_KEY, MAX_PORTFOLIO_RISK_PCT

logger = logging.getLogger(__name__)


class Trader:
    def __init__(self, paper: bool = True):
        self.client = TradingClient(
            api_key=ALPACA_API_KEY,
            secret_key=ALPACA_SECRET_KEY,
            paper=paper,
        )

    def get_portfolio_value(self) -> float:
        account = self.client.get_account()
        return float(account.portfolio_value)

    def get_position(self, symbol: str):
        """Return open position for symbol, or None."""
        try:
            # Alpaca uses 'BTCUSD' format (no slash) for positions
            clean = symbol.replace("/", "")
            return self.client.get_open_position(clean)
        except Exception:
            return None

    def calculate_qty(self, symbol: str, price: float) -> float:
        """Calculate fractional quantity respecting max portfolio risk."""
        portfolio_value = self.get_portfolio_value()
        max_notional = portfolio_value * MAX_PORTFOLIO_RISK_PCT
        qty = max_notional / price
        return round(qty, 6)

    def buy(self, symbol: str, price: float) -> bool:
        qty = self.calculate_qty(symbol, price)
        if qty <= 0:
            logger.warning(f"Calculated qty for {symbol} is zero, skipping buy")
            return False

        order_data = MarketOrderRequest(
            symbol=symbol.replace("/", ""),
            qty=qty,
            side=OrderSide.BUY,
            time_in_force=TimeInForce.GTC,
        )
        try:
            order = self.client.submit_order(order_data)
            logger.info(f"BUY order submitted: {qty} {symbol} @ ~${price:.2f} | order_id={order.id}")
            return True
        except Exception as e:
            logger.error(f"Buy order failed for {symbol}: {e}")
            return False

    def sell(self, symbol: str) -> bool:
        position = self.get_position(symbol)
        if position is None:
            logger.info(f"No position to sell for {symbol}")
            return False

        qty = float(position.qty)
        order_data = MarketOrderRequest(
            symbol=symbol.replace("/", ""),
            qty=qty,
            side=OrderSide.SELL,
            time_in_force=TimeInForce.GTC,
        )
        try:
            order = self.client.submit_order(order_data)
            logger.info(f"SELL order submitted: {qty} {symbol} | order_id={order.id}")
            return True
        except Exception as e:
            logger.error(f"Sell order failed for {symbol}: {e}")
            return False
