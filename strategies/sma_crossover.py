"""
Simple Moving Average Crossover Strategy
Classic beginner strategy: Buy when short SMA crosses above long SMA.
"""
import pandas as pd
from .base import BaseStrategy


class SMACrossover(BaseStrategy):
    def __init__(self, params: dict = None):
        default_params = {
            "sma_short": 20,
            "sma_long": 50
        }
        if params:
            default_params.update(params)
        super().__init__(name="sma_crossover", params=default_params)

    def generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        short = self.params["sma_short"]
        long = self.params["sma_long"]

        df["sma_short"] = df["close"].rolling(window=short).mean()
        df["sma_long"] = df["close"].rolling(window=long).mean()

        # Signal: 1 when short crosses above long, -1 when crosses below
        df["signal"] = 0
        df.loc[df["sma_short"] > df["sma_long"], "signal"] = 1
        df.loc[df["sma_short"] < df["sma_long"], "signal"] = -1

        # Only take the crossover point (optional refinement)
        df["signal"] = df["signal"].diff().fillna(0)
        df.loc[df["signal"] > 0, "signal"] = 1
        df.loc[df["signal"] < 0, "signal"] = -1

        return df
