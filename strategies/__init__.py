"""
Strategy factory - makes it easy to load strategies by name.
"""
from .sma_crossover import SMACrossover
from .rsi_mean_reversion import RSIMeanReversion
from .roc_atr import RocAtrMomentum
from .aroon import AroonStrategy

STRATEGY_MAP = {
    "sma_crossover": SMACrossover,
    "rsi_mean_reversion": RSIMeanReversion,
    "roc_atr_momentum": RocAtrMomentum,
    "aroon": AroonStrategy,
}


def get_strategy(name: str, params: dict = None):
    """Return an instantiated strategy by name."""
    if name not in STRATEGY_MAP:
        raise ValueError(f"Unknown strategy: {name}. Available: {list(STRATEGY_MAP.keys())}")
    return STRATEGY_MAP[name](params=params)
