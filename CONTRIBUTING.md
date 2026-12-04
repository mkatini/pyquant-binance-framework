# How to Contribute

Thank you for wanting to improve this project!

## Adding a New Strategy

1. Create a new file in `strategies/` (e.g. `my_strategy.py`)
2. Inherit from `BaseStrategy`
3. Implement the `generate_signals(df)` method
4. Register it in `strategies/__init__.py`
5. Add your strategy name to the config or pass it in code

Example skeleton:

```python
from .base import BaseStrategy

class MyStrategy(BaseStrategy):
    def __init__(self, params=None):
        super().__init__(name="my_strategy", params=params or {})

    def generate_signals(self, df):
        df = df.copy()
        # Your logic here
        df["signal"] = 0  # 1 = buy, -1 = sell, 0 = hold
        return df
```

## Running Tests

```bash
pytest tests/
```

## Code Style

- Keep functions small and well-named
- Add comments for non-obvious logic
- Prefer clarity over cleverness

## Important

This is an educational project. Never commit real API keys. Always test on Testnet first.
