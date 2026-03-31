"""Order service — checkout orchestration."""

from payment_processor import PaymentStrategyFactory, PaymentProcessor
from exceptions import PaymentFailedException


class OrderService:
    """
    Coordinates checkout: grand total calculation, payment, order persistence,
    stock decrement, cart clear, and confirmation email.
    """

    def __init__(self, order_repo, user_repo, product_repo,
                 discount_calculator, notification_service):
        self._order_repo = order_repo
        self._user_repo = user_repo
        self._product_repo = product_repo
        self._discount_calculator = discount_calculator
        self._notification_service = notification_service

    def checkout(self, cart, user_id, promo_code, card_type, card_number):
        """
        Execute a full checkout flow.

        Returns the new order id on success.
        Raises PaymentFailedException if payment is declined or card type is unsupported.
        """
        subtotal = cart.get_subtotal()
        grand_total = self._discount_calculator.calculate_grand_total(subtotal, promo_code)

        self._process_payment(grand_total, card_type, card_number)

        order_id = self._order_repo.create(user_id, grand_total)
        self._decrement_stock(cart)
        cart.clear()

        user = self._user_repo.find_by_id(user_id)
        self._notification_service.notify_order_confirmed(
            user['email'], user['name'], order_id, grand_total
        )

        return order_id

    def _process_payment(self, amount, card_type, card_number):
        strategy = PaymentStrategyFactory.create(card_type)
        processor = PaymentProcessor(strategy)
        processor.process(amount, card_number)

    def _decrement_stock(self, cart):
        for item in cart.items:
            new_stock = item.product.stock - item.quantity
            self._product_repo.update_stock(item.product.id, new_stock)
