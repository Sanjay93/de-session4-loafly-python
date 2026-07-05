# Loafly · Session 4 — Production-Ready Python

My solution to the Codebasics *DE for DA* Session 4 Python refactor challenge. I converted the single legacy script into a small package that extracts raw bakery orders, cleans item prices, applies the configured discount, and saves each order through the provided flaky gateway with logging and retry.

## Repo layout

| File | What it does |
|------|--------------|
| `loafly/config.py` | Holds the single `SETTINGS` dictionary for currency, discount, file paths, retry values, log path, and API-key environment variable |
| `loafly/models.py` | Defines the `Order` class with `add_item()` and `total()` |
| `loafly/extract.py` | Reads `raw_orders.csv` and groups item rows into `Order` objects |
| `loafly/transform.py` | Cleans prices, applies discounts, and skips missing/bad price rows with warnings |
| `loafly/load.py` | Configures console/file logging and saves orders with retry around the provided gateway |
| `gateway.py` | Provided orders API client, copied unchanged from the starter files |
| `run_pipeline.py` | Runs extract → transform → load |
| `raw_orders.csv` | Included input data for a self-contained run |
| `pipeline.log` | Captured validation log from my pipeline run |
| `env.example` | Template for the `LOAFLY_API_KEY` environment variable |
| `.env` | Local-only key file; ignored by git |
| `requirements.txt` | Notes that the solution uses only the Python standard library |

## How to run

From `session_4_building_production_ready_python_frameworks\assignment\solutions`:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:LOAFLY_API_KEY = "your-local-key"
python run_pipeline.py
```

The code also falls back to `demo-key` if `LOAFLY_API_KEY` is not set, so the assignment can still run locally without a real secret. I keep the real local value out of source control by ignoring `.env`.

## What I changed

I split the legacy script into focused modules so the logic is easier to test and maintain. The old inline price parsing became `clean_price(text)`, and the old hard-coded discount calculation became `apply_discount(price, percent)`. The pipeline now builds `Order` objects instead of passing loose dictionaries through the whole script.

I moved the operational settings into one `SETTINGS` dictionary. Changing the discount, currency, input file, retry count, retry wait, log file, or API-key environment variable now happens in `config.py` instead of being scattered through the code.

## Logging, exceptions, and retry

I replaced `print()` with timestamped logging to both the console and `pipeline.log`. Price parsing is wrapped in `try` / `except` / `finally`, so the three missing prices in the source file are logged as warnings and skipped instead of crashing the job.

The gateway call is wrapped in a retry loop. If the provided API raises `ConnectionError`, my loader logs a warning, waits for the configured delay, and tries again. If every attempt fails, it logs an error for that order and continues with the rest of the batch.

## Validation notes

I ran `python run_pipeline.py` more than once from the solution folder. The run completed across all 15 orders, wrote `pipeline.log`, skipped exactly 3 missing-price item rows with warnings, and showed retry warnings when the flaky gateway raised `ConnectionError`. In the final captured run, all 15 orders were saved after retries.
