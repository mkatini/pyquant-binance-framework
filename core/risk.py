"""
Simple risk management module.
"""
from loguru import logger


class RiskManager:
    def __init__(self, risk_per_trade: float = 0.01, stop_loss_pct: float = 0.02, take_profit_pct: float = 0.04):
        self.risk_per_trade = risk_per_trade
        self.stop_loss_pct = stop_loss_pct
        self.take_profit_pct = take_profit_pct

    def calculate_position_size(self, balance: float, entry_price: float, stop_loss_price: float) -> float:
        """Calculate how much of the asset to buy based on risk."""
        if stop_loss_price >= entry_price:
            logger.warning("Stop loss must be below entry price")
            return 0.0

        risk_amount = balance * self.risk_per_trade
        price_risk = entry_price - stop_loss_price
        position_size = risk_amount / price_risk if price_risk > 0 else 0.0

        # Convert to quantity of the base asset
        quantity = position_size / entry_price
        logger.info(f"Position size: {quantity:.6f} units (risking ${risk_amount:.2f})")
        return quantity

    def get_stop_loss(self, entry_price: float, side: str = "buy") -> float:
        if side == "buy":
            return entry_price * (1 - self.stop_loss_pct)
        else:
            return entry_price * (1 + self.stop_loss_pct)

    def get_take_profit(self, entry_price: float, side: str = "buy") -> float:
        if side == "buy":
            return entry_price * (1 + self.take_profit_pct)
        else:
            return entry_price * (1 - self.take_profit_pct)
