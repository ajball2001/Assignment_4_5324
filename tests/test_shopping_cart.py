"""Unit tests for the refactored shopping cart system.

Run: python3 -m unittest test_shopping_cart
Coverage: python3 -m pytest --cov=../refactored --cov-report=html test_shopping_cart.py
"""

import sys
import os
import unittest
from unittest.mock import Mock, call

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'refactored'))

from models import Product, CartItem
from exceptions import (
    ProductNotFoundException,
    InsufficientStockException,
    PaymentFailedException,
)
from discount_calculator import (
    DiscountCalculator,
    VIP_USER_IDS,
    BULK_QUANTITY_THRESHOLD,
    TAX_RATE,
    SHIPPING_FEE,
    FREE_SHIPPING_THRESHOLD,
    PROMO_CODES,
)
from shopping_cart import ShoppingCart
from payment_processor import (
    PaymentStrategyFactory,
    PaymentProcessor,
    VisaPaymentStrategy,
)
from notification_service import NotificationService


# ---------------------------------------------------------------------------
# DiscountCalculator — 11 tests
# ---------------------------------------------------------------------------

class TestDiscountCalculator(unittest.TestCase):

    def setUp(self):
        self.calc = DiscountCalculator()
        self.vip_id = next(iter(VIP_USER_IDS))
        self.non_vip_id = 999

    def test_vip_discount_applied(self):
        price = self.calc.get_unit_price(100.0, self.vip_id, 1)
        self.assertAlmostEqual(price, 80.0)

    def test_bulk_discount_applied(self):
        price = self.calc.get_unit_price(100.0, self.non_vip_id, BULK_QUANTITY_THRESHOLD + 1)
        self.assertAlmostEqual(price, 90.0)

    def test_vip_discount_takes_precedence_over_bulk(self):
        # VIP user also ordering bulk quantity — VIP rate should win
        price = self.calc.get_unit_price(100.0, self.vip_id, BULK_QUANTITY_THRESHOLD + 1)
        self.assertAlmostEqual(price, 80.0)

    def test_no_discount_for_regular_user_low_quantity(self):
        price = self.calc.get_unit_price(100.0, self.non_vip_id, 1)
        self.assertAlmostEqual(price, 100.0)

    def test_promo_save10(self):
        result = self.calc.apply_promo_code(100.0, "SAVE10")
        self.assertAlmostEqual(result, 90.0)

    def test_promo_save20(self):
        result = self.calc.apply_promo_code(100.0, "SAVE20")
        self.assertAlmostEqual(result, 80.0)

    def test_promo_save30(self):
        result = self.calc.apply_promo_code(100.0, "SAVE30")
        self.assertAlmostEqual(result, 70.0)

    def test_invalid_promo_code_no_discount(self):
        result = self.calc.apply_promo_code(100.0, "BOGUS")
        self.assertAlmostEqual(result, 100.0)

    def test_empty_promo_code_no_discount(self):
        result = self.calc.apply_promo_code(100.0, "")
        self.assertAlmostEqual(result, 100.0)

    def test_tax_applied(self):
        result = self.calc.apply_tax(100.0)
        self.assertAlmostEqual(result, TAX_RATE * 100.0)

    def test_shipping_added_below_threshold(self):
        result = self.calc.apply_shipping(FREE_SHIPPING_THRESHOLD - 1)
        self.assertAlmostEqual(result, FREE_SHIPPING_THRESHOLD - 1 + SHIPPING_FEE)

    def test_free_shipping_at_threshold(self):
        result = self.calc.apply_shipping(FREE_SHIPPING_THRESHOLD)
        self.assertAlmostEqual(result, FREE_SHIPPING_THRESHOLD)

    def test_calculate_grand_total_integrates_all_steps(self):
        # subtotal=100, no promo, tax=1.0825, shipping not added (100*1.0825 > 50)
        result = self.calc.calculate_grand_total(100.0, "")
        self.assertAlmostEqual(result, 100.0 * TAX_RATE)


# ---------------------------------------------------------------------------
# ShoppingCart — 7 tests
# ---------------------------------------------------------------------------

