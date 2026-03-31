"""Discount, tax, and shipping calculations — all magic values as named constants."""

TAX_RATE = 1.0825
SHIPPING_FEE = 10.00
FREE_SHIPPING_THRESHOLD = 50.00
BULK_QUANTITY_THRESHOLD = 10

VIP_USER_IDS = {1, 5, 10, 23}
VIP_DISCOUNT = 0.80
BULK_DISCOUNT = 0.90

PROMO_CODES = {
    "SAVE10": 0.90,
    "SAVE20": 0.80,
    "SAVE30": 0.70,
}


class DiscountCalculator:
    """Calculates unit prices, promo discounts, tax, and shipping."""

    def get_unit_price(self, base_price, user_id, quantity):
        """
        Return the discounted unit price for a line item.

        VIP discount takes precedence over bulk discount when both apply.
        """
        if user_id in VIP_USER_IDS:
            return base_price * VIP_DISCOUNT
        if quantity > BULK_QUANTITY_THRESHOLD:
            return base_price * BULK_DISCOUNT
        return base_price

    def apply_promo_code(self, subtotal, promo_code):
        """Apply a promo code multiplier, or return subtotal unchanged for invalid codes."""
        multiplier = PROMO_CODES.get(promo_code, 1.0)
        return subtotal * multiplier

    def apply_tax(self, amount):
        """Apply sales tax."""
        return amount * TAX_RATE

    def apply_shipping(self, amount):
        """Add flat shipping fee for orders below the free-shipping threshold."""
        if amount < FREE_SHIPPING_THRESHOLD:
            return amount + SHIPPING_FEE
        return amount

    def calculate_grand_total(self, subtotal, promo_code):
        """Apply promo, tax, and shipping in sequence and return the final total."""
        after_promo = self.apply_promo_code(subtotal, promo_code)
        after_tax = self.apply_tax(after_promo)
        return self.apply_shipping(after_tax)
