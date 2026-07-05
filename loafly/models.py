"""Domain models for Loafly orders."""

from loafly.config import SETTINGS


class Order:
    """One customer order made up of item rows from the CSV file."""

    def __init__(self, order_id, customer):
        self.order_id = int(order_id)
        self.customer = customer
        self.items = []

    def add_item(self, name, price):
        self.items.append((name, price))

    def total(self):
        from loafly.transform import apply_discount

        subtotal = sum(price for _, price in self.items)
        return apply_discount(subtotal, SETTINGS["discount_percent"])
