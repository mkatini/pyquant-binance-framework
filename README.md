# PyQuant Binance Framework

A beginner-friendly, modular Python framework for algorithmic trading on Binance.

**Educational project only. Not financial advice. Trading involves substantial risk of loss.**

Built in the spirit of practical quant finance (inspired by resources like PyQuant News). Designed so you and others can easily add strategies, backtest them, and eventually paper/live trade.

## Features

- Pluggable strategies (easy to add your own)
- Simple backtesting
- Binance Spot connection via `ccxt` (Testnet + Paper mode)
- Risk management basics (position sizing, stop-loss)
- Clean structure ready for GitHub collaboration
- Ready to expand to futures later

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

You should see backtest results printed and a log file created in `logs/`.

### 5. Push to GitHub

```bash
git add .
git commit -m "Initial commit: PyQuant Binance Framework"
git push origin main
```

Now others can fork it and contribute!

## Project Structure

```
pyquant-binance-framework/
├── strategies/          # Add your trading strategies here
├── core/                # Exchange, risk, backtester
├── config/              # Settings
├── main.py              # Run this
└── README.md
```

## Changing Strategy

Edit `config/settings.yaml` and change:

```yaml
strategy:
  name: "rsi_mean_reversion"   # or "sma_crossover"
```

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
