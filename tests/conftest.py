from pathlib import Path
import sqlite3
from typing import Iterator

import pandas as pd
import pytest

from src.db import get_connection
from src.ingest import ingest_csvs


@pytest.fixture
def tiny_raw_dir(tmp_path: Path) -> Path:
    """3 rows per table, FK-consistent, with leading-zero zip prefixes.

    Shapes match the Olist CSVs so src.ingest can load them unchanged.
    """
    raw = tmp_path / "raw"
    raw.mkdir()

    pd.DataFrame({
        "customer_id": ["c1", "c2", "c3"],
        "customer_unique_id": ["u1", "u2", "u3"],
        "customer_zip_code_prefix": ["01003", "02004", "03005"],
        "customer_city": ["sp", "sp", "rj"],
        "customer_state": ["SP", "SP", "RJ"],
    }).to_csv(raw / "olist_customers_dataset.csv", index=False)

    pd.DataFrame({
        "geolocation_zip_code_prefix": ["01003", "02004", "03005"],
        "geolocation_lat": [-23.5, -23.6, -22.9],
        "geolocation_lng": [-46.6, -46.7, -43.2],
        "geolocation_city": ["sp", "sp", "rj"],
        "geolocation_state": ["SP", "SP", "RJ"],
    }).to_csv(raw / "olist_geolocation_dataset.csv", index=False)

    pd.DataFrame({
        "product_category_name": ["brinquedos", "esporte_lazer"],
        "product_category_name_english": ["toys", "sports_leisure"],
    }).to_csv(raw / "product_category_name_translation.csv", index=False)

    pd.DataFrame({
        "product_id": ["p1", "p2", "p3"],
        "product_category_name": ["brinquedos", "esporte_lazer", "brinquedos"],
        "product_name_lenght": [40, 50, 45],
        "product_description_lenght": [100, 200, 150],
        "product_photos_qty": [1, 2, 1],
        "product_weight_g": [100, 200, 150],
        "product_length_cm": [10, 20, 15],
        "product_height_cm": [5, 10, 8],
        "product_width_cm": [10, 20, 15],
    }).to_csv(raw / "olist_products_dataset.csv", index=False)

    pd.DataFrame({
        "seller_id": ["s1", "s2"],
        "seller_zip_code_prefix": ["01003", "03005"],
        "seller_city": ["sp", "rj"],
        "seller_state": ["SP", "RJ"],
    }).to_csv(raw / "olist_sellers_dataset.csv", index=False)

    pd.DataFrame({
        "order_id": ["o1", "o2", "o3"],
        "customer_id": ["c1", "c2", "c3"],
        "order_status": ["delivered", "delivered", "canceled"],
        "order_purchase_timestamp": [
            "2018-01-01 00:00:00",
            "2018-01-02 00:00:00",
            "2018-01-03 00:00:00",
        ],
        "order_approved_at": [
            "2018-01-01 01:00:00",
            "2018-01-02 01:00:00",
            "2018-01-03 01:00:00",
        ],
        "order_delivered_carrier_date": [
            "2018-01-02 00:00:00",
            "2018-01-03 00:00:00",
            "",
        ],
        "order_delivered_customer_date": [
            "2018-01-05 00:00:00",
            "2018-01-06 00:00:00",
            "",
        ],
        "order_estimated_delivery_date": [
            "2018-01-08 00:00:00",
            "2018-01-09 00:00:00",
            "2018-01-10 00:00:00",
        ],
    }).to_csv(raw / "olist_orders_dataset.csv", index=False)

    pd.DataFrame({
        "order_id": ["o1", "o1", "o2"],
        "order_item_id": [1, 2, 1],
        "product_id": ["p1", "p2", "p3"],
        "seller_id": ["s1", "s1", "s2"],
        "shipping_limit_date": [
            "2018-01-03 00:00:00",
            "2018-01-03 00:00:00",
            "2018-01-04 00:00:00",
        ],
        "price": [100.0, 50.0, 200.0],
        "freight_value": [10.0, 5.0, 20.0],
    }).to_csv(raw / "olist_order_items_dataset.csv", index=False)

    pd.DataFrame({
        "order_id": ["o1", "o2", "o3"],
        "payment_sequential": [1, 1, 1],
        "payment_type": ["credit_card", "boleto", "credit_card"],
        "payment_installments": [1, 1, 2],
        "payment_value": [165.0, 220.0, 100.0],
    }).to_csv(raw / "olist_order_payments_dataset.csv", index=False)

    pd.DataFrame({
        "review_id": ["r1", "r2", "r3"],
        "order_id": ["o1", "o2", "o3"],
        "review_score": [5, 4, 1],
        "review_comment_title": ["ok", "good", "bad"],
        "review_comment_message": ["fine", "nice", "terrible"],
        "review_creation_date": [
            "2018-01-10 00:00:00",
            "2018-01-11 00:00:00",
            "2018-01-12 00:00:00",
        ],
        "review_answer_timestamp": [
            "2018-01-11 00:00:00",
            "2018-01-12 00:00:00",
            "2018-01-13 00:00:00",
        ],
    }).to_csv(raw / "olist_order_reviews_dataset.csv", index=False)

    return raw


@pytest.fixture
def empty_db(tmp_path: Path) -> Path:
    return tmp_path / "test.db"


@pytest.fixture
def sample_db_conn(tiny_raw_dir: Path, empty_db: Path) -> Iterator[sqlite3.Connection]:
    """A populated connection for tests that execute SQL queries.

    Typed as Iterator[...] because this is a generator fixture:
    pytest passes the yielded value (a Connection) to the test,
    then resumes the generator past yield so the finally block
    closes the connection.
    """
    ingest_csvs(raw_dir=tiny_raw_dir, db_path=empty_db)
    conn = get_connection(empty_db)
    try:
        yield conn
    finally:
        conn.close()