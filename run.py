"""Entry point: python run.py

Ensures the report directories exist, then runs the full Phase 3→7 pipeline.
The pipeline itself is idempotent on directory creation; ensure_directories()
is kept here so `python run.py --help`-style dry runs and CI environments
also get the expected tree before any module imports side-effect-free paths.
"""
import json
import sys

from src.config import (
    CSV_REPORTS_DIR,
    FIGURES_DIR,
    INTERIM_DATA_DIR,
    PROCESSED_DATA_DIR,
    REPORTS_DIR,
)
from src.pipeline import run_all


def ensure_directories() -> None:
    for folder in [
        INTERIM_DATA_DIR,
        PROCESSED_DATA_DIR,
        REPORTS_DIR,
        CSV_REPORTS_DIR,
        FIGURES_DIR,
    ]:
        folder.mkdir(parents=True, exist_ok=True)


def main() -> int:
    ensure_directories()

    try:
        summary = run_all()
    except FileNotFoundError as exc:
        # Most common first-run failure: one or more of the nine CSVs
        # is not yet in data/raw/. Say so plainly and exit non-zero.
        print(f"[!] Missing input: {exc}", file=sys.stderr)
        print(
            "[!] Download all nine Olist CSVs from "
            "https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce "
            "into data/raw/ and rerun.",
            file=sys.stderr,
        )
        return 1

    inserted = summary.get("inserted_counts", {})
    total_rows = sum(inserted.values())

    print("Pipeline completed successfully.")
    print(f"Tables loaded:            {len(inserted)} ({total_rows:,} rows total)")
    print(f"SQL queries executed:     {summary.get('query_count', 0)}")
    print(f"Orders analyzed:          {summary.get('orders_analyzed', 'n/a')}")
    print(f"Flagged anomalies:        {summary.get('flagged_anomalies', 0)}")
    print(f"Excel report:             {summary.get('excel_report')}")
    print(f"PDF report:               {summary.get('pdf_report')}")
    print()
    print("Full summary JSON:")
    print(json.dumps(summary, indent=2, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())