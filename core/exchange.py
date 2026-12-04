"""
Exchange connection using ccxt (Binance Spot).
Supports Testnet and Paper mode.
"""
import os
import ccxt
from loguru import logger
from dotenv import load_dotenv

load_dotenv()


class BinanceExchange:
    def __init__(self, use_testnet: bool = True, paper_mode: bool = True):
        self.use_testnet = use_testnet
        self.paper_mode = paper_mode
        self.exchange = self._connect()

    def _connect(self):
        api_key = os.getenv("BINANCE_API_KEY")
        secret = os.getenv("BINANCE_SECRET_KEY")

        if not api_key or not secret:
            logger.warning("No API keys found. Running in public data mode only.")

        exchange = ccxt.binance({
            "apiKey": api_key,
            "secret": secret,
            "enableRateLimit": True,
            "options": {"defaultType": "spot"},
        })

        if self.use_testnet:
            exchange.set_sandbox_mode(True)
            logger.info("Connected to Binance TESTNET")
        else:
            logger.warning("Connected to Binance LIVE — be careful!")

        return exchange

    def fetch_ohlcv(self, symbol: str, timeframe: str = "1h", limit: int = 500):
        """Fetch historical OHLCV data."""
        try:
            ohlcv = self.exchange.fetch_ohlcv(symbol, timeframe=timeframe, limit=limit)
            return ohlcv
        except Exception as e:
            logger.error(f"Error fetching OHLCV: {e}")
            return []

    def fetch_balance(self):
        if self.paper_mode:
            return {"USDT": {"free": 10000, "total": 10000}}  # Simulated
        try:
            return self.exchange.fetch_balance()
        except Exception as e:
            logger.error(f"Error fetching balance: {e}")
            return {}

    def create_order(self, symbol: str, side: str, amount: float, order_type: str = "market"):
        """Place an order. In paper mode, just log it."""
        if self.paper_mode:
            logger.info(f"[PAPER] {side.upper()} {amount} {symbol} @ market")
            return {"id": "paper_order", "status": "closed", "side": side, "amount": amount}
        
        try:
            order = self.exchange.create_order(symbol, order_type, side, amount)
            logger.info(f"Order placed: {order}")
            return order
        except Exception as e:
            logger.error(f"Order failed: {e}")
            return None
