"""Repository classes — all database access with parameterized queries."""

from models import Product


class ProductRepository:
    """Handles all product-related database operations."""

    def __init__(self, db_connection):
        self.db = db_connection

    def find_by_id(self, product_id):
        """Return a Product for the given id, or None if not found."""
        query = "SELECT id, name, price, stock FROM products WHERE id = ?"
        result = self.db.execute(query, (product_id,))
        return self._map_to_product(result) if result else None

    def update_stock(self, product_id, new_stock):
        """Set the stock level for a product."""
        query = "UPDATE products SET stock = ? WHERE id = ?"
        self.db.execute(query, (new_stock, product_id))

    def _map_to_product(self, row):
        return Product(row['id'], row['name'], row['price'], row['stock'])


class UserRepository:
    """Handles user lookups."""

    def __init__(self, db_connection):
        self.db = db_connection

    def find_by_id(self, user_id):
        """Return a dict with id, name, and email for the given user, or None."""
        query = "SELECT id, name, email FROM users WHERE id = ?"
        return self.db.execute(query, (user_id,)) or None


class OrderRepository:
    """Handles order persistence."""

    def __init__(self, db_connection):
        self.db = db_connection

    def create(self, user_id, total):
        """Insert a new order and return the generated order id."""
        query = "INSERT INTO orders (user_id, total) VALUES (?, ?)"
        return self.db.execute(query, (user_id, total))
