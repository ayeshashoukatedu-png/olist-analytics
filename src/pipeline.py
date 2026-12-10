from pathlib import Path
import pandas as pd

from src.analytics import run_all_queries
from src.anomalies.runner import run_anomaly_suite
from src.cleaning import (
    build_order_feature_table,
    clean_order_items,
    clean_order_payments,
    clean_orders,
    save_interim_tables,
)
from src.config import (
    DB_PATH,
    INDEXES_PATH,
    INTERIM_DATA_DIR,
    PROCESSED_DATA_DIR,
    QUERIES_DIR,
    RAW_DATA_DIR,
    REPORTS_DIR,
    SCHEMA_PATH,
)
from src.db import connection_context, execute_sql_file
from src.ingest import ingest_csvs
from src.quality import audit_dataframe, check_numeric_bounds, check_timestamp_order
from src.reporting import (
    build_pdf_report,
    export_csv_reports,
    export_excel_report,
    generate_charts,
)


def run_all(
    raw_dir: Path = RAW_DATA_DIR,
    schema_path: Path = SCHEMA_PATH,
    db_path: Path = DB_PATH,
    queries_dir: Path = QUERIES_DIR,
    interim_dir: Path = INTERIM_DATA_DIR,
    processed_dir: Path = PROCESSED_DATA_DIR,
    reports_dir: Path = REPORTS_DIR,
) -> dict:
    interim_dir.mkdir(parents=True, exist_ok=True)
    processed_dir.mkdir(parents=True, exist_ok=True)
    reports_dir.mkdir(parents=True, exist_ok=True)

    inserted_counts = ingest_csvs(raw_dir=raw_dir, schema_path=schema_path, db_path=db_path)

    query_results: dict[str, pd.DataFrame] = {}
    with connection_context(db_path) as conn:
        # Phase 8: apply indexes before running queries.
        if INDEXES_PATH.exists():
            execute_sql_file(conn, INDEXES_PATH)
        orders_raw = pd.read_sql_query("SELECT * FROM orders", conn)
        items_raw = pd.read_sql_query("SELECT * FROM order_items", conn)
        payments_raw = pd.read_sql_query("SELECT * FROM order_payments", conn)
        query_results = run_all_queries(conn, queries_dir=queries_dir)

    orders_clean, d_orders = clean_orders(orders_raw)
    items_clean, d_items = clean_order_items(items_raw)
    payments_clean, d_payments = clean_order_payments(payments_raw)

    save_interim_tables(
        {"orders": orders_clean, "order_items": items_clean, "order_payments": payments_clean},
        output_dir=interim_dir,
    )

    quality_audits = {
        "orders": audit_dataframe(orders_clean, "orders", pk_cols=["order_id"]),
        "order_items": audit_dataframe(items_clean, "order_items", pk_cols=["order_id", "order_item_id"]),
        "order_payments": audit_dataframe(payments_clean, "order_payments", pk_cols=["order_id", "payment_sequential"]),
        "price_bounds": check_numeric_bounds(items_clean, "price", min_allowed=0.0),
        "delivery_order": check_timestamp_order(
            orders_clean, "order_purchase_timestamp", "order_delivered_customer_date"
        ),
    }

    features_df = build_order_feature_table(
        orders_clean,
        items_clean,
        payments_clean,
        output_path=processed_dir / "order_metrics.csv",
    )

    anomalies_df = run_anomaly_suite(
        features_df,
        output_path=processed_dir / "anomalies.csv",
    )

    csv_paths = export_csv_reports(query_results, anomalies_df=anomalies_df, output_dir=reports_dir / "csv")
    excel_path = export_excel_report(query_results, anomalies_df=anomalies_df, output_path=reports_dir / "olist_analytics.xlsx")
    chart_paths = generate_charts(anomalies_df=anomalies_df, query_results=query_results, output_dir=reports_dir / "figures")

    if "is_flagged" in anomalies_df.columns:
        flagged_count = int(anomalies_df["is_flagged"].sum())
    elif "anomaly_vote_count" in anomalies_df.columns:
        flagged_count = int((anomalies_df["anomaly_vote_count"] > 0).sum())
    else:
        flagged_count = 0

    summary_lines = [
        f"Ingested tables: {len(inserted_counts)} | Total orders analyzed: {len(features_df)}",
        f"SQL queries executed: {len(query_results)}",
        f"Flagged anomalous orders (consensus rule): {flagged_count}",
        f"Cleaning decisions recorded: {len(d_orders) + len(d_items) + len(d_payments)}",
        f"Quality audits completed: {len(quality_audits)}",
    ]
    pdf_path = build_pdf_report(summary_lines, chart_paths=chart_paths, output_path=reports_dir / "Olist_Report.pdf")

    return {
        "inserted_counts": inserted_counts,
        "quality_audits": quality_audits,
        "query_count": len(query_results),
        "flagged_anomalies": flagged_count,
        "orders_analyzed": len(features_df),
        "csv_reports": {k: str(v) for k, v in csv_paths.items()},
        "excel_report": str(excel_path),
        "charts": [str(p) for p in chart_paths],
        "pdf_report": str(pdf_path),
    }