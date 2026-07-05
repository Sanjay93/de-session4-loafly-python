"""Central configuration for the Loafly pipeline."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SETTINGS = {
    "currency": "INR",
    "discount_percent": 10,
    "input_file": BASE_DIR / "raw_orders.csv",
    "retry_count": 4,
    "retry_wait_seconds": 1,
    "log_file": BASE_DIR / "pipeline.log",
    "api_key_env_var": "LOAFLY_API_KEY",
}
