"""
Main entry point for the PyQuant Binance Framework.
Supports one-shot run or continuous loop mode with Telegram confirmation.
"""
import os
import time
import yaml
import pandas as pd
from loguru import logger
from dotenv import load_dotenv
from core.exchange import BinanceExchange
from core.backtester import SimpleBacktester
from core.risk import RiskManager
from strategies import get_strategy
from core.telegram_notifier import TelegramNotifier

load_dotenv()

logger.add("logs/trading.log", rotation="10 MB", level="INFO")


def load_config(path: str = "config/settings.yaml") -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def ohlcv_to_dataframe(ohlcv: list) -> pd.DataFrame:
    df = pd.DataFrame(ohlcv, columns=["timestamp", "open", "high", "low", "close", "volume"])
    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms")
    return df


def run_once(config, exchange, strategy):
    """Fetch data, generate signal, request Telegram confirmation, and place order if approved."""
    symbol = config["trading"]["symbol"]
    timeframe = config["trading"]["timeframe"]
    tg = TelegramNotifier()

    logger.info(f"Fetching {timeframe} data for {symbol}...")
    ohlcv = exchange.fetch_ohlcv(symbol, timeframe=timeframe, limit=500)
    if not ohlcv:
        logger.error("No data received.")
        return

    df = ohlcv_to_dataframe(ohlcv)
    logger.info(f"Loaded {len(df)} candles. Latest close: {df.iloc[-1]['close']:.2f}")

    df_signals = strategy.generate_signals(df)
    latest_row = df_signals.iloc[-1]
    latest_signal = int(latest_row.get("signal", 0))
    latest_price = float(latest_row["close"])

    if latest_signal != 0:
        side = "buy" if latest_signal == 1 else "sell"
        risk = RiskManager(
            risk_per_trade=config["trading"].get("risk_per_trade", 0.01),
            stop_loss_pct=config["trading"].get("stop_loss_pct", 0.02),
            take_profit_pct=config["trading"].get("take_profit_pct", 0.04),
        )
        stop_loss_price = risk.get_stop_loss(latest_price, side=side)
        quantity = risk.calculate_position_size(
            balance=exchange.paper_balance if exchange.paper_mode else 10000,
            entry_price=latest_price,
            stop_loss_price=stop_loss_price,
        )
        logger.info(f"Signal: {side.upper()} | Price: {latest_price:.2f} | Qty: {quantity:.6f}")

        if quantity > 0:
            # Pause and wait for Approve / Skip tap on Telegram before placing any order
            approved = tg.ask_confirmation(
                symbol=symbol,
                side=side,
                price=latest_price,
                qty=quantity,
                stop_loss=stop_loss_price,
                timeout_sec=300,
            )
            if not approved:
                logger.info(f"Trade skipped by operator via Telegram: {side.upper()} {symbol}")
            else:
                order = exchange.create_order(
                    symbol=symbol,
                    side=side,
                    amount=round(quantity, 6),
                    order_type="market",
                    price=latest_price,
                )
                if order:
                    logger.info(f"Paper order executed: {order}")
                    tg.send_message(
                        f"🚀 *EXECUTED BINANCE {side.upper()} — {symbol}*\n"
                        f"• *Price:* `{latest_price:.2f}`\n"
                        f"• *Qty:* `{quantity:.6f}`\n"
                        f"• *Stop-Loss:* `{stop_loss_price:.2f}`"
                    )
    else:
        logger.info(f"Signal: HOLD @ {latest_price:.2f}")

    # Print paper summary
    if exchange.paper_mode:
        summary = exchange.get_paper_summary()
        print("\n" + "=" * 50)
        print("PAPER TRADING SUMMARY")
        print("=" * 50)
        print(f"Balance     : ${summary['balance']}")
        print(f"Position    : {summary['position']:.6f}")
        print(f"Entry Price : {summary['entry_price']:.2f}")
        print(f"Trades      : {summary['trades']}")
        print(f"Realized PnL: ${summary['realized_pnl']}")
        print("=" * 50)


def main():
    logger.info("=== PyQuant Binance Framework Started ===")
    config = load_config()

    mode = "PAPER" if config["exchange"]["paper_mode"] else "LIVE/TESTNET"
    logger.info(f"Running in {mode} mode | Testnet: {config['exchange']['use_testnet']}")

    safety_cfg = config.get("safety", {})
    exchange = BinanceExchange(
        use_testnet=config["exchange"]["use_testnet"],
        paper_mode=config["exchange"]["paper_mode"],
        initial_balance=config["trading"]["initial_balance"],
        max_daily_loss_pct=safety_cfg.get("max_daily_loss_pct", 2.0),
        min_order_value_usdt=safety_cfg.get("min_order_value_usdt", 10.0),
    )

    strategy = get_strategy(config["strategy"]["name"], config["strategy"]["params"])
    logger.info(f"Using strategy: {strategy}")

    loop_cfg = config.get("loop", {})
    loop_enabled = loop_cfg.get("enabled", False)
    interval_min = loop_cfg.get("interval_minutes", 5)

    if loop_enabled:
        logger.info(f"Continuous mode ON — checking every {interval_min} minutes. Ctrl+C to stop.")
        try:
            while True:
                run_once(config, exchange, strategy)
                logger.info(f"Sleeping {interval_min} minutes...")
                time.sleep(interval_min * 60)
        except KeyboardInterrupt:
            logger.info("Stopped by user.")
    else:
        # One-shot mode (also runs backtest first for reference)
        logger.info("One-shot mode (loop disabled)")
        ohlcv = exchange.fetch_ohlcv(config["trading"]["symbol"], config["trading"]["timeframe"], 500)
        if ohlcv:
            df = ohlcv_to_dataframe(ohlcv)
            backtester = SimpleBacktester(initial_balance=config["trading"]["initial_balance"])
            results = backtester.run(df, strategy)
            print(
                f"\nBacktest: Final ${results['final_balance']} "
                f"({results['total_return_pct']}%) | Trades: {results['num_trades']}"
            )

        run_once(config, exchange, strategy)

    logger.info("Done. Check logs/trading.log for details.")


if __name__ == "__main__":
    os.makedirs("logs", exist_ok=True)
    main()