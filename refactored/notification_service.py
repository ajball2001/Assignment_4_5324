"""Email notification service."""


class NotificationService:
    """Sends transactional emails via an injected email client."""

    def __init__(self, email_client):
        self._email_client = email_client

    def notify_item_added(self, user_email, product_name):
        """Send a confirmation that an item was added to the cart."""
        subject = "Item Added to Your Cart"
        body = f"You added {product_name} to your cart."
        self._email_client.send_email(user_email, subject, body)

    def notify_order_confirmed(self, user_email, user_name, order_id, total):
        """Send an order confirmation with order id and total."""
        subject = "Order Confirmation"
        body = (
            f"Dear {user_name}, your order #{order_id} "
            f"for ${total:.2f} has been confirmed."
        )
        self._email_client.send_email(user_email, subject, body)
