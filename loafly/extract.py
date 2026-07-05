"""Extract raw order rows from CSV into grouped Order objects."""

import csv
import logging

from loafly.config import SETTINGS
from loafly.models import Order

logger = logging.getLogger(__name__)


def extract_orders(input_file=None):
    input_path = input_file or SETTINGS["input_file"]
    orders = {}

    with open(input_path, newline="", encoding="utf-8") as csv_file:
        for row in csv.DictReader(csv_file):
            order_id = int(row["order_id"])
            if order_id not in orders:
                orders[order_id] = Order(order_id, row["customer"].strip())
            orders[order_id].add_item(row["item_name"].strip(), row["item_price"])

    logger.info("Extracted %s orders from %s", len(orders), input_path)
    return list(orders.values())
