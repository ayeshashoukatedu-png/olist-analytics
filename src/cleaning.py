from pathlib import Path
import pandas as pd

from src.config import INTERIM_DATA_DIR, PROCESSED_DATA_DIR


def clean_orders(df: pd.DataFrame) -> tuple[pd.DataFrame, list[dict]]:
    out = df.copy()
    decisions: list[dict] = []

    timestamp_cols = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ]
    for col in timestamp_cols:
        if col in out.columns:
            out[col] = pd.to_datetime(out[col], errors="coerce")
            decisions.append({
                "table": "orders",
                "column": col,
                "action": "parse_datetime",
                "detail": "Converted timestamp strings to datetime64; invalid values coerced to NaT without dropping rows.",
            })

    if "order_status" in out.columns:
        out["order_status"] = out["order_status"].astype(str).str.strip().str.lower()
        decisions.append({
            "table": "orders",
            "column": "order_status",
            "action": "normalize_text",
            "detail": "Stripped whitespace and lowercased order status labels.",
        })

    return out, decisions


def clean_order_items(df: pd.DataFrame) -> tuple[pd.DataFrame, list[dict]]:
    out = df.copy()
    decisions: list[dict] = []

    if "shipping_limit_date" in out.columns:
        out["shipping_limit_date"] = pd.to_datetime(out["shipping_limit_date"], errors="coerce")
        decisions.append({
            "table": "order_items",
            "column": "shipping_limit_date",
            "action": "parse_datetime",
            "detail": "Converted shipping_limit_date to datetime64.",
        })

    for col in ["price", "freight_value"]:
        if col in out.columns:
            out[col] = pd.to_numeric(out[col], errors="coerce")
            decisions.append({
                "table": "order_items",
                "column": col,
                "action": "parse_numeric",
                "detail": f"Converted {col} to numeric; non-numeric values coerced to NaN without dropping rows.",
            })

    if {"price", "freight_value"}.issubset(out.columns):
        out["total_item_value"] = out["price"] + out["freight_value"]
        decisions.append({
            "table": "order_items",
            "column": "total_item_value",
            "action": "derive_column",
            "detail": "Added total_item_value = price + freight_value.",
        })

    return out, decisions


def clean_order_payments(df: pd.DataFrame) -> tuple[pd.DataFrame, list[dict]]:
    out = df.copy()
    decisions: list[dict] = []

    if "payment_type" in out.columns:
        out["payment_type"] = out["payment_type"].astype(str).str.strip().str.lower()
        decisions.append({
            "table": "order_payments",
            "column": "payment_type",
            "action": "normalize_text",
            "detail": "Normalized payment_type casing and whitespace.",
        })

    for col in ["payment_installments", "payment_value"]:
        if col in out.columns:
            out[col] = pd.to_numeric(out[col], errors="coerce")
            decisions.append({
                "table": "order_payments",
                "column": col,
                "action": "parse_numeric",
                "detail": f"Converted {col} to numeric without dropping rows.",
            })

    return out, decisions


def save_interim_tables(
    tables: dict[str, pd.DataFrame],
    output_dir: Path = INTERIM_DATA_DIR,
) -> dict[str, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    saved: dict[str, Path] = {}
    for name, df in tables.items():
        path = output_dir / f"{name}_clean.csv"
        df.to_csv(path, index=False)
        saved[name] = path
    return saved


def build_order_feature_table(
    orders_df: pd.DataFrame,
    items_df: pd.DataFrame,
    payments_df: pd.DataFrame,
    output_path: Path = PROCESSED_DATA_DIR / "order_metrics.csv",
) -> pd.DataFrame:
    item_agg = (
        items_df.groupby("order_id", as_index=False)
        .agg(
            item_count=("order_item_id", "count"),
            unique_sellers=("seller_id", "nunique"),
            unique_products=("product_id", "nunique"),
            total_price=("price", "sum"),
            total_freight=("freight_value", "sum"),
            total_order_value=("total_item_value", "sum"),
        )
    )

    pay_agg = (
        payments_df.groupby("order_id", as_index=False)
        .agg(
            payment_records=("payment_sequential", "count"),
            max_installments=("payment_installments", "max"),
            total_paid=("payment_value", "sum"),
        )
    )

    merged = orders_df.merge(item_agg, on="order_id", how="left").merge(pay_agg, on="order_id", how="left")
    for col in ["item_count", "unique_sellers", "unique_products", "payment_records", "max_installments"]:
        if col in merged.columns:
            merged[col] = merged[col].fillna(0)
    for col in ["total_price", "total_freight", "total_order_value", "total_paid"]:
        if col in merged.columns:
            merged[col] = merged[col].fillna(0.0)

    if {"order_delivered_customer_date", "order_purchase_timestamp"}.issubset(merged.columns):
        delta = merged["order_delivered_customer_date"] - merged["order_purchase_timestamp"]
        merged["delivery_days"] = delta.dt.total_seconds() / 86400.0

    output_path.parent.mkdir(parents=True, exist_ok=True)
    merged.to_csv(output_path, index=False)
    return merged