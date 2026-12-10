import pandas as pd
import pytest

from src.cleaning import (
    build_order_feature_table,
    clean_order_items,
    clean_order_payments,
    clean_orders,
)


def test_clean_orders_parses_timestamps_and_normalizes_status():
    raw = pd.DataFrame({
        "order_id": ["o1", "o2"],
        "order_purchase_timestamp": ["2018-01-01 00:00:00", "not-a-date"],
        "order_approved_at": ["2018-01-01 01:00:00", "2018-01-02 01:00:00"],
        "order_delivered_carrier_date": ["2018-01-02 00:00:00", ""],
        "order_delivered_customer_date": ["2018-01-05 00:00:00", ""],
        "order_estimated_delivery_date": ["2018-01-08 00:00:00", "2018-01-09 00:00:00"],
        "order_status": ["DELIVERED", "  canceled  "],
    })
    cleaned, decisions = clean_orders(raw)

    assert cleaned["order_status"].tolist() == ["delivered", "canceled"]
    assert cleaned["order_purchase_timestamp"].dtype.kind == "M"
    assert pd.isna(cleaned["order_purchase_timestamp"].iloc[1])
    assert len(decisions) > 0


def test_clean_order_items_adds_total_item_value():
    raw = pd.DataFrame({
        "order_id": ["o1"],
        "order_item_id": [1],
        "price": [100.0],
        "freight_value": [10.0],
        "shipping_limit_date": ["2018-01-03 00:00:00"],
    })
    cleaned, _ = clean_order_items(raw)

    assert cleaned["total_item_value"].iloc[0] == 110.0
    assert cleaned["shipping_limit_date"].dtype.kind == "M"


def test_clean_order_payments_normalizes_payment_type():
    raw = pd.DataFrame({
        "order_id": ["o1"],
        "payment_sequential": [1],
        "payment_type": ["  CREDIT_CARD  "],
        "payment_installments": [1],
        "payment_value": [100.0],
    })
    cleaned, _ = clean_order_payments(raw)

    assert cleaned["payment_type"].iloc[0] == "credit_card"


def test_build_order_feature_table_computes_delivery_days(tmp_path):
    orders = pd.DataFrame({
        "order_id": ["o1"],
        "customer_id": ["c1"],
        "order_status": ["delivered"],
        "order_purchase_timestamp": pd.to_datetime(["2018-01-01 00:00:00"]),
        "order_approved_at": pd.to_datetime(["2018-01-01 01:00:00"]),
        "order_delivered_carrier_date": pd.to_datetime(["2018-01-02 00:00:00"]),
        "order_delivered_customer_date": pd.to_datetime(["2018-01-05 00:00:00"]),
        "order_estimated_delivery_date": pd.to_datetime(["2018-01-08 00:00:00"]),
    })
    items = pd.DataFrame({
        "order_id": ["o1"],
        "order_item_id": [1],
        "product_id": ["p1"],
        "seller_id": ["s1"],
        "price": [100.0],
        "freight_value": [10.0],
        "total_item_value": [110.0],
    })
    payments = pd.DataFrame({
        "order_id": ["o1"],
        "payment_sequential": [1],
        "payment_type": ["credit_card"],
        "payment_installments": [1],
        "payment_value": [110.0],
    })

    out = tmp_path / "order_metrics.csv"
    result = build_order_feature_table(orders, items, payments, output_path=out)

    assert result["delivery_days"].iloc[0] == 4.0
    assert result["total_order_value"].iloc[0] == 110.0
    assert out.exists()