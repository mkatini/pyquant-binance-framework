"""
Simple backtester with optional fees and slippage (educational).
"""
import pandas as pd
from loguru import logger


class SimpleBacktester:
    def __init__(self, initial_balance: float = 10000, fee_pct: float = 0.001, slippage_pct: float = 0.0005):
        """
        fee_pct: trading fee as decimal (0.001 = 0.1%)
        slippage_pct: slippage as decimal (0.0005 = 0.05%)
        """
        self.initial_balance = initial_balance
        self.fee_pct = fee_pct
        self.slippage_pct = slippage_pct

    def run(self, df: pd.DataFrame, strategy) -> dict:
        df = strategy.generate_signals(df)

        balance = self.initial_balance
        position = 0.0
        trades = []
        equity_curve = []

        for i, row in df.iterrows():
            signal = row.get("signal", 0)
            price = row["close"]

            if signal == 1 and position == 0:  # Buy
                # Apply slippage (worse fill)
                fill_price = price * (1 + self.slippage_pct)
                cost = balance
                fee = cost * self.fee_pct
                position = (cost - fee) / fill_price
                balance = 0
                trades.append({
                    "type": "buy",
                    "price": fill_price,
                    "fee": fee,
                    "time": row.get("timestamp")
                })
                logger.debug(f"BUY at {fill_price:.2f} (fee {fee:.2f})")

            elif signal == -1 and position > 0:  # Sell
                fill_price = price * (1 - self.slippage_pct)
                proceeds = position * fill_price
                fee = proceeds * self.fee_pct
                balance = proceeds - fee
                trades.append({
                    "type": "sell",
                    "price": fill_price,
                    "fee": fee,
                    "time": row.get("timestamp")
                })
                logger.debug(f"SELL at {fill_price:.2f} (fee {fee:.2f})")
                position = 0

            current_equity = balance + (position * price)
            equity_curve.append(current_equity)

        # Close open position at the end
        if position > 0:
            final_price = df.iloc[-1]["close"] * (1 - self.slippage_pct)
            proceeds = position * final_price
            fee = proceeds * self.fee_pct
            balance = proceeds - fee

        total_return = (balance - self.initial_balance) / self.initial_balance * 100
        total_fees = sum(t.get("fee", 0) for t in trades)

        results = {
            "final_balance": round(balance, 2),
            "total_return_pct": round(total_return, 2),
            "num_trades": len(trades),
            "total_fees": round(total_fees, 2),
            "trades": trades,
            "equity_curve": equity_curve,
        }

        logger.info(
            f"Backtest complete: Final ${results['final_balance']} "
            f"({results['total_return_pct']}%) | Fees: ${results['total_fees']}"
        )
        return results