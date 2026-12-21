"""
Exchange connection using ccxt (Binance Spot).
Supports Testnet, Paper mode, and safety checks for live trading.
"""
import os
import csv
import ccxt
from datetime import datetime
from pathlib import Path
from loguru import logger
from dotenv import load_dotenv

load_dotenv()


class BinanceExchange:
    def __init__(
        self,
        use_testnet: bool = True,
        paper_mode: bool = True,
        initial_balance: float = 10000,
        max_daily_loss_pct: float = 2.0,
        min_order_value_usdt: float = 10.0,
    ):
        self.use_testnet = use_testnet
        self.paper_mode = paper_mode
        self.paper_balance = initial_balance
        self.paper_position = 0.0
        self.paper_entry_price = 0.0
        self.paper_trades = []
        self.max_daily_loss_pct = max_daily_loss_pct
        self.min_order_value_usdt = min_order_value_usdt
        self.daily_start_balance = initial_balance
        self.daily_loss_triggered = False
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
        try:
            ohlcv = self.exchange.fetch_ohlcv(symbol, timeframe=timeframe, limit=limit)
            return ohlcv
        except Exception as e:
            logger.error(f"Error fetching OHLCV: {e}")
            return []

    def fetch_balance(self):
        if self.paper_mode:
            equity = self.paper_balance + (self.paper_position * self.paper_entry_price if self.paper_position else 0)
            return {"USDT": {"free": self.paper_balance, "total": equity}}
        try:
            return self.exchange.fetch_balance()
        except Exception as e:
            logger.error(f"Error fetching balance: {e}")
            return {}

    def _get_live_equity(self) -> float:
        """Rough equity estimate for live mode (free USDT)."""
        try:
            bal = self.exchange.fetch_balance()
            usdt = bal.get("USDT", {}).get("free", 0)
            return float(usdt)
        except Exception:
            return self.daily_start_balance

    def _check_safety(self, side: str, amount: float, price: float) -> bool:
        """Return False if any safety rule blocks the order."""
        if self.daily_loss_triggered:
            logger.error("[SAFETY] Daily loss limit already hit — trading stopped.")
            return False

        order_value = amount * (price or 0)
        if order_value < self.min_order_value_usdt:
            logger.warning(
                f"[SAFETY] Order value ${order_value:.2f} below minimum ${self.min_order_value_usdt}"
            )
            return False

        # Daily loss check
        current_equity = self.paper_balance if self.paper_mode else self._get_live_equity()
        if self.daily_start_balance > 0:
            loss_pct = (self.daily_start_balance - current_equity) / self.daily_start_balance * 100
            if loss_pct >= self.max_daily_loss_pct:
                self.daily_loss_triggered = True
                logger.error(
                    f"[SAFETY] Daily loss limit hit ({loss_pct:.2f}% ≥ {self.max_daily_loss_pct}%). Stopping."
                )
                return False

        return True

    def create_order(self, symbol: str, side: str, amount: float, order_type: str = "market", price: float = None):
        """Place an order. Paper mode never touches the exchange. Live mode uses safety checks."""
        if self.paper_mode:
            logger.info(f"[PAPER MODE] Processing {side.upper()} {amount} {symbol}")
            timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")

            if side.lower() == "buy" and self.paper_position == 0:
                cost = amount * (price or 0)
                if cost > self.paper_balance:
                    logger.warning(f"[PAPER] Insufficient balance for buy (need {cost:.2f}, have {self.paper_balance:.2f})")
                    return None
                self.paper_balance -= cost
                self.paper_position = amount
                self.paper_entry_price = price or 0
                trade = {
                    "timestamp": timestamp,
                    "side": "buy",
                    "symbol": symbol,
                    "amount": amount,
                    "price": price,
                    "pnl": "",
                    "balance_after": round(self.paper_balance, 2),
                }
                self.paper_trades.append(trade)
                self._log_trade_to_csv(trade)
                logger.info(f"[PAPER BUY] {amount:.6f} {symbol} @ {price:.2f} | Balance: {self.paper_balance:.2f}")
                return {"id": "paper_buy", "status": "closed", "side": "buy", "amount": amount, "price": price}

            elif side.lower() == "sell" and self.paper_position > 0:
                proceeds = self.paper_position * (price or 0)
                self.paper_balance += proceeds
                pnl = proceeds - (self.paper_position * self.paper_entry_price)
                trade = {
                    "timestamp": timestamp,
                    "side": "sell",
                    "symbol": symbol,
                    "amount": self.paper_position,
                    "price": price,
                    "pnl": round(pnl, 2),
                    "balance_after": round(self.paper_balance, 2),
                }
                self.paper_trades.append(trade)
                self._log_trade_to_csv(trade)
                logger.info(f"[PAPER SELL] {self.paper_position:.6f} {symbol} @ {price:.2f} | PnL: {pnl:.2f} | Balance: {self.paper_balance:.2f}")
                self.paper_position = 0.0
                self.paper_entry_price = 0.0
                return {"id": "paper_sell", "status": "closed", "side": "sell", "amount": amount, "price": price, "pnl": pnl}

            else:
                logger.info(f"[PAPER] Ignored {side.upper()} — no valid position change")
                return None

        # Live / Testnet path
        if not self._check_safety(side, amount, price):
            return None

        logger.warning(f"[LIVE/TESTNET] Placing real {side.upper()} order for {amount} {symbol}")
        try:
            order = self.exchange.create_order(symbol, order_type, side, amount)
            logger.info(f"Order placed: {order}")
            return order
        except Exception as e:
            logger.error(f"Order failed: {e}")
            return None

    def _log_trade_to_csv(self, trade: dict):
        """Append a paper trade to data/paper_trades.csv"""
        csv_path = Path("data/paper_trades.csv")
        csv_path.parent.mkdir(exist_ok=True)

        file_exists = csv_path.exists()
        with open(csv_path, mode="a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=[
                "timestamp", "side", "symbol", "amount", "price", "pnl", "balance_after"
            ])
            if not file_exists:
                writer.writeheader()
            writer.writerow(trade)

    def get_paper_summary(self):
        """Return a simple paper trading summary."""
        total_pnl = sum(float(t.get("pnl", 0) or 0) for t in self.paper_trades if t.get("pnl") not in ("", None))
        return {
            "balance": round(self.paper_balance, 2),
            "position": self.paper_position,
            "entry_price": self.paper_entry_price,
            "trades": len(self.paper_trades),
            "realized_pnl": round(total_pnl, 2),
        }