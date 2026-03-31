"""Shopping cart — manages cart items only (SRP)."""

from models import CartItem
from exceptions import ProductNotFoundException, InsufficientStockException


class ShoppingCart:
    """
    Manages the in-memory list of cart items.

    Responsibilities: add items, compute subtotal, clear.
    Does NOT touch the database, send email, or process payments.
    """

    def __init__(self, product_repo, discount_calculator):
        self._items = []
        self._product_repo = product_repo          # injected (DIP)
        self._discount_calculator = discount_calculator

    def add_item(self, product_id, quantity, user_id):
        """
        Look up the product, validate stock, compute discounted price, and append a CartItem.

        Raises:
            ProductNotFoundException: if product_id does not exist.
            InsufficientStockException: if stock is below quantity.
        """
        product = self._get_product_or_raise(product_id)
        self._validate_stock(product, quantity)
        unit_price = self._discount_calculator.get_unit_price(
            product.price, user_id, quantity
        )
        self._items.append(CartItem(product, quantity, unit_price))

    def get_subtotal(self):
        """Return the sum of all line-item subtotals."""
        return sum(item.get_subtotal() for item in self._items)

    def clear(self):
        """Remove all items from the cart."""
        self._items = []

    def is_empty(self):
        """Return True if the cart contains no items."""
        return len(self._items) == 0

    @property
    def items(self):
        """Read-only snapshot of current cart items."""
        return list(self._items)

    def _get_product_or_raise(self, product_id):
        product = self._product_repo.find_by_id(product_id)
        if not product:
            raise ProductNotFoundException(f"Product {product_id} not found.")
        return product

    def _validate_stock(self, product, quantity):
        if not product.has_sufficient_stock(quantity):
            raise InsufficientStockException(
                f"Only {product.stock} units of {product.name} are available."
            )
