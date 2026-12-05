"""
Main entry point for the PyQuant Binance Framework.
Beginner-friendly: run this to backtest or paper trade.
"""
import os
import yaml
import pandas as pd
from loguru import logger
from dotenv import load_dotenv

from core.exchange import BinanceExchange
from core.backtester import SimpleBacktester
from core.risk import RiskManager
from strategies import get_strategy

load_dotenv()

# Setup logging
logger.add("logs/trading.log", rotation="10 MB", level="INFO")


def load_config(path: str = "config/settings.yaml") -> dict:
    with open(path, "r") as f:
        return yaml.safe_load(f)


def ohlcv_to_dataframe(ohlcv: list) -> pd.DataFrame:
    df = pd.DataFrame(ohlcv, columns=["timestamp", "open", "high", "low", "close", "volume"])
    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
    return df


def main():
    logger.info("=== PyQuant Binance Framework Started ===")

    config = load_config()
    symbol = config["trading"]["symbol"]
    timeframe = config["trading"]["timeframe"]
    strategy_name = config["strategy"]["name"]
    strategy_params = config["strategy"]["params"]

    # 1. Connect to exchange
    exchange = BinanceExchange(
        use_testnet=config["exchange"]["use_testnet"],
        paper_mode=config["exchange"]["paper_mode"]
    )

    # 2. Fetch data
    logger.info(f"Fetching {timeframe} data for {symbol}...")
    ohlcv = exchange.fetch_ohlcv(symbol, timeframe=timeframe, limit=500)
    if not ohlcv:
        logger.error("No data received. Check your connection.")
        return

    df = ohlcv_to_dataframe(ohlcv)
    logger.info(f"Loaded {len(df)} candles")

    # 3. Load strategy
    strategy = get_strategy(strategy_name, strategy_params)
    logger.info(f"Using strategy: {strategy}")

    # 4. Run backtest
    logger.info("Running backtest...")
    backtester = SimpleBacktester(initial_balance=config["trading"]["initial_balance"])
    results = backtester.run(df, strategy)

    print("\n" + "="*50)
    print("BACKTEST RESULTS")
    print("="*50)
    print(f"Final Balance : ${results['final_balance']}")
    print(f"Total Return  : {results['total_return_pct']}%")
    print(f"Number of Trades: {results['num_trades']}")
    print("="*50)

    # 5. Paper trade the latest signal
    df_signals = strategy.generate_signals(df)
    latest_row = df_signals.iloc[-1]
    latest_signal = int(latest_row.get("signal", 0))
    latest_price = float(latest_row["close"])

    if latest_signal != 0:
        side = "buy" if latest_signal == 1 else "sell"
        risk_cfg = config.get("risk", {})
        risk = RiskManager(
            risk_per_trade=risk_cfg.get("risk_per_trade", 0.01),
            stop_loss_pct=risk_cfg.get("stop_loss_pct", 0.02),
            take_profit_pct=risk_cfg.get("take_profit_pct", 0.04),
        )
        stop_loss_price = risk.get_stop_loss(latest_price, side="buy")
        quantity = risk.calculate_position_size(
            balance=results["final_balance"],
            entry_price=latest_price,
            stop_loss_price=stop_loss_price,
        )
        logger.info(f"Latest signal: {side.upper()} | Stop-loss: {stop_loss_price:.2f} | Quantity: {quantity:.6f} {symbol}")
        if quantity > 0:
            order = exchange.create_order(
                symbol=symbol,
                side=side,
                amount=round(quantity, 6),
                order_type="market",
            )
            logger.info(f"Paper order result: {order}")
    else:
        logger.info(f"Latest signal: HOLD (0) @ {latest_price:.2f} — no paper order placed.")

    logger.info("Done. Check logs/trading.log for details.")


if __name__ == "__main__":
    # Create logs directory if it doesn't exist
    os.makedirs("logs", exist_ok=True)
    main()