"""Price cleaning and discount logic for Loafly orders."""

import logging

from loafly.models import Order

logger = logging.getLogger(__name__)


def clean_price(text):
    cleaned = text.strip().replace(",", "")
    if not cleaned:
        raise ValueError("missing price")
    return float(cleaned)


def apply_discount(price, percent):
    return price - price * percent / 100


def transform_orders(orders):
    cleaned_orders = []
    skipped_items = 0

    for order in orders:
        cleaned_order = Order(order.order_id, order.customer)
        for name, raw_price in order.items:
            try:
                price = clean_price(raw_price)
            except (AttributeError, ValueError) as exc:
                skipped_items += 1
                logger.warning(
                    "Skipping item with missing or bad price: order_id=%s customer=%s item=%s raw_price=%r reason=%s",
                    order.order_id,
                    order.customer,
                    name,
                    raw_price,
                    exc,
                )
            else:
                cleaned_order.add_item(name, price)
            finally:
                logger.debug("Checked price for order_id=%s item=%s", order.order_id, name)
        cleaned_orders.append(cleaned_order)

    logger.info("Transformed %s orders; skipped %s item rows", len(cleaned_orders), skipped_items)
    return cleaned_orders
