# PyQuant Binance Framework

A beginner-friendly, modular Python framework for algorithmic trading on Binance.

**Educational project only. Not financial advice. Trading involves substantial risk of loss.**

Built in the spirit of practical quant finance (inspired by resources like PyQuant News). Designed so you and others can easily add strategies, backtest them, and eventually paper/live trade.

## Key Features
- **Pluggable Strategy Architecture:** Clean abstract `BaseStrategy` interface and strategy factory (`strategies/`) supporting multiple strategies out of the box:
  - `sma_crossover`: Trend-following Simple Moving Average crossover strategy.
  - `rsi_mean_reversion`: Momentum/mean-reversion strategy powered by the Relative Strength Index (`ta`).
- **Backtesting Engine:** Evaluates historical OHLCV data prior to live/paper execution, reporting final balance, total return percentage, and trade count.
- **5-Minute Execution Loop:** Polls live market candles on a 5-minute interval with fault-tolerant error handling, position-state guards against duplicate orders, and structured logging (`loguru`).
- **Risk Management:** Built-in stop-loss, take-profit, and position-sizing controls (`core/risk.py`).
- **Safe Execution Modes:** Supports local simulated `paper_mode` as well as live API routing on **Binance Spot Testnet** (`testnet.binance.vision`).
  

## Quick Start (Beginner Guide)

### 1. Create the GitHub Repository

1. Go to [github.com/new](https://github.com/new)
2. Name it `pyquant-binance-framework` (or whatever you like)
3. Make it **Public**
4. Do **not** initialize with README (we already have one)
5. Click **Create repository**

### 2. Clone and Set Up Locally

```bash
# Clone your new empty repo
git clone https://github.com/YOUR_USERNAME/pyquant-binance-framework.git
cd pyquant-binance-framework

# Copy the files from this starter kit into the folder
# (or upload them via GitHub web interface)

# Create virtual environment
python -m venv venv
source venv/bin/activate          # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Get Binance Testnet API Keys (Safe!)

1. Go to the Binance Spot Testnet: https://testnet.binance.vision/
2. Log in with your GitHub account
3. Click **Generate HMAC_SHA256 Key**
4. Copy the API Key and Secret Key
5. In the project folder, copy the example env file:

```bash
cp .env.example .env
```

6. Open `.env` and paste your keys:

```
BINANCE_API_KEY=your_testnet_key
BINANCE_SECRET_KEY=your_testnet_secret
USE_TESTNET=true
PAPER_MODE=true
```

> **Important**: Never share or commit your real `.env` file. The `.gitignore` already excludes it.

### 4. Run Your First Backtest

```bash
python main.py
```

### 5. Run unit tests
```bash
python -m pytest
```

You should see backtest results printed and a log file created in `logs/`.

### 6. Push to GitHub

```bash
git add .
git commit -m "Initial commit: PyQuant Binance Framework"
git push origin main
```

Now others can fork it and contribute!

## Project Structure
```text
pyquant-binance-framework/
├── config/
│   └── settings.yaml              # Exchange, symbol, timeframe, risk & strategy settings
├── core/
│   ├── backtester.py              # Historical strategy backtester
│   ├── exchange.py                # Binance Spot connector (ccxt, Testnet & Paper modes)
│   └── risk.py                    # Position sizing, stop-loss & take-profit rules
├── strategies/
│   ├── __init__.py                # Strategy factory (get_strategy)
│   ├── base.py                    # Abstract BaseStrategy interface
│   ├── sma_crossover.py           # SMA Crossover strategy
│   └── rsi_mean_reversion.py      # RSI Mean Reversion strategy
├── tests/                         # Pytest unit test suite
├── .env.example                   # API key template (never commit real .env keys)
├── main.py                        # Backtest & 5-minute execution loop entry point
└── requirements.txt
```

## Changing Strategy

Edit `config/settings.yaml` and change:

```yaml
strategy:
  name: "rsi_mean_reversion"   # or "sma_crossover"
```
## Available Strategies

| Name                  | Description                              |
|-----------------------|------------------------------------------|
| `sma_crossover`       | Simple Moving Average crossover          |
| `rsi_mean_reversion`  | RSI oversold/overbought                  |
| `roc_atr_momentum`    | ROC + ATR momentum with EMA filter       |
| `aroon`               | Aroon Up/Down oscillator                 |

## Backtester Fees & Slippage

The simple backtester now supports realistic costs:

```python
backtester = SimpleBacktester(
    initial_balance=10000,
    fee_pct=0.001,      # 0.1% fee
    slippage_pct=0.0005 # 0.05% slippage
)

## Next Steps / Ideas for Contributors

- Add more strategies (MACD, Bollinger Bands, etc.)
- Improve the backtester (transaction costs, slippage)
- Add a simple web dashboard
- Futures support
- Telegram notifications
- Better position management

## Disclaimer

This software is for educational purposes only. It is not financial advice. Cryptocurrency trading carries a high risk of loss. Always start with Testnet and paper trading. You are solely responsible for any trading decisions.

## License

MIT — free to use, modify, and share.
