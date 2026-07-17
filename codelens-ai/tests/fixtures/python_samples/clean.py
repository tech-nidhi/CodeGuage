"""
A well-written Python module used as a positive fixture.
Expected: high scores across all metrics.
"""


def calculate_discount(price: float, discount_rate: float) -> float:
    """
    Calculate the discounted price for a product.

    Args:
        price: Original price in dollars.
        discount_rate: Discount as a decimal (e.g. 0.2 for 20%).

    Returns:
        The price after discount is applied.
    """
    if price is None or price < 0:
        raise ValueError("Price must be a non-negative number.")
    if discount_rate is None or not (0.0 <= discount_rate <= 1.0):
        raise ValueError("Discount rate must be between 0 and 1.")
    return price * (1.0 - discount_rate)


def get_eligible_items(items: list, min_price: float) -> list:
    """
    Filter items whose price meets the minimum threshold.

    Args:
        items: List of dicts with a 'price' key.
        min_price: Minimum price threshold.

    Returns:
        Filtered list of items.
    """
    if not items:
        return []
    return [item for item in items if item.get("price", 0) >= min_price]


class PricingEngine:
    """Encapsulates discount and eligibility logic for a product catalogue."""

    def __init__(self, default_discount: float = 0.0) -> None:
        """
        Initialise with a default discount rate.

        Args:
            default_discount: Discount applied when no rate is specified.
        """
        if default_discount < 0 or default_discount > 1:
            raise ValueError("default_discount must be between 0 and 1.")
        self.default_discount = default_discount

    def apply_discount(self, price: float, rate: float | None = None) -> float:
        """Apply a discount to a price, falling back to the default rate."""
        effective_rate = rate if rate is not None else self.default_discount
        return calculate_discount(price, effective_rate)
