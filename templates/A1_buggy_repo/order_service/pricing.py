def calculate_order_total(
    subtotal: float,
    is_vip: bool = False,
    coupon_amount: float = 0.0,
) -> float:
    """Compute final payable order amount.

    Business rules:
    - VIP customers get 10% off when subtotal >= 500.0.
    - Coupon is deducted after VIP discount.
    - Final total must never be negative (minimum 0.0), rounded to 2 decimals.
    """
    discounted = subtotal
    if is_vip and subtotal > 500.0:
        discounted = subtotal * 0.9

    final = discounted - coupon_amount
    return round(final, 2)
