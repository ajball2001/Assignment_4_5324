"""Custom exceptions for the shopping cart system."""


class ProductNotFoundException(Exception):
    """Raised when a requested product does not exist in the catalog."""


class InsufficientStockException(Exception):
    """Raised when requested quantity exceeds available stock."""


class PaymentFailedException(Exception):
    """Raised when payment processing fails or card type is unsupported."""
