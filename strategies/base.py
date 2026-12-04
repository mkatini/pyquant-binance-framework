"""
Base Strategy Class
All strategies must inherit from this class.
"""
from abc import ABC, abstractmethod
import pandas as pd


class BaseStrategy(ABC):
    """Abstract base class for all trading strategies."""

    def __init__(self, name: str, params: dict = None):
        self.name = name
        self.params = params or {}

    @abstractmethod
    def generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Generate trading signals from OHLCV data.
        
        Args:
            df: DataFrame with columns: timestamp, open, high, low, close, volume
        
        Returns:
            DataFrame with added columns:
            - signal: 1 (buy), -1 (sell), 0 (hold)
            - indicator values (optional)
        """
        pass

    def get_params(self) -> dict:
        return self.params

    def __repr__(self):
        return f"<Strategy: {self.name}>"
