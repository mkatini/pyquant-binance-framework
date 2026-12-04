"""
Basic tests to make sure the framework loads.
"""
import pandas as pd
from strategies import get_strategy
from core.risk import RiskManager


def test_sma_strategy_loads():
    strategy = get_strategy("sma_crossover")
    assert strategy.name == "sma_crossover"


def test_rsi_strategy_loads():
    strategy = get_strategy("rsi_mean_reversion")
    assert strategy.name == "rsi_mean_reversion"


def test_strategy_generates_signals():
    strategy = get_strategy("sma_crossover", {"sma_short": 5, "sma_long": 10})
    # Fake data
    df = pd.DataFrame({
        "close": [100, 101, 102, 103, 104, 105, 106, 107, 108, 109, 110]
    })
    result = strategy.generate_signals(df)
    assert "signal" in result.columns


def test_risk_manager():
    risk = RiskManager(risk_per_trade=0.01)
    size = risk.calculate_position_size(balance=10000, entry_price=50000, stop_loss_price=49000)
    assert size > 0
