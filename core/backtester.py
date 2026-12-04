"""
Simple backtester (educational, not production-grade).
"""
import pandas as pd
from loguru import logger


class SimpleBacktester:
    def __init__(self, initial_balance: float = 10000):
        self.initial_balance = initial_balance

    def run(self, df: pd.DataFrame, strategy) -> dict:
        """Run a simple backtest on historical data."""
        df = strategy.generate_signals(df)
        
        balance = self.initial_balance
        position = 0.0
        trades = []
        equity_curve = []

        for i, row in df.iterrows():
            signal = row.get("signal", 0)
            price = row["close"]

            if signal == 1 and position == 0:  # Buy
                position = balance / price
                balance = 0
                trades.append({"type": "buy", "price": price, "time": row.get("timestamp")})
                logger.debug(f"BUY at {price}")

            elif signal == -1 and position > 0:  # Sell
                balance = position * price
                position = 0
                trades.append({"type": "sell", "price": price, "time": row.get("timestamp")})
                logger.debug(f"SELL at {price}")

            # Track equity
            current_equity = balance + (position * price)
            equity_curve.append(current_equity)

        # Close any open position at the end
        if position > 0:
            final_price = df.iloc[-1]["close"]
            balance = position * final_price

        total_return = (balance - self.initial_balance) / self.initial_balance * 100

        results = {
            "final_balance": round(balance, 2),
            "total_return_pct": round(total_return, 2),
            "num_trades": len(trades),
            "trades": trades,
            "equity_curve": equity_curve,
        }

        logger.info(f"Backtest complete: Final balance ${results['final_balance']} ({results['total_return_pct']}%)")
        return results
