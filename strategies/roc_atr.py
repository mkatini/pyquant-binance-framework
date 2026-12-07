"""
ROC + ATR Momentum Strategy
Inspired by the idea: enter long when ROC is positive and the move exceeds a multiple of ATR.
Long-only for now (easy to extend).
"""
import pandas as pd
from ta.momentum import ROCIndicator
from ta.volatility import AverageTrueRange
from .base import BaseStrategy


class RocAtrMomentum(BaseStrategy):
    def __init__(self, params: dict = None):
        default_params = {
            "roc_period": 10,
            "atr_period": 14,
            "atr_multiplier": 0.8,
            "ema_period": 50,          # optional trend filter
        }
        if params:
            default_params.update(params)
        super().__init__(name="roc_atr_momentum", params=default_params)

    def generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        df = df.copy()
        roc_period = self.params["roc_period"]
        atr_period = self.params["atr_period"]
        atr_mult = self.params["atr_multiplier"]
        ema_period = self.params.get("ema_period", 50)

        # Indicators
        roc = ROCIndicator(close=df["close"], window=roc_period)
        df["roc"] = roc.roc()

        atr = AverageTrueRange(high=df["high"], low=df["low"], close=df["close"], window=atr_period)
        df["atr"] = atr.average_true_range()

        df["ema"] = df["close"].ewm(span=ema_period, adjust=False).mean()

        # Signal logic (long-only)
        # Enter when: ROC > 0, price > EMA, and recent move > atr_multiplier * ATR
        df["signal"] = 0
        price_move = df["close"].diff().abs()
        condition = (
            (df["roc"] > 0) &
            (df["close"] > df["ema"]) &
            (price_move > atr_mult * df["atr"])
        )
        df.loc[condition, "signal"] = 1

        # Simple exit: ROC turns negative (you can refine this later)
        df.loc[df["roc"] < 0, "signal"] = -1

        # Keep only the change points (optional, matches other strategies)
        df["signal"] = df["signal"].diff().fillna(0)
        df.loc[df["signal"] > 0, "signal"] = 1
        df.loc[df["signal"] < 0, "signal"] = -1

        return df