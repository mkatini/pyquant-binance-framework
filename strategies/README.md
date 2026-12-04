# Strategies

This folder contains all trading strategies.

## Available Strategies

| Name                | Description                          | File                     |
|---------------------|--------------------------------------|--------------------------|
| `sma_crossover`     | Simple Moving Average crossover      | `sma_crossover.py`      |
| `rsi_mean_reversion`| Buy oversold / sell overbought (RSI) | `rsi_mean_reversion.py` |

## How to Add Your Own

See `CONTRIBUTING.md` in the root folder.

The only requirement is that your strategy returns a DataFrame with a `signal` column:
- `1` = Buy
- `-1` = Sell
- `0` = Hold
