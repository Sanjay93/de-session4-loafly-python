"""Run the Loafly production-ready order pipeline."""

import logging

from loafly.extract import extract_orders
from loafly.load import load_orders, setup_logging
from loafly.transform import transform_orders

logger = logging.getLogger(__name__)


def main():
    setup_logging()
    logger.info("Starting Loafly order pipeline")
    raw_orders = extract_orders()
    cleaned_orders = transform_orders(raw_orders)
    result = load_orders(cleaned_orders)
    logger.info("Finished Loafly order pipeline: %s", result)
    return result


if __name__ == "__main__":
    main()
