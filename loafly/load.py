"""Load cleaned orders to the provided orders API with logging and retry."""

import logging
import os
import time

from gateway import save_to_orders_api
from loafly.config import SETTINGS

logger = logging.getLogger(__name__)


def setup_logging():
    log_file = SETTINGS["log_file"]
    log_file.parent.mkdir(parents=True, exist_ok=True)

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    root_logger.handlers.clear()

    formatter = logging.Formatter("%(asctime)s %(levelname)s %(name)s - %(message)s")

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)

    file_handler = logging.FileHandler(log_file, mode="w", encoding="utf-8")
    file_handler.setFormatter(formatter)
    root_logger.addHandler(file_handler)


def save_order(order):
    api_key = os.getenv(SETTINGS["api_key_env_var"], "demo-key")
    total = order.total()

    for attempt in range(1, SETTINGS["retry_count"] + 1):
        try:
            logger.info(
                "Saving order_id=%s customer=%s total=%.2f %s attempt=%s using_key=%s",
                order.order_id,
                order.customer,
                total,
                SETTINGS["currency"],
                attempt,
                _mask_key(api_key),
            )
            response = save_to_orders_api(order.order_id, total)
            logger.info("Saved order_id=%s response=%s", order.order_id, response)
            return True
        except ConnectionError as exc:
            if attempt < SETTINGS["retry_count"]:
                logger.warning(
                    "Save failed for order_id=%s attempt=%s/%s; retrying in %s second(s): %s",
                    order.order_id,
                    attempt,
                    SETTINGS["retry_count"],
                    SETTINGS["retry_wait_seconds"],
                    exc,
                )
                time.sleep(SETTINGS["retry_wait_seconds"])
            else:
                logger.error(
                    "Save failed permanently for order_id=%s after %s attempts: %s",
                    order.order_id,
                    SETTINGS["retry_count"],
                    exc,
                )
                return False

    return False


def load_orders(orders):
    saved = 0
    failed = 0

    for order in orders:
        if save_order(order):
            saved += 1
        else:
            failed += 1

    logger.info("Load complete: saved=%s failed=%s total_orders=%s", saved, failed, len(orders))
    return {"saved": saved, "failed": failed, "total_orders": len(orders)}


def _mask_key(api_key):
    if len(api_key) <= 4:
        return "****"
    return f"{api_key[:2]}***{api_key[-2:]}"
