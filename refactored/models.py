"""Data model classes for the shopping cart system."""


class Product:
    """Represents a product in the catalog."""

    def __init__(self, id, name, price, stock):
        self.id = id
        self.name = name
        self.price = price
        self.stock = stock

    def has_sufficient_stock(self, quantity):
        """Return True if stock can satisfy the requested quantity."""
        return self.stock >= quantity

    def __repr__(self):
        return f"Product(id={self.id}, name={self.name!r}, price={self.price}, stock={self.stock})"


class CartItem:
    """A product plus quantity and the unit price locked at add-time."""

    def __init__(self, product, quantity, unit_price):
        self.product = product
        self.quantity = quantity
        self.unit_price = unit_price

    def get_subtotal(self):
        """Return quantity * unit_price for this line item."""
        return self.unit_price * self.quantity

    def __repr__(self):
        return (
            f"CartItem(product={self.product.name!r}, "
            f"qty={self.quantity}, unit_price={self.unit_price})"
        )


class Order:
    """A confirmed order record."""

    def __init__(self, id, user_id, total):
        self.id = id
        self.user_id = user_id
        self.total = total

    def __repr__(self):
        return f"Order(id={self.id}, user_id={self.user_id}, total={self.total})"
