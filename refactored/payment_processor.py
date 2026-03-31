"""Payment processing via Strategy pattern."""

from abc import ABC, abstractmethod

from exceptions import PaymentFailedException


class PaymentStrategy(ABC):
    """Abstract base for all payment strategies."""

    @abstractmethod
    def process(self, amount, card_number):
        """Process a payment and return True on success, raise PaymentFailedException on failure."""


class VisaPaymentStrategy(PaymentStrategy):
    """Handles Visa card transactions."""

    def process(self, amount, card_number):
        # Placeholder: integrate with Visa payment gateway SDK
        return True


class MastercardPaymentStrategy(PaymentStrategy):
    """Handles Mastercard transactions."""

    def process(self, amount, card_number):
        # Placeholder: integrate with Mastercard payment gateway SDK
        return True


class AmexPaymentStrategy(PaymentStrategy):
    """Handles American Express transactions."""

    def process(self, amount, card_number):
        # Placeholder: integrate with Amex payment gateway SDK
        return True


class PaymentStrategyFactory:
    """Creates the appropriate PaymentStrategy for a given card type."""

    _strategies = {
        'visa': VisaPaymentStrategy,
        'mastercard': MastercardPaymentStrategy,
        'amex': AmexPaymentStrategy,
    }

    @classmethod
    def create(cls, card_type):
        """Return a PaymentStrategy instance, or raise PaymentFailedException for unknown types."""
        strategy_class = cls._strategies.get(card_type.lower())
        if not strategy_class:
            raise PaymentFailedException(f"Unsupported card type: {card_type}")
        return strategy_class()


class PaymentProcessor:
    """Delegates payment execution to an injected strategy."""

    def __init__(self, strategy):
        self._strategy = strategy

    def process(self, amount, card_number):
        """Execute the payment; raises PaymentFailedException if the strategy declines."""
        success = self._strategy.process(amount, card_number)
        if not success:
            raise PaymentFailedException("Payment was declined.")
        return True
