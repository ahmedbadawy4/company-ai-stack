"""Step 7, part 3: count what every model call costs."""

from __future__ import annotations

from collections import defaultdict

# Made-up prices in EUR per 1,000 tokens: (input, output). Use your provider's.
PRICES = {"small": (0.0002, 0.0006), "frontier": (0.005, 0.015)}


class CostMeter:
    def __init__(self, prices: dict[str, tuple[float, float]] | None = None) -> None:
        self.prices = prices or PRICES
        self.calls: dict[str, int] = defaultdict(int)
        self.cost_by_model: dict[str, float] = defaultdict(float)

    def record(self, model: str, input_tokens: int, output_tokens: int) -> float:
        price_in, price_out = self.prices[model]
        cost = input_tokens / 1000 * price_in + output_tokens / 1000 * price_out
        self.calls[model] += 1
        self.cost_by_model[model] += cost
        return cost

    @property
    def total(self) -> float:
        return sum(self.cost_by_model.values())

    @property
    def model_calls(self) -> int:
        return sum(self.calls.values())
