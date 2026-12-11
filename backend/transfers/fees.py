from decimal import Decimal, ROUND_HALF_UP


def calculate_fee(amount: Decimal) -> Decimal:
    fee = max(amount * Decimal("0.03"), Decimal("2.00"))
    # Round half cents up and keep two decimal places.
    return fee.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