class TestShoppingCart(unittest.TestCase):

    def setUp(self):
        self.mock_repo = Mock()
        self.mock_calc = Mock()
        self.mock_calc.get_unit_price.return_value = 999.99
        self.cart = ShoppingCart(self.mock_repo, self.mock_calc)

    def test_add_item_success(self):
        product = Product(1, "Laptop", 999.99, 10)
        self.mock_repo.find_by_id.return_value = product

        self.cart.add_item(1, 2, 42)

        self.assertEqual(len(self.cart.items), 1)
        self.assertEqual(self.cart.items[0].quantity, 2)

    def test_add_item_product_not_found_raises(self):
        self.mock_repo.find_by_id.return_value = None

        with self.assertRaises(ProductNotFoundException):
            self.cart.add_item(999, 1, 42)

    def test_add_item_insufficient_stock_raises(self):
        product = Product(1, "Laptop", 999.99, 3)
        self.mock_repo.find_by_id.return_value = product

        with self.assertRaises(InsufficientStockException):
            self.cart.add_item(1, 5, 42)

    def test_get_subtotal_sums_line_items(self):
        product = Product(1, "Laptop", 100.0, 10)
        self.mock_repo.find_by_id.return_value = product
        self.mock_calc.get_unit_price.return_value = 100.0

        self.cart.add_item(1, 2, 42)
        self.cart.add_item(1, 3, 42)

        self.assertAlmostEqual(self.cart.get_subtotal(), 500.0)

    def test_clear_empties_cart(self):
        product = Product(1, "Laptop", 999.99, 10)
        self.mock_repo.find_by_id.return_value = product
        self.cart.add_item(1, 1, 42)
        self.assertFalse(self.cart.is_empty())

        self.cart.clear()
        self.assertTrue(self.cart.is_empty())

    def test_is_empty_true_on_new_cart(self):
        self.assertTrue(self.cart.is_empty())

    def test_items_property_returns_copy(self):
        # Mutating the returned list must not affect internal state
        product = Product(1, "Laptop", 999.99, 10)
        self.mock_repo.find_by_id.return_value = product
        self.cart.add_item(1, 1, 42)

        snapshot = self.cart.items
        snapshot.clear()

        self.assertEqual(len(self.cart.items), 1)


# ---------------------------------------------------------------------------
# PaymentStrategyFactory — 3 tests
# ---------------------------------------------------------------------------

class TestPaymentStrategyFactory(unittest.TestCase):

    def test_creates_visa_strategy(self):
        strategy = PaymentStrategyFactory.create('visa')
        self.assertIsInstance(strategy, VisaPaymentStrategy)

    def test_unsupported_card_type_raises(self):
        with self.assertRaises(PaymentFailedException):
            PaymentStrategyFactory.create('discover')

    def test_card_type_lookup_is_case_insensitive(self):
        strategy = PaymentStrategyFactory.create('VISA')
        self.assertIsInstance(strategy, VisaPaymentStrategy)


# ---------------------------------------------------------------------------
# PaymentProcessor — 2 tests
# ---------------------------------------------------------------------------

class TestPaymentProcessor(unittest.TestCase):

    def test_successful_payment_returns_true(self):
        mock_strategy = Mock()
        mock_strategy.process.return_value = True
        processor = PaymentProcessor(mock_strategy)

        self.assertTrue(processor.process(99.99, '4111111111111111'))

    def test_declined_payment_raises_exception(self):
        mock_strategy = Mock()
        mock_strategy.process.return_value = False
        processor = PaymentProcessor(mock_strategy)

        with self.assertRaises(PaymentFailedException):
            processor.process(99.99, '4111111111111111')


# ---------------------------------------------------------------------------
# NotificationService — 2 tests
# ---------------------------------------------------------------------------

class TestNotificationService(unittest.TestCase):

    def setUp(self):
        self.mock_client = Mock()
        self.service = NotificationService(self.mock_client)

    def test_item_added_email_sent(self):
        self.service.notify_item_added('user@example.com', 'Laptop')
        self.mock_client.send_email.assert_called_once()
        args = self.mock_client.send_email.call_args[0]
        self.assertEqual(args[0], 'user@example.com')
        self.assertIn('Laptop', args[2])

    def test_order_confirmed_email_contains_order_id(self):
        self.service.notify_order_confirmed('user@example.com', 'Alice', 42, 108.25)
        args = self.mock_client.send_email.call_args[0]
        self.assertIn('#42', args[2])
        self.assertIn('Alice', args[2])


# ---------------------------------------------------------------------------
# Product / CartItem — 3 tests (+ 2 bonus edge-case tests = 5 total for this suite)
# ---------------------------------------------------------------------------

class TestModels(unittest.TestCase):

    def test_product_has_sufficient_stock_true(self):
        product = Product(1, "Widget", 9.99, 10)
        self.assertTrue(product.has_sufficient_stock(10))

    def test_product_has_sufficient_stock_false(self):
        product = Product(1, "Widget", 9.99, 2)
        self.assertFalse(product.has_sufficient_stock(3))

    def test_cart_item_subtotal(self):
        product = Product(1, "Widget", 10.0, 5)
        item = CartItem(product, 3, 10.0)
        self.assertAlmostEqual(item.get_subtotal(), 30.0)

    def test_cart_item_subtotal_with_discount(self):
        product = Product(1, "Widget", 100.0, 5)
        item = CartItem(product, 2, 80.0)   # VIP price locked in
        self.assertAlmostEqual(item.get_subtotal(), 160.0)

    def test_product_repr_contains_name(self):
        product = Product(7, "Gadget", 29.99, 50)
        self.assertIn("Gadget", repr(product))


if __name__ == '__main__':
    unittest.main()
