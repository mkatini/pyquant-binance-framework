"""
Basic Aroon Oscillator Strategy
Aroon Up > Aroon Down → bullish bias (buy)
Aroon Down > Aroon Up → bearish bias (sell)
"""
import pandas as pd
from ta.trend import AroonIndicator
from .base import BaseStrategy


class AroonStrategy(BaseStrategy):
    def __init__(self, params: dict = None):
        default_params = {
            "aroon_period": 25,
        }
        if params:
            default_params.update(params)
        super().__init__(name="aroon", params=default_params)

    def generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        period = self.params["aroon_period"]

        aroon = AroonIndicator(high=df["high"], low=df["low"], window=period)
        df["aroon_up"] = aroon.aroon_up()
        df["aroon_down"] = aroon.aroon_down()
        df["aroon_osc"] = df["aroon_up"] - df["aroon_down"]

        df["signal"] = 0
        df.loc[df["aroon_up"] > df["aroon_down"], "signal"] = 1
        df.loc[df["aroon_down"] > df["aroon_up"], "signal"] = -1

        # Optional: only signal on the crossover
        df["signal"] = df["signal"].diff().fillna(0)
        df.loc[df["signal"] > 0, "signal"] = 1
        df.loc[df["signal"] < 0, "signal"] = -1

        return df