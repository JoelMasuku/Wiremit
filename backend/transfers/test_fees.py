# Check the required fee examples and rounding edge cases.
from decimal import Decimal
from unittest import TestCase

from .fees import calculate_fee


class FeeTests(TestCase):
    def test_fee_schedule(self):
        cases = [
            ("10.00", "2.00"),
            ("50.00", "2.00"),
            ("66.67", "2.00"),
            ("100.00", "3.00"),
            ("1000.00", "30.00"),
            ("66.83", "2.00"),
            ("66.84", "2.01"),
            ("100.50", "3.02"),
        ]
        for amount, expected in cases:
            with self.subTest(amount=amount):
                fee = calculate_fee(Decimal(amount))
                self.assertEqual(fee, Decimal(expected))
                self.assertEqual(fee.as_tuple().exponent, -2)
