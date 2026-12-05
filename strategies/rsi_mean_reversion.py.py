import pandas as pd
from ta.momentum import RSIIndicator
from strategies.base import BaseStrategy


class RSIMeanReversionStrategy(BaseStrategy):
    """Mean reversion strategy using the Relative Strength Index (RSI)."""

    def generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        data = df.copy()
        period = self.params.get("rsi_period", 14)
        oversold = self.params.get("oversold", 30)
        overbought = self.params.get("overbought", 70)

        rsi_indicator = RSIIndicator(close=data["close"], window=period)
        data["rsi"] = rsi_indicator.rsi()

        data["signal"] = 0
        data.loc[data["rsi"] < oversold, "signal"] = 1
        data.loc[data["rsi"] > overbought, "signal"] = -1
        return data