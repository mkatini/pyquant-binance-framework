"""
RSI Mean Reversion Strategy
Buy when RSI is oversold, sell when overbought.
"""
import pandas as pd
from ta.momentum import RSIIndicator
from .base import BaseStrategy


class RSIMeanReversion(BaseStrategy):
    def __init__(self, params: dict = None):
        default_params = {
            "rsi_period": 14,
            "rsi_oversold": 30,
            "rsi_overbought": 70
        }
        if params:
            default_params.update(params)
        super().__init__(name="rsi_mean_reversion", params=default_params)

    def generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        period = self.params["rsi_period"]
        oversold = self.params["rsi_oversold"]
        overbought = self.params["rsi_overbought"]

        rsi = RSIIndicator(close=df["close"], window=period)
        df["rsi"] = rsi.rsi()

        df["signal"] = 0
        df.loc[df["rsi"] < oversold, "signal"] = 1      # Buy
        df.loc[df["rsi"] > overbought, "signal"] = -1   # Sell

        return df
